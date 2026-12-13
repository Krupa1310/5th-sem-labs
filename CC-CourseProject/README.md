# DEADLINE-AWARE DYNAMIC TASK SCHEDULING IN THE EDGE–CLOUD CONTINUUM

## COURSE PROJECT

### Dynamic Workload Generation, Deadline-Aware Scheduling, Containerized Execution and Performance Analysis

**Application Domain:** Edge–Cloud Computing  
**Technology:** Python, FastAPI, Streamlit, Docker, Docker Compose, Pillow  
**Experiment:** Deadline-Aware Dynamic Task Scheduling  
**Dataset:** Intel Berkeley Research Lab Sensor Dataset

---

## 📑 Table of Contents

1. [Aim](#-aim)
2. [Problem Statement](#-problem-statement)
3. [Objectives](#-objectives)
4. [Technologies and Configuration](#-technologies-and-configuration)
5. [System Architecture](#-system-architecture)
6. [Project Structure](#-project-structure)
7. [Edge–Fog–Cloud Infrastructure](#-edgefogcloud-infrastructure)
8. [Scheduling Algorithms](#-scheduling-algorithms)
9. [Workload Generation](#-workload-generation)
10. [Intel Berkeley Sensor Dataset](#-intel-berkeley-sensor-dataset)
11. [Checkpoint 1 – Worker Container Deployment](#-checkpoint-1--worker-container-deployment)
12. [Checkpoint 2 – Scheduler API Development](#-checkpoint-2--scheduler-api-development)
13. [Checkpoint 3 – Dynamic Task Scheduling](#-checkpoint-3--dynamic-task-scheduling)
14. [Checkpoint 4 – Workload Execution](#-checkpoint-4--workload-execution)
15. [Checkpoint 5 – Dashboard and Performance Monitoring](#-checkpoint-5--dashboard-and-performance-monitoring)
16. [Execution](#-execution)
17. [Performance Observation Table](#-performance-observation-table)
18. [Performance Graphs and Screenshots](#-performance-graphs-and-screenshots)
19. [Results and Analysis](#-results-and-analysis)
20. [Demonstration Evidence](#-demonstration-evidence)
21. [Important Implementation Notes](#-important-implementation-notes)
22. [Troubleshooting](#-troubleshooting)
23. [Conclusion](#-conclusion)
24. [Authors](#-authors)

---

# 🎯 Aim

To design and implement a **deadline-aware dynamic task scheduling system** in the Edge–Fog–Cloud continuum using Docker containers.

The project aims to dynamically generate workloads, allocate incoming tasks to suitable computing nodes, execute real CPU workloads, and compare different scheduling algorithms based on deadline satisfaction, response time, energy consumption and estimated execution cost.

---

# 📌 Problem Statement

In modern distributed computing environments, applications generate a large number of tasks that need to be processed within specific deadlines.

Traditional scheduling approaches may not efficiently consider different computing capabilities, network delays, resource availability and task deadlines across edge, fog and cloud environments.

This project implements a **Deadline-Aware Dynamic Task Scheduling System** that distributes incoming tasks across multiple computing layers.

The system consists of:

- Two Edge Workers
- One Fog Worker
- Two Cloud Workers
- A FastAPI-based Scheduling Engine
- A Streamlit-based Monitoring Dashboard

Six scheduling approaches are implemented and compared:

- Greedy
- Heuristic
- Fuzzy
- Hybrid
- Cloud Only
- Edge First

The system supports two executable workloads:

1. Recorded Sensor Monitoring
2. Image Resizing

The performance of each algorithm is evaluated using deadline hit ratio, average response time, estimated energy consumption and estimated execution cost.

---

# 🎯 Objectives

The main objectives of this project are:

1. To design a dynamic task scheduling system for the Edge–Fog–Cloud continuum.
2. To implement multiple worker containers using Docker.
3. To develop a FastAPI-based scheduling engine.
4. To implement six different task scheduling algorithms.
5. To generate dynamic workloads with individual task deadlines.
6. To distribute tasks across edge, fog and cloud computing nodes.
7. To execute real CPU-intensive workloads.
8. To integrate the Intel Berkeley Research Lab sensor dataset.
9. To implement image resizing using the Pillow library.
10. To develop a Streamlit dashboard for live monitoring.
11. To measure deadline hit ratio and average response time.
12. To estimate energy consumption and execution cost.
13. To compare the performance of different scheduling algorithms.

---

# ⚙️ Technologies and Configuration

| Component | Technology / Configuration |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| Dashboard | Streamlit |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Image Processing | Pillow |
| Sensor Dataset | Intel Berkeley Research Lab Dataset |
| Worker Containers | 5 |
| Edge Workers | 2 |
| Fog Workers | 1 |
| Cloud Workers | 2 |
| Scheduling Algorithms | 6 |
| Workloads | Sensor Monitoring, Image Resizing |
| Dashboard Port | 8501 |
| Scheduler API Port | 8000 |
| Task Allocation | Dynamic and Deadline-Aware |
| Performance Metrics | Deadline Hit Ratio, Response Time, Energy and Cost |

---

# 🏗️ System Architecture

The proposed system follows an Edge–Fog–Cloud architecture.

The dashboard allows users to select a workload, scheduling algorithm, task count, arrival rate and deadline factor.

The FastAPI scheduler receives the workload and dynamically allocates each incoming task to an appropriate worker.

### Architecture Diagram

```text
                   USER
                     |
                     |
                     v
          +----------------------+
          |  STREAMLIT DASHBOARD |
          |     Port 8501        |
          +----------------------+
                     |
                     |
                     v
          +----------------------+
          |   FASTAPI SCHEDULER  |
          |     Port 8000        |
          +----------------------+
                     |
          +----------+----------+
          |          |          |
          v          v          v
      EDGE LAYER  FOG LAYER  CLOUD LAYER
          |          |          |
      +-------+   +-------+  +-------+
      | Edge 1|   | Fog 1 |  |Cloud 1|
      +-------+   +-------+  +-------+
      | Edge 2|              |Cloud 2|
      +-------+              +-------+
          |          |          |
          +----------+----------+
                     |
                     v
             TASK EXECUTION
                     |
                     v
           PERFORMANCE METRICS
                     |
                     v
          LIVE DASHBOARD RESULTS
```

### Main Components

**1. Streamlit Dashboard**

Provides the user interface to:

- Select workload type.
- Select scheduling algorithm.
- Configure task count.
- Configure task arrival rate.
- Configure deadline factor.
- Start dynamic workload execution.
- Monitor task placement and performance.

**2. FastAPI Scheduler**

Responsible for:

- Receiving incoming tasks.
- Maintaining worker information.
- Estimating task completion time.
- Evaluating task deadlines.
- Applying the selected scheduling algorithm.
- Assigning tasks to available workers.
- Collecting execution results.

**3. Worker Containers**

Five independent worker containers execute the assigned workloads across the edge, fog and cloud layers.

**4. Performance Monitoring**

The system calculates:

- Deadline hit ratio.
- Average response time.
- Estimated energy consumption.
- Estimated execution cost.
- Task completion information.

---

# 🖥️ Edge–Fog–Cloud Infrastructure

The system uses five worker containers distributed across three computing layers.

| Computing Layer | Number of Workers | Role |
|---|---:|---|
| Edge | 2 | Processes tasks close to the data source |
| Fog | 1 | Provides intermediate computing resources |
| Cloud | 2 | Provides centralized computing resources |
| **Total** | **5** | **Distributed task execution** |

### Edge Computing

Edge nodes are located close to the data source and are suitable for tasks requiring lower network delay.

### Fog Computing

Fog nodes provide an intermediate computing layer between edge devices and cloud infrastructure.

### Cloud Computing

Cloud nodes provide centralized computing resources for processing workloads that may require greater computational capacity.

---

# 📂 Project Structure

```text
CC-CourseProject/
│
├── Screenshots/
│   ├── 01_Dashboard_Overview.png
│   ├── 02_Greedy_Execution_Monitor.png
│   ├── 03_Greedy_Task_Log.png
│   ├── 04_Heuristic_Execution_Monitor.png
│   ├── 05_Fuzzy_Execution_Monitor.png
│   ├── 06_Hybrid_Execution_Monitor.png
│   └── 07_CloudOnly_IntelLab_Dataset.png
│
├── data/
│   └── data.txt.gz
│
├── docker-compose.yml
├── README.md
│
└── [Scheduler, Dashboard and Worker files]
```

*Note: The final folder structure depends on the actual implementation files. The sensor dataset file is downloaded and cached by the scheduler on first startup.*

---

# 🧠 Scheduling Algorithms

The project implements six scheduling approaches.

### 1. Greedy Algorithm

The Greedy algorithm selects the worker with the earliest predicted completion time among the nodes estimated to satisfy the task deadline.

**Working:**

1. Identify available computing nodes.
2. Estimate task completion time for each node.
3. Check deadline feasibility.
4. Select the feasible node with the earliest predicted completion time.
5. Assign the task.

### 2. Heuristic Algorithm

The Heuristic algorithm selects a feasible worker based on the least remaining task slack.

Task slack represents the difference between the task deadline and its predicted completion time.

### 3. Fuzzy Algorithm

The Fuzzy algorithm uses rule-based scoring based on:

- Normalized task slack.
- Worker load.
- Network delay.

The calculated fuzzy score is used to rank the available workers.

### 4. Hybrid Algorithm

The Hybrid algorithm combines feasibility checking with fuzzy-based ranking.

**Working:**

1. Identify available workers.
2. Filter workers based on deadline feasibility.
3. Calculate fuzzy scores for feasible workers.
4. Rank the workers.
5. Select the highest-ranked worker.

### 5. Cloud-Only Algorithm

This is a comparison baseline in which tasks are assigned to cloud computing resources only.

### 6. Edge-First Algorithm

This is a comparison baseline that prioritizes edge computing resources for task execution.

---

# 📥 Workload Generation

The system supports two different executable workloads.

## 1. Recorded Sensor Monitoring

The sensor monitoring workload uses historical readings from the Intel Berkeley Research Lab dataset.

Each incoming task contains:

- Sensor mote ID.
- Original source timestamp.
- Epoch.
- Temperature.
- Humidity.
- Light intensity.
- Battery voltage.

The recorded observations are replayed chronologically as incoming tasks.

The dashboard arrival-rate control determines how quickly the observations are replayed.

## 2. Image Resizing

The image resizing workload allows users to upload a real JPG or PNG image through the dashboard.

The uploaded image is processed by a selected worker using the Pillow library.

This workload demonstrates actual image processing instead of simulated task execution.

---

# 📡 Intel Berkeley Sensor Dataset

The project uses the **Intel Berkeley Research Lab Sensor Dataset**.

The dataset was collected using 54 Mica2Dot sensor motes deployed in the Intel Berkeley Research Lab.

### Dataset Information

| Parameter | Description |
|---|---|
| Dataset | Intel Lab Data |
| Sensor Devices | 54 Mica2Dot motes |
| Approximate Readings | 2.3 million |
| Sampling Interval | Approximately 31 seconds |
| Temperature | °C |
| Relative Humidity | % |
| Light Intensity | Lux |
| Battery Voltage | V |
| Source File | data.txt.gz |

### Official Dataset

https://db.csail.mit.edu/labdata/labdata.html

### Dataset Processing

1. The scheduler downloads the official compressed dataset during its first startup.
2. The downloaded dataset is cached in the local `./data` directory.
3. The scheduler loads up to 50,000 valid readings into memory.
4. The readings are replayed chronologically when a sensor workload starts.
5. The same chronological observation slice is used for each algorithm comparison.
6. The dashboard arrival rate controls the speed of task generation.

### Important Dataset Clarification

These are **real historical sensor measurements**, not live readings from physical sensors.

The original dataset has an approximate sampling interval of 31 seconds. The project accelerates the arrival of tasks according to the user-selected dashboard arrival rate.

This approach supports reproducible scheduling comparisons while demonstrating dynamic workload generation.

### Dataset Acknowledgment

Peter Bodik, Wei Hong, Carlos Guestrin, Sam Madden, Mark Paskin and Romain Thibaux, *Intel Lab Data*, Intel Berkeley Research Lab / MIT CSAIL.

---

# 🚀 Checkpoint 1 – Worker Container Deployment

Five worker containers were configured using Docker.

The workers are distributed across three computing layers:

- Edge Worker 1
- Edge Worker 2
- Fog Worker 1
- Cloud Worker 1
- Cloud Worker 2

Each worker receives tasks from the scheduler and performs the assigned workload.

Docker provides container isolation and allows CPU resource limits to be configured for individual workers.

---

# ⚙️ Checkpoint 2 – Scheduler API Development

The scheduling engine was developed using FastAPI.

The scheduler provides the central communication between the dashboard and the worker containers.

Its responsibilities include:

- Receiving workload requests.
- Generating task arrivals.
- Assigning deadlines to individual tasks.
- Selecting worker containers.
- Applying scheduling algorithms.
- Tracking task execution.
- Collecting performance measurements.

**Scheduler API:**

```text
http://localhost:8000
```

**Dataset Status API:**

```text
http://localhost:8000/api/dataset
```

---

# 🔄 Checkpoint 3 – Dynamic Task Scheduling

The scheduler processes tasks as they arrive.

It does not receive the complete future task list before making scheduling decisions.

For each incoming task:

1. The scheduler receives the task.
2. The task's deadline and workload information are considered.
3. Available worker information is evaluated.
4. The selected scheduling algorithm makes a placement decision.
5. The task is assigned to a worker.
6. The worker executes the actual workload.
7. The execution result is collected.
8. Performance metrics are updated.

This demonstrates online dynamic task scheduling.

---

# 🧪 Checkpoint 4 – Workload Execution

The system supports two workload execution modes.

### Sensor Monitoring

Historical sensor readings are converted into dynamically arriving tasks.

Each task retains its original sensor information and source timestamp.

### Image Resizing

A real image uploaded through the dashboard is resized using Pillow.

The selected worker performs the image processing operation.

Both workloads are executed inside the Docker-based Edge–Fog–Cloud environment.

---

# 📊 Checkpoint 5 – Dashboard and Performance Monitoring

A Streamlit dashboard was developed to monitor the complete scheduling process.

**Dashboard URL:**

```text
http://localhost:8501
```

The dashboard provides controls for:

- Workload selection.
- Scheduling algorithm selection.
- Number of tasks.
- Task arrival rate.
- Deadline factor.
- Starting dynamic workload execution.

### Performance Metrics

| Metric | Description |
|---|---|
| Deadline Hit Ratio | Percentage of tasks completed within their deadlines |
| Average Response Time | Average time taken for task responses |
| Energy Consumption | Estimated energy consumption in Joules |
| Execution Cost | Estimated cost based on configured cost rates |
| Task Completion | Number of successfully completed tasks |

---

# ⚙️ Execution

## Requirements

- Windows operating system.
- Docker Desktop installed.
- Docker Desktop running.
- Internet connection during the first sensor dataset download.
- Python on Windows is optional and required only for running helper scripts outside Docker.

The main application runs inside Docker containers.

## Step 1 – Open PowerShell

Navigate to the extracted project directory.

```powershell
cd path\to\CC-CourseProject
```

## Step 2 – Stop Previous Containers

```powershell
docker compose down --remove-orphans
```

## Step 3 – Build and Start Containers

```powershell
docker compose up --build -d
```

## Step 4 – Verify Running Containers

```powershell
docker compose ps
```

## Step 5 – Open the Dashboard

Open the browser and navigate to:

```text
http://localhost:8501
```

## Step 6 – Select Workload and Algorithm

Select:

- Sensor Monitoring or Image Resizing.
- Scheduling algorithm.
- Task count.
- Arrival rate.
- Deadline factor.

For image resizing, upload a JPG or PNG image.

## Step 7 – Start Dynamic Workload

Click:

```text
Start dynamic workload
```

The scheduler begins processing incoming tasks and distributing them across the worker containers.

## Step 8 – Check Sensor Dataset Status

Use the scheduler logs:

```powershell
docker compose logs scheduler
```

Alternatively, open:

```text
http://localhost:8000/api/dataset
```

## Step 9 – Stop the Application

```powershell
docker compose down
```

---

# 📈 Performance Observation Table

## Sensor Monitoring – 30 Tasks

The following table presents the observed performance of the six scheduling algorithms for a sensor monitoring workload containing 30 tasks.

| Algorithm | Deadline Hit Ratio | Avg. Response Time (s) | Energy (J) |
|---|---:|---:|---:|
| Greedy | 86.7% | 0.373 | 289.92 |
| Heuristic | 26.7% | 0.756 | 217.10 |
| Fuzzy | 80.0% | 0.394 | 153.23 |
| Hybrid | 83.3% | 0.350 | 138.42 |
| Edge First | 70.0% | 0.365 | 132.68 |
| Cloud Only | 83.3% | 0.357 | 291.48 |

**Tasks Completed:** 30/30 by all six algorithms.

---

# 🖼️ Performance Graphs and Screenshots

The following screenshots provide visual evidence of the dashboard, task execution, scheduling decisions and performance monitoring.

## 1. Dashboard Overview

The dashboard provides the interface for selecting workloads, scheduling algorithms and execution parameters.

![Dashboard Overview](Screenshots/01_Dashboard_Overview.png)

## 2. Greedy Execution Monitor

Shows the execution monitoring results for the Greedy scheduling algorithm.

![Greedy Execution Monitor](Screenshots/02_Greedy_Execution_Monitor.png)

## 3. Greedy Task Log

Shows the task execution and scheduling information generated during Greedy algorithm execution.

![Greedy Task Log](Screenshots/03_Greedy_Task_Log.png)

## 4. Heuristic Execution Monitor

Shows the execution monitoring results for the Heuristic scheduling algorithm.

![Heuristic Execution Monitor](Screenshots/04_Heuristic_Execution_Monitor.png)

## 5. Fuzzy Execution Monitor

Shows the execution monitoring results for the Fuzzy scheduling algorithm.

![Fuzzy Execution Monitor](Screenshots/05_Fuzzy_Execution_Monitor.png)

## 6. Hybrid Execution Monitor

Shows the execution monitoring results for the Hybrid scheduling algorithm.

![Hybrid Execution Monitor](Screenshots/06_Hybrid_Execution_Monitor.png)

## 7. Cloud-Only Execution and Intel Lab Dataset

Demonstrates the Cloud-Only scheduling execution and the integration of the Intel Berkeley sensor dataset.

![Cloud Only Intel Lab Dataset](Screenshots/07_CloudOnly_IntelLab_Dataset.png)

---

# 🔍 Results and Analysis

The sensor monitoring workload was executed using 30 tasks for each of the six scheduling algorithms.

All algorithms successfully completed 30 out of 30 tasks.

### 1. Deadline Hit Ratio

The observed deadline hit ratios were:

```text
Greedy       → 86.7%
Heuristic    → 26.7%
Fuzzy        → 80.0%
Hybrid       → 83.3%
Edge First   → 70.0%
Cloud Only   → 83.3%
```

The Greedy algorithm achieved the highest deadline hit ratio of **86.7%**.

The Heuristic algorithm achieved the lowest deadline hit ratio of 26.7%.

### 2. Average Response Time

The average response times were:

```text
Greedy       → 0.373 seconds
Heuristic    → 0.756 seconds
Fuzzy        → 0.394 seconds
Hybrid       → 0.350 seconds
Edge First   → 0.365 seconds
Cloud Only   → 0.357 seconds
```

The Hybrid algorithm achieved the lowest average response time of **0.350 seconds**.

This indicates better response-time performance among the tested algorithms.

### 3. Energy Consumption

The estimated energy consumption was:

```text
Greedy       → 289.92 J
Heuristic    → 217.10 J
Fuzzy        → 153.23 J
Hybrid       → 138.42 J
Edge First   → 132.68 J
Cloud Only   → 291.48 J
```

The Edge First algorithm achieved the lowest estimated energy consumption of **132.68 Joules**.

The Cloud Only algorithm showed the highest estimated energy consumption of 291.48 Joules.

### 4. Overall Performance Comparison

Based on the observed results:

- Greedy achieved the highest deadline hit ratio.
- Hybrid achieved the lowest average response time.
- Edge First achieved the lowest estimated energy consumption.
- Cloud Only showed the highest estimated energy consumption.
- Heuristic showed the lowest deadline hit ratio.
- All six algorithms completed all 30 tasks.

### 5. Best Overall Balanced Algorithm

The Hybrid algorithm achieved a good balance between deadline satisfaction, response time and energy consumption.

Its observed results were:

```text
Deadline Hit Ratio → 83.3%
Average Response Time → 0.350 seconds
Energy Consumption → 138.42 Joules
```

Therefore, **Hybrid was identified as the best overall balanced algorithm** based on the observed sensor monitoring results.

---

# 🖥️ Demonstration Evidence

The following screenshots demonstrate the major components and execution stages of the project.

| No. | Evidence |
|---:|---|
| 01 | Dashboard Overview |
| 02 | Greedy Execution Monitor |
| 03 | Greedy Task Log |
| 04 | Heuristic Execution Monitor |
| 05 | Fuzzy Execution Monitor |
| 06 | Hybrid Execution Monitor |
| 07 | Cloud-Only Execution and Intel Lab Dataset |

All screenshots are available in the `Screenshots/` directory.

---

# 📝 Important Implementation Notes

1. Tasks arrive dynamically, and the scheduler makes decisions as each task arrives.
2. The scheduler does not receive the complete future task list in advance.
3. Sensor values are obtained from the published Intel Berkeley Research Lab dataset.
4. Sensor task arrivals are accelerated according to the dashboard arrival-rate setting.
5. The same chronological sensor observation slice is used for algorithm comparisons.
6. Docker CPU limits and worker queues are used for actual containerized task execution.
7. Image resizing operates on real images uploaded through the dashboard.
8. Worker speed, network delay, power and cost parameters are configurable prototype assumptions.
9. Energy and cost values are estimates based on configured rates and measured worker execution time.
10. Energy consumption values are not readings from physical hardware power meters.

**Project Scope:** This project is a course-project prototype demonstrating dynamic scheduling and task execution in the Edge–Fog–Cloud continuum. It is not a production cloud orchestrator.

---

# 🛠️ Troubleshooting

### 1. Dashboard Cannot Connect

Wait approximately 20 seconds and refresh the browser.

Check the running services:

```powershell
docker compose ps
```

### 2. Sensor Dataset Is Not Available

Check the scheduler logs:

```powershell
docker compose logs scheduler
```

Verify internet connectivity from Docker Desktop.

After connectivity is restored, restart the scheduler:

```powershell
docker compose restart scheduler
```

### 3. Check Scheduler Logs

```powershell
docker compose logs scheduler
```

### 4. Check Dashboard Logs

```powershell
docker compose logs dashboard
```

### 5. Insufficient CPU Resources

If Docker reports insufficient CPU resources, reduce the configured `cpus` values in `docker-compose.yml`.

---

# ✅ Conclusion

The **Deadline-Aware Dynamic Task Scheduling in the Edge–Cloud Continuum** project was successfully implemented using Python, FastAPI, Streamlit and Docker.

The system consists of five worker containers distributed across Edge, Fog and Cloud computing layers.

Six scheduling algorithms were implemented and compared using dynamic task arrivals and individual task deadlines.

Two executable workloads were integrated:

- Recorded sensor monitoring using historical measurements from the Intel Berkeley Research Lab dataset.
- Image resizing using real images uploaded through the dashboard.

The experimental results showed that:

- **Greedy achieved the highest deadline hit ratio of 86.7%.**
- **Hybrid achieved the lowest average response time of 0.350 seconds.**
- **Edge First achieved the lowest estimated energy consumption of 132.68 Joules.**
- **Hybrid provided the best overall balance** among the evaluated performance metrics.
- All six algorithms successfully completed all 30 tasks.

Thus, the project demonstrates how dynamic task scheduling can distribute workloads across edge, fog and cloud computing environments while considering task deadlines, execution performance, estimated energy consumption and cost.

---

#  Authors

1. **Monika B**
2. **Krupa Akki**
3. **Srujana V**
4. **Srujana Patil**

