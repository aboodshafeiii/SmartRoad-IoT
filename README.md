# SmartRoad AIoT

**IoT-based Road Monitoring and Safety Decision Support**

- **Developer:** Abd Alkareem Shafie
- **Student ID:** 12241203
- **University:** An-Najah National University
- **Course:** Internet of Things (IoT), 2026
- **Contribution:** Individual project; IoT simulation, connectivity, integration, dashboard and validation.

## Overview and motivation

SmartRoad AIoT monitors environmental road conditions and traffic activity to support road operators and traffic monitoring personnel. An ESP32 road node senses environmental conditions, performs local processing and controls warning actuators. Secure MQTT connects the road node and an optional AI traffic camera to a central backend, database and monitoring dashboard.

## System architecture

```mermaid
flowchart TD
    S[Environmental sensors] --> R[ESP32 ROAD-01]
    R --> A[Streetlight LEDs OLED buzzer]
    R -->|Wi-Fi MQTT TLS| M[EMQX Cloud]
    V[Recorded traffic video] --> C[Edge AI CAM-01]
    C -->|MQTT TLS| M
    M --> B[Python MQTT backend]
    B --> E[Central risk engine]
    B --> D[(MongoDB Atlas)]
    E --> D
    D --> F[FastAPI]
    F --> H[Streamlit dashboard]
    H -->|Select or upload video and start analysis| C
    C -->|Local annotated frame preview| H
```

## Hardware and simulation

| Component | Purpose |
|---|---|
| ESP32 | Local sensing, processing and Wi-Fi communication |
| DHT22 | Temperature and humidity |
| HC-SR04 | Obstacle distance |
| LDR | Ambient light and automatic streetlight control |
| Simulated analog inputs | Rain intensity and visibility |
| LEDs and buzzer | Local warning indications |
| OLED | Local monitoring information |

[Wokwi simulation](https://wokwi.com/projects/481960013030710273). Configure authorized MQTT credentials privately before running. The hardware is simulated; rain and visibility inputs are simulated rather than calibrated physical measurements.

## Software and project structure

Python, Arduino C++, Wokwi, EMQX MQTT, TLS, MongoDB Atlas, FastAPI, Streamlit, Plotly, OpenCV, Ultralytics YOLO and Pytest.

- `iot/`: MQTT configuration, topics and secure client.
- `backend/`: ingestion, persistence, risk evaluation and API.
- `edge/`: dual-model detection, fusion, tracking and video processing.
- `dashboard/`: monitoring UI and camera preview controls.
- `models/`: model checkpoints, subject to redistribution rights.
- `tests/`: automated tests.
- `docs/evidence/`: selected implementation and validation screenshots.
- `.env.example`: configuration template without real secrets.

## Setup (Windows CMD)

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

Use the tested Python environment where possible. Configure the MQTT broker hostname, port, CA certificate and authorized camera, ESP32 and backend credentials according to `.env.example`. Configure `MONGODB_URI` and `MONGODB_DATABASE` and authorize the machine's IP address in MongoDB Atlas. Keep all real credentials private. Configure matching device identifiers and topic settings in Wokwi.

## Reproduce the demonstration

From the project root, activate the virtual environment in each terminal.

Terminal 1 — MQTT ingestion:

```cmd
python -m backend.mqtt_service
```

Terminal 2 — API:

```cmd
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Terminal 3 — dashboard:

```cmd
python -m streamlit run dashboard/app.py
```

Open http://localhost:8501. API documentation: http://127.0.0.1:8000/docs. Health endpoint: http://127.0.0.1:8000/api/health.

Start the Wokwi simulation and change sensor inputs. Observe telemetry, risk assessment, actuator behavior and history in the dashboard.

### Optional AI traffic camera

Open **Traffic Analytics**, select a local video or upload a compatible recorded traffic video, then start analysis. The dashboard displays periodically refreshed annotated frames during processing. Use the stop control to end analysis. The pipeline also saves an annotated video locally under `data/outputs/`.

Alternatively, place your own authorized test video at `samples/videos/traffic_test.mp4` and run:

```cmd
python -m edge.pipeline --source samples/videos/traffic_test.mp4 --mqtt --preview --telemetry-interval 1
```

Use only one camera processing session at a time to avoid duplicate MQTT client connections. Videos and generated outputs are excluded from version control. The demonstration uses recorded video, not a live physical camera stream.

## Monitoring and risk assessment

The dashboard includes Overview, Traffic Analytics, Road Environment, Risk Events and Device Management. The backend evaluates camera and road telemetry, stores readings and risk events in MongoDB, and exposes them through the API. Risk states include LOW, MODERATE, HIGH, CRITICAL and UNKNOWN. Missing or unavailable telemetry is identified rather than treated as a confirmed safe condition.

## Validation

| Scenario | Expected behavior | Observed behavior |
|---|---|---|
| Normal conditions | Low risk | LOW observed |
| Simulated rain | Identify estimated slipping risk | Rain/slip indication observed |
| Darkness | Automatic streetlight activation | Streetlight activated |
| Obstacle at 10 cm | Critical road warning | CRITICAL observed |
| Combined camera and road data | Central assessment and dashboard update | Both sources available; CRITICAL observed during obstacle test |

See [selected evidence](docs/evidence/) for screenshots of the simulation, AI processing, database, dashboard and tests.

```cmd
python -m pytest -q -rs
```

Recorded pre-camera-feed-change baseline: 16 passed, 13 live MQTT tests skipped, zero failures. Live integration was also exercised manually. Re-run the suite after changes before submission.

A December 5, 2026 recorded-video run processed 600 frames at 7.03 processing FPS, with 55 unique vehicle tracking IDs, one unique pedestrian tracking ID and 20 telemetry messages queued. These are tracking and throughput measurements, not ground-truth detection accuracy or proof of delivery of every queued message.

## Security and limitations

MQTT uses TLS and separate client credentials. The Python camera publisher uses QoS 1; the observed ESP32 simulation published at QoS 0. Local secrets are excluded from Git. MongoDB Atlas uses IP access restrictions. Do not expose credentials in Wokwi, screenshots or submission archives.

This is an academic prototype, not a certified road safety system. AI detections may miss or misclassify objects, especially distant or occluded objects. Processing speed depends on hardware; the web preview is periodically refreshed rather than full-frame-rate streaming. Estimated slip risk is not a direct friction measurement. Physical deployment and formal detection accuracy evaluation are future work.

## Credits and rights

The fine-tuned YOLOv8n checkpoint was reused from a prior Advanced Machine Learning team project by Abd Alkareem Shafie and Bushra Hurani. The general detector is YOLO11n. Original sample image source: [Palestine Vehicle Detection Dataset v2](https://universe.roboflow.com/s-workspace-2htpb/palestine-vehicle-detection/dataset/2), identified in the project as CC BY 4.0. Third-party models and media remain subject to their respective licenses and permissions. Do not redistribute test footage or model weights without appropriate rights.
