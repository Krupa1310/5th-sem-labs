import os, time, base64
import streamlit as st
import requests
import pandas as pd
from PIL import Image
from io import BytesIO

API=os.getenv("API_URL","http://localhost:8000")
st.set_page_config(page_title="Edge–Cloud Scheduler",page_icon="☁️",layout="wide")
st.title("Deadline-Aware Dynamic Task Scheduling")
st.caption("Edge–Fog–Cloud Continuum | Live workload orchestration and deadline monitoring")

def get(path,params=None):
    try: return requests.get(API+path,params=params,timeout=4).json()
    except Exception as e: return {"error":str(e)}
def post(path,data=None):
    try: return requests.post(API+path,json=data,timeout=10).json()
    except Exception as e: return {"error":str(e)}

with st.sidebar:
    st.header("Workload controls")
    algorithm=st.selectbox("Scheduling algorithm",["greedy","heuristic","fuzzy","hybrid","cloud_only","edge_first"])
    workload=st.radio("Application workload",["sensor","image"],format_func=lambda x:"Sensor monitoring" if x=="sensor" else "Image resizing")
    if workload == "sensor":
        dataset_info = get("/api/dataset")
        if dataset_info.get("status") == "ready":
            st.caption(f"Recorded source: {dataset_info.get('source')} · {dataset_info.get('records_loaded', 0):,} readings cached")
        else:
            st.caption("Recorded sensor dataset is loading or unavailable. Check scheduler logs if this persists.")
    count=st.slider("Number of tasks",5,150,30)
    rate=st.slider("Arrival rate (tasks/second)",0.5,10.0,3.0,0.5)
    k=st.slider("Deadline factor (larger = relaxed)",1.1,10.0,3.0,0.1)
    uploaded=None
    width=st.select_slider("Resize width",options=[128,256,320,480,640,800],value=320)
    if workload=="image":
        uploaded=st.file_uploader("Upload an image",type=["png","jpg","jpeg"])
    start=st.button("▶ Start dynamic workload",type="primary",use_container_width=True)
    reset=st.button("Reset dashboard",use_container_width=True)

if reset:
    post("/api/reset")
    st.session_state.pop("active_run",None)
    st.rerun()

if start:
    payload={"algorithm":algorithm,"workload":workload,"task_count":count,
             "arrival_rate":rate,"deadline_factor":k,"target_width":width}
    if workload=="image":
        if uploaded is None:
            st.error("Upload an image before starting the image workload.")
        else:
            payload["image_b64"]=base64.b64encode(uploaded.getvalue()).decode("ascii")
    if workload!="image" or uploaded is not None:
        result=post("/api/run",payload)
        if "run_id" in result:
            st.session_state["active_run"]=result["run_id"]
            st.success("Workload started.")
        else: st.error(result)

run_id=st.session_state.get("active_run")
nodes=get("/api/nodes")
st.subheader("Continuum nodes")
if isinstance(nodes,list):
    cols=st.columns(len(nodes))
    for col,n in zip(cols,nodes):
        with col:
            st.metric(n["name"],f'{n["speed"]:.1f} units/s')
            st.caption(f'{n["tier"].upper()} · {n["delay"]*1000:.0f} ms · {n["cpu"] if "cpu" in n else n.get("power",0)}')
            st.write("Active tasks:",n["active"])
            st.write("Health:",n["health"])
else: st.warning(nodes.get("error","Waiting for workers..."))

st.divider()
st.subheader("Live execution monitor")
if run_id:
    state=get("/api/state",{"run_id":run_id})
    m=state.get("metrics",{})
    a,b,c,d=st.columns(4)
    a.metric("Tasks completed",f'{m.get("completed",0)} / {m.get("total",0)}')
    b.metric("Deadline hit ratio",f'{m.get("dhr",0):.1f}%')
    c.metric("Average response",f'{m.get("avg_response_s",0):.3f} s')
    d.metric("Total energy",f'{m.get("energy_j",0):.2f} J')
    st.progress(min(1.0,m.get("completed",0)/max(1,m.get("total",1))))
    tasks=state.get("tasks",[])
    if tasks:
        df=pd.DataFrame(tasks)
        if workload == "sensor" and "sensor" in df.columns:
            sensor_columns = pd.json_normalize(df["sensor"]).add_prefix("sensor_")
            df = pd.concat([df.reset_index(drop=True), sensor_columns.reset_index(drop=True)], axis=1)
            st.caption("Sensor task values below are replayed from recorded Intel Berkeley Research Lab observations; source timestamps are retained.")
        if "selected_node" in df:
            st.subheader("Task placement")
            st.bar_chart(df["selected_node"].fillna("queued").value_counts())
        st.subheader("Task log")
        show=[c for c in ["task_id","task_type","status","selected_node","sensor_mote_id","sensor_source_timestamp","sensor_temperature_c","sensor_humidity_pct","sensor_light_lux","sensor_voltage_v","deadline_after_s","actual_response_s","deadline_met"] if c in df.columns]
        st.dataframe(df[show].tail(30),use_container_width=True,hide_index=True)
        if workload=="image":
            completed=[t for t in tasks if t.get("status")=="completed" and t.get("worker_result")]
            if completed:
                encoded=completed[-1]["worker_result"].get("result",{}).get("resized_image_b64")
                if encoded:
                    st.subheader("Example processed output")
                    st.image(base64.b64decode(encoded),caption="Resized by the selected Docker worker")
    if not state.get("run",{}).get("done",False):
        time.sleep(1)
        st.rerun()
    else:
        st.success("Workload completed. Change the algorithm and run again for comparison.")
else:
    st.info("Choose a workload and algorithm in the sidebar, then start a run to see live task placement and metrics.")

st.divider()
st.subheader("How to interpret the algorithms")
st.markdown("""
- **Greedy:** selects the feasible node with the earliest predicted finish time.
- **Heuristic:** uses least remaining slack to choose a deadline-aware placement.
- **Fuzzy:** scores slack, node load and network delay using fuzzy-style rules.
- **Hybrid:** filters out nodes predicted to miss the deadline, then ranks feasible nodes using fuzzy scoring.
- **Cloud-only / Edge-first:** baseline policies for comparison.
""")
