import os, time, uuid, math, random, asyncio, base64, gzip, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import httpx
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel, Field

app = FastAPI(title="Deadline-Aware Continuum Scheduler")
NODES = [
 {"name":"edge1","tier":"edge","url":os.getenv("EDGE1_URL"),"speed":5.0,"delay":0.005,"power":18,"cost":0.00002,"busy_until":0.0,"active":0},
 {"name":"edge2","tier":"edge","url":os.getenv("EDGE2_URL"),"speed":5.0,"delay":0.005,"power":18,"cost":0.00002,"busy_until":0.0,"active":0},
 {"name":"fog1","tier":"fog","url":os.getenv("FOG1_URL"),"speed":9.0,"delay":0.020,"power":35,"cost":0.00004,"busy_until":0.0,"active":0},
 {"name":"cloud1","tier":"cloud","url":os.getenv("CLOUD1_URL"),"speed":15.0,"delay":0.100,"power":65,"cost":0.00008,"busy_until":0.0,"active":0},
 {"name":"cloud2","tier":"cloud","url":os.getenv("CLOUD2_URL"),"speed":15.0,"delay":0.100,"power":65,"cost":0.00008,"busy_until":0.0,"active":0},
]
TASKS = []
RUNS = {}
LOCK = asyncio.Lock()

# Public, recorded environmental sensor readings from the Intel Berkeley Research Lab.
# The original deployment recorded temperature, humidity, light and battery voltage
# from 54 sensor motes approximately every 31 seconds.
DATA_DIR = Path(os.getenv("DATA_DIR", "/app/data"))
DATA_FILE = DATA_DIR / "intel_lab_data.txt.gz"
DATASET_URL = os.getenv("DATASET_URL", "https://db.csail.mit.edu/labdata/data.txt.gz")
MAX_CACHED_READINGS = int(os.getenv("MAX_CACHED_READINGS", "50000"))
SENSOR_READINGS = []
DATASET_STATUS = {"status": "loading", "source": "Intel Berkeley Research Lab",
                  "records_loaded": 0, "message": "Dataset initialization has not completed."}

def parse_sensor_line(line):
    parts = line.split()
    if len(parts) < 8:
        return None
    try:
        temperature = float(parts[4])
        humidity = float(parts[5])
        light = float(parts[6])
        voltage = float(parts[7])
        mote_id = int(parts[3])
        epoch = int(parts[2])
        if not all(math.isfinite(v) for v in (temperature, humidity, light, voltage)):
            return None
        return {
            "mote_id": mote_id,
            "source_timestamp": f"{parts[0]} {parts[1]}",
            "source_epoch": epoch,
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "light_lux": light,
            "voltage_v": voltage,
        }
    except (ValueError, IndexError):
        return None

def initialize_sensor_dataset():
    global SENSOR_READINGS, DATASET_STATUS
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not DATA_FILE.exists():
            urls = [DATASET_URL]
            if DATASET_URL.startswith("https://"):
                urls.append(DATASET_URL.replace("https://", "http://", 1))
            last_error = None
            for url in urls:
                try:
                    request = urllib.request.Request(url, headers={"User-Agent": "EdgeCloudScheduler/1.0"})
                    with urllib.request.urlopen(request, timeout=120) as response, open(str(DATA_FILE) + ".part", "wb") as out:
                        while True:
                            chunk = response.read(1024 * 1024)
                            if not chunk:
                                break
                            out.write(chunk)
                    os.replace(str(DATA_FILE) + ".part", DATA_FILE)
                    break
                except Exception as download_error:
                    last_error = download_error
                    try:
                        os.remove(str(DATA_FILE) + ".part")
                    except FileNotFoundError:
                        pass
            if not DATA_FILE.exists():
                raise RuntimeError(f"Dataset download failed: {last_error}")

        rows = []
        with gzip.open(DATA_FILE, "rt", encoding="utf-8", errors="replace") as source:
            for line in source:
                row = parse_sensor_line(line)
                if row is not None:
                    rows.append(row)
                    if len(rows) >= MAX_CACHED_READINGS:
                        break
        if not rows:
            raise RuntimeError("The downloaded file contained no valid sensor readings.")
        SENSOR_READINGS = rows
        DATASET_STATUS = {
            "status": "ready", "source": "Intel Berkeley Research Lab",
            "records_loaded": len(rows), "source_file": "data.txt.gz",
            "message": "Recorded sensor readings are ready for chronological replay.",
            "variables": ["temperature_c", "humidity_pct", "light_lux", "voltage_v"],
            "sensor_motes": len({r["mote_id"] for r in rows}),
            "first_record": rows[0]["source_timestamp"],
            "last_cached_record": rows[-1]["source_timestamp"],
        }
    except Exception as exc:
        DATASET_STATUS = {
            "status": "unavailable", "source": "Intel Berkeley Research Lab",
            "records_loaded": 0,
            "message": f"Could not load the public dataset: {exc}. Check internet access from Docker and restart the scheduler."
        }

@app.on_event("startup")
async def startup_load_dataset():
    await asyncio.to_thread(initialize_sensor_dataset)

class RunRequest(BaseModel):
    algorithm: str = "hybrid"
    workload: str = "sensor"
    task_count: int = Field(30, ge=1, le=300)
    arrival_rate: float = Field(3.0, gt=0, le=20)
    deadline_factor: float = Field(3.0, ge=1.1, le=20)
    image_b64: Optional[str] = None
    target_width: int = Field(320, ge=64, le=1600)

def triangular(x,a,b,c):
    if x <= a or x >= c: return 0.0
    if x == b: return 1.0
    return (x-a)/(b-a) if x < b else (c-x)/(c-b)

def fuzzy_score(slack_ratio, load, delay_ratio):
    # Sugeno-style weighted rules: low slack + low load + low delay is desirable.
    sl_low = max(0.0, min(1.0, 1.0-slack_ratio))
    sl_high = max(0.0, min(1.0, slack_ratio))
    load_low = max(0.0, min(1.0, 1.0-load))
    load_high = max(0.0, min(1.0, load))
    delay_low = max(0.0, min(1.0, 1.0-delay_ratio))
    delay_high = max(0.0, min(1.0, delay_ratio))
    rules = [
      (min(sl_low, load_low, delay_low), 0.95),
      (min(sl_high, load_low, delay_low), 0.82),
      (min(sl_low, load_high), 0.25),
      (min(delay_high, sl_low), 0.15),
      (min(load_low, delay_high), 0.45),
      (min(sl_high, load_high), 0.30)
    ]
    den = sum(w for w,_ in rules)
    return sum(w*z for w,z in rules)/den if den else 0.0

def estimates(task, now):
    out=[]
    for n in NODES:
        exec_s = task["units"] / n["speed"]
        start = max(now + n["delay"], n["busy_until"])
        finish = start + exec_s
        slack = task["deadline_ts"] - finish
        load = min(1.0, max(0.0, (n["busy_until"]-now)/max(0.1, exec_s)))
        out.append({"node":n,"finish":finish,"slack":slack,"exec":exec_s,"load":load})
    return out

def choose(task, algorithm, now):
    es=estimates(task,now)
    feasible=[e for e in es if e["slack"] >= 0]
    # Greedy/heuristic/hybrid prefer deadline-feasible nodes. Plain fuzzy
    # scores every node and can deliberately trade deadline risk against load/delay.
    pool=(feasible or es) if algorithm in ("greedy","heuristic","hybrid") else es
    if algorithm == "cloud_only":
        return min([e for e in es if e["node"]["tier"]=="cloud"], key=lambda e:e["finish"])
    if algorithm == "edge_first":
        edges=[e for e in es if e["node"]["tier"]=="edge"]
        ok=[e for e in edges if e["slack"]>=0]
        return min(ok or edges,key=lambda e:e["finish"])
    if algorithm == "greedy":
        return min(pool,key=lambda e:e["finish"])
    if algorithm == "heuristic":
        # Least-slack-aware placement: protect the most constrained task by
        # choosing the feasible node that leaves the smallest nonnegative slack.
        return min(pool,key=lambda e:(max(0,e["slack"]),e["finish"]))
    if algorithm == "fuzzy":
        return max(pool,key=lambda e:fuzzy_score(
            max(0,min(1,e["slack"]/max(0.05,task["relative_deadline"]))),
            e["load"], min(1,e["node"]["delay"]/0.1)))
    if algorithm == "hybrid":
        # Greedy feasibility filter, then fuzzy suitability ranking.
        return max(pool,key=lambda e: fuzzy_score(
            max(0,min(1,e["slack"]/max(0.05,task["relative_deadline"]))),
            e["load"], min(1,e["node"]["delay"]/0.1)))
    return min(pool,key=lambda e:e["finish"])

async def execute_task(task, algorithm, run_id):
    async with LOCK:
        now=time.monotonic()
        pick=choose(task,algorithm,now)
        node=pick["node"]
        # Reserve predicted capacity immediately so concurrent arrivals see the queue.
        start=max(now+node["delay"],node["busy_until"])
        predicted=max(0.01,task["units"]/node["speed"])
        node["busy_until"]=start+predicted
        node["active"] += 1
        task["selected_node"]=node["name"]
        task["predicted_finish_s"]=pick["finish"]-task["arrival_mono"]
        task["predicted_slack_s"]=pick["slack"]
        task["status"]="running"
    payload={k:task[k] for k in ("task_id","task_type","units","sensor","image_b64","target_width")}
    started=time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            resp=await client.post(node["url"]+"/run",json=payload)
            resp.raise_for_status()
            result=resp.json()
        finished=time.monotonic()
        response=finished-task["arrival_mono"]
        on_time=finished <= task["deadline_ts"]
        task.update({"status":"completed","finished_at":datetime.now(timezone.utc).isoformat(),
          "actual_response_s":response,"deadline_met":on_time,"worker_result":result,
          "actual_execution_s":result["execution_s"],"energy_j":result["energy_j"],
          "cost":result["cost"],"error":None})
    except Exception as ex:
        task.update({"status":"failed","deadline_met":False,"error":str(ex),
                     "actual_response_s":time.monotonic()-task["arrival_mono"]})
    finally:
        async with LOCK:
            node["active"]=max(0,node["active"]-1)
            # Correct busy estimate by allowing the estimate to decay to now;
            # active requests remain visible through the active count.
            node["busy_until"]=max(time.monotonic(),node["busy_until"])
    RUNS[run_id]["completed"] += 1

async def run_workload(run_id, req):
    algo=req.algorithm.lower()
    # Fixed seed means each algorithm receives the same task-arrival pattern.
    rng = random.Random(2026)
    for i in range(req.task_count):
        if i:
            await asyncio.sleep(rng.expovariate(req.arrival_rate))
        now=time.monotonic()
        task_type=req.workload
        units=rng.choice([0.7,1.0,1.4,1.8]) if task_type=="sensor" else max(0.5, (req.target_width/320)**2 * rng.uniform(0.8,1.2))
        relative=max(0.15, units/9.0*req.deadline_factor + 0.08)
        if task_type == "sensor":
            # Replay the same chronological slice for each algorithm so comparisons
            # receive identical recorded sensor values.
            sensor = dict(SENSOR_READINGS[(i) % len(SENSOR_READINGS)])
            units = 0.7 + min(1.1, (sensor["light_lux"] / 10000.0) * 0.25
                              + abs(sensor["temperature_c"] - 22.0) / 40.0
                              + sensor["humidity_pct"] / 500.0)
        else:
            sensor = {}
        task={"task_id":f"{run_id[:6]}-{i+1:04d}","task_type":task_type,"units":units,
          "sensor":sensor,"image_b64":req.image_b64,"target_width":req.target_width,
          "arrival_mono":now,"deadline_ts":now+relative,"relative_deadline":relative,
          "arrival_at":datetime.now(timezone.utc).isoformat(),"deadline_after_s":relative,
          "status":"queued","selected_node":None,"deadline_met":False}
        TASKS.append(task)
        RUNS[run_id]["submitted"] += 1
        asyncio.create_task(execute_task(task,algo,run_id))
    # Wait until every task dispatched for this run has completed.
    while RUNS[run_id]["completed"] < req.task_count:
        await asyncio.sleep(0.1)
    RUNS[run_id]["done"]=True
    RUNS[run_id]["ended_at"]=datetime.now(timezone.utc).isoformat()

@app.get("/api/health")
async def health():
    return {"status":"ok","service":"scheduler","nodes":len(NODES),
            "sensor_dataset": DATASET_STATUS["status"]}

@app.get("/api/dataset")
async def dataset_status():
    return DATASET_STATUS

@app.get("/api/nodes")
async def nodes():
    out=[]
    async with LOCK:
        for n in NODES:
            try:
                async with httpx.AsyncClient(timeout=2) as c:
                    h=(await c.get(n["url"]+"/health")).json()
            except Exception:
                h={"status":"starting"}
            out.append({**{k:v for k,v in n.items() if k not in ("url","busy_until")},
                        "active":n["active"],"health":h.get("status","offline")})
    return out

@app.post("/api/run")
async def start_run(req:RunRequest, bg:BackgroundTasks):
    if req.workload == "sensor" and not SENSOR_READINGS:
        return {"error": DATASET_STATUS.get("message", "Recorded sensor dataset is not available.")}
    if req.workload=="image" and not req.image_b64:
        return {"error":"Upload an image for image workload."}
    run_id=str(uuid.uuid4())
    RUNS[run_id]={"run_id":run_id,"algorithm":req.algorithm,"workload":req.workload,
      "submitted":0,"completed":0,"done":False,"started_at":datetime.now(timezone.utc).isoformat()}
    bg.add_task(run_workload,run_id,req)
    return {"run_id":run_id,"message":"Workload started"}

@app.get("/api/state")
async def state(run_id:Optional[str]=None):
    tasks=[t for t in TASKS if run_id is None or t["task_id"].startswith(run_id[:6])]
    clean=[]
    for t in tasks[-500:]:
        clean.append({k:v for k,v in t.items() if k not in ("arrival_mono","deadline_ts","image_b64")})
    run=RUNS.get(run_id,{}) if run_id else {}
    done=[t for t in tasks if t["status"]=="completed"]
    total=len(tasks)
    met=sum(1 for t in done if t["deadline_met"])
    metrics={"total":total,"completed":len(done),"on_time":met,
      "dhr":(100*met/len(done)) if done else 0,
      "avg_response_s":sum(t.get("actual_response_s",0) for t in done)/len(done) if done else 0,
      "energy_j":sum(t.get("energy_j",0) for t in done),
      "cost":sum(t.get("cost",0) for t in done)}
    return {"run":run,"metrics":metrics,"tasks":clean}

@app.post("/api/reset")
async def reset():
    async with LOCK:
        TASKS.clear()
        RUNS.clear()
        for n in NODES:
            n["busy_until"]=0.0
            n["active"]=0
    return {"status":"cleared"}
