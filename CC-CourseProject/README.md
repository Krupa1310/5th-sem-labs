# Deadline-Aware Dynamic Task Scheduling in the Edge–Cloud Continuum

A Docker-based course project demonstrating dynamic workload generation, deadline-aware placement, real CPU work, and a live Streamlit dashboard.

## What is included
- Five worker containers: two edge, one fog, two cloud.
- FastAPI scheduler with Greedy, Heuristic, Fuzzy, Hybrid, Cloud-only and Edge-first policies.
- Two executable workloads:
  - **Recorded sensor monitoring:** chronological readings from the Intel Berkeley Research Lab public sensor dataset (temperature, humidity, light and battery voltage).
  - **Image resizing:** upload a real image; a worker resizes it using Pillow.
- Dynamic arrivals, per-task deadlines, live task placement, deadline-hit ratio, response time, energy estimate and cost estimate.
- Streamlit dashboard at http://localhost:8501 and scheduler API at http://localhost:8000.

## Recorded sensor dataset
The sensor workload uses the **Intel Berkeley Research Lab sensor dataset**, collected from 54 Mica2Dot sensor motes deployed in the Intel Berkeley Research Lab. The original dataset contains about 2.3 million timestamped readings collected approximately every 31 seconds, with temperature (°C), relative humidity (%), light intensity (lux) and battery voltage (V).

Official dataset documentation and download:
https://db.csail.mit.edu/labdata/labdata.html

The scheduler downloads the official compressed `data.txt.gz` file on its first startup and caches up to 50,000 valid readings in memory. The compressed source file is persisted in the local `./data` folder through a Docker bind mount, so it is not downloaded again on each restart.

When a sensor run starts, the scheduler replays the same chronological slice of recorded observations for each algorithm. The dashboard's arrival-rate control determines how quickly those recorded observations are replayed as incoming tasks. Each task keeps the original sensor mote ID, source timestamp, epoch, temperature, humidity, light and voltage. This makes algorithm comparisons reproducible while allowing accelerated replay for a live demonstration.

**Be accurate when presenting it:** these are real historical sensor measurements replayed dynamically, not live readings from physical sensors. The original dataset's sampling interval is about 31 seconds; the project accelerates task arrivals according to the selected dashboard arrival rate.

Dataset acknowledgment: Peter Bodik, Wei Hong, Carlos Guestrin, Sam Madden, Mark Paskin and Romain Thibaux, *Intel Lab Data*, Intel Berkeley Research Lab / MIT CSAIL. The source page permits reuse and requests acknowledgment.

## Requirements
Docker Desktop running with internet access on first startup so the scheduler can download the public sensor dataset. Python on Windows is only needed if you want to run helper scripts outside Docker; the app itself runs in containers.

## Run on Windows PowerShell
Open PowerShell in the extracted project folder:

```powershell
docker compose down --remove-orphans
docker compose up --build -d
docker compose ps
```

Open **http://localhost:8501** in your browser.

Select Sensor monitoring or Image resizing, choose an algorithm, task count, arrival rate and deadline factor, then click **Start dynamic workload**. For image resizing, upload a JPG or PNG.

To check whether the recorded sensor dataset loaded:

```powershell
docker compose logs scheduler
```

The scheduler API also exposes dataset status at `http://localhost:8000/api/dataset`.

To stop:
```powershell
docker compose down
```

## Algorithm definitions used here
- Greedy: earliest predicted completion among nodes estimated to meet the deadline.
- Heuristic: least remaining slack among feasible placements.
- Fuzzy: rule-based score using normalized slack, load and network delay.
- Hybrid: feasibility filter followed by fuzzy ranking.
- Cloud-only and Edge-first are comparison baselines.

## Important implementation notes
- Tasks arrive online; the scheduler makes a decision as each task arrives and does not receive the future task list.
- Recorded sensor values come from the published Intel Lab dataset; task arrivals are replayed dynamically at the user-selected rate.
- Docker CPU limits, worker queues and actual task execution are real. The node speed, delay, power and cost parameters are configurable assumptions for this prototype.
- Energy and cost are estimates based on configured power/cost rates and measured worker execution time; they are not hardware power-meter readings.
- Image resizing operates on the image uploaded through the dashboard.
- This is a course-project prototype, not a production cloud orchestrator.

## Troubleshooting
- If the dashboard cannot connect, wait 20 seconds and refresh the page.
- If the sensor dataset is unavailable, check internet access from Docker Desktop and run `docker compose logs scheduler`. The scheduler must be restarted after connectivity is restored:
  `docker compose restart scheduler`
- Check services with `docker compose ps`.
- Inspect logs with `docker compose logs scheduler` or `docker compose logs dashboard`.
- If Docker reports insufficient CPU resources, reduce the `cpus` values in `docker-compose.yml`.
