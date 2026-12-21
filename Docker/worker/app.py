import os, time, asyncio, math, io
from fastapi import FastAPI
from pydantic import BaseModel
from PIL import Image

app = FastAPI(title="Edge/Fog/Cloud Worker")
NAME = os.getenv("NODE_NAME", "worker")
TIER = os.getenv("TIER", "edge")
SPEED = float(os.getenv("SPEED", "5"))
DELAY = float(os.getenv("NET_DELAY_MS", "5"))
POWER = float(os.getenv("POWER_W", "20"))
COST = float(os.getenv("COST_RATE", "0.00002"))
LIMIT = float(os.getenv("CPU_LIMIT", "0.5"))
slot = asyncio.Semaphore(1)

class Job(BaseModel):
    task_id: str
    task_type: str
    units: float = 1.0
    sensor: dict = {}
    image_b64: str | None = None
    target_width: int = 320

def sensor_work(units, sensor):
    # Process an actual recorded Intel Lab sensor observation.
    temperature = float(sensor.get("temperature_c", 25))
    humidity = float(sensor.get("humidity_pct", 50))
    light = float(sensor.get("light_lux", 400))
    voltage = float(sensor.get("voltage_v", 2.5))
    values = [temperature, humidity, light, voltage]
    n = max(30000, int(units * 180000))
    acc = 0.0
    for i in range(n):
        v = values[i % len(values)] + (i % 97) * 0.001
        acc += math.sin(v) * math.cos(v / 2.0)
    return {
        **sensor,
        "alert": temperature > 35 or humidity > 85,
        "analysis_checksum": round(acc, 3),
        "processing": "recorded_sensor_observation"
    }

def image_work(image_b64, width):
    import base64
    raw = base64.b64decode(image_b64)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    old = im.size
    height = max(1, int(im.height * width / im.width))
    out = im.resize((width, height), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, format="JPEG", quality=85)
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return {"original_size": list(old), "resized_size": [width, height],
            "output_bytes": len(buf.getvalue()), "resized_image_b64": encoded}

@app.get("/health")
def health():
    return {"status": "ok", "node": NAME, "tier": TIER, "speed": SPEED,
            "delay_ms": DELAY, "cpu_limit": LIMIT}

@app.post("/run")
async def run(job: Job):
    queued_at = time.perf_counter()
    async with slot:
        queue_wait = time.perf_counter() - queued_at
        await asyncio.sleep(DELAY / 1000.0)
        started = time.perf_counter()
        if job.task_type == "image":
            result = await asyncio.to_thread(image_work, job.image_b64, job.target_width)
        else:
            result = await asyncio.to_thread(sensor_work, job.units, job.sensor)
        execution = time.perf_counter() - started
        total = time.perf_counter() - queued_at
    return {"task_id": job.task_id, "node": NAME, "tier": TIER,
            "queue_wait_s": queue_wait, "network_delay_s": DELAY/1000.0,
            "execution_s": execution, "worker_total_s": total,
            "energy_j": POWER * execution, "cost": COST * execution,
            "result": result}
