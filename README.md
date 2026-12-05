# SmartRoad AIoT

**IoT-based Road Monitoring & Safety Decision Support**

![ESP32](https://img.shields.io/badge/ESP32-IoT-526B42) ![MQTT](https://img.shields.io/badge/MQTT-TLS-526B42) ![Python](https://img.shields.io/badge/Python-3.13-526B42) ![Tests](https://img.shields.io/badge/Tests-29%20passed-526B42) ![Status](https://img.shields.io/badge/Status-Academic%20prototype-927B55)

| Project information | Details |
|---|---|
| Developer | Abd Alkareem Shafie |
| Student ID | 12241203 |
| University | An-Najah National University |
| Course | Internet of Things (IoT), 2026 |
| Contribution | Individual project |

**[Project report (PDF)](docs/SmartRoad-AIoT-Report.pdf)** · **[Wokwi simulation](https://wokwi.com/projects/481960013030710273)** · **[Validation evidence](docs/evidence/)**

## 1. Overview and motivation

Road operators need timely information about obstacles, poor visibility, rain and lighting conditions. SmartRoad AIoT combines an ESP32 road node with secure cloud communication, local warning actuators, historical storage and an interactive dashboard. An optional edge AI camera adds traffic context through vehicle and pedestrian detection and tracking.

The primary objective is a functional end-to-end IoT workflow: sensing, local processing, communication, application-level integration, monitoring and control. The intended users are road operators and traffic monitoring personnel. This is a simulated academic decision-support prototype, not a certified road safety system.

## 2. System architecture

```mermaid
flowchart TD
    S[Environmental sensors] --> R[ESP32 ROAD-01]
    R --> A[Streetlight / LEDs / OLED / buzzer]
    R -->|Wi-Fi / MQTT over TLS| M[EMQX Cloud]
    V[Recorded traffic video] --> C[Edge AI CAM-01]
    C -->|MQTT over TLS| M
    M --> B[Python MQTT backend]
    B --> E[Central risk engine]
    B --> D[(MongoDB Atlas)]
    E --> D
    D --> F[FastAPI]
    F --> H[Streamlit dashboard]
    H -->|Select or upload video and start analysis| C
    C -->|Local annotated frame preview| H
```

The ESP32 controls local actuators independently of the dashboard. The backend receives telemetry, persists readings and risk events, and evaluates available road and camera data. FastAPI exposes stored information to Streamlit. Annotated video frames are displayed locally rather than transported as video through MQTT.

## 3. Hardware and simulation

| Component | GPIO | Purpose |
|---|---|---|
| ESP32 | — | Local processing and Wi-Fi connectivity |
| DHT22 | 4 | Temperature and humidity |
| HC-SR04 | Trigger 26 / Echo 27 | Obstacle distance |
| LDR | 34 | Ambient light monitoring |
| Rain potentiometer | 35 | Simulated rain intensity |
| Visibility potentiometer | 36 | Simulated visibility |
| Red / yellow / green LEDs | 25 / 33 / 32 | Local risk indications |
| Streetlight LED | 18 | Automatic lighting |
| Buzzer | 23 | Audible warning |
| OLED | SDA 21 / SCL 22 | Local monitoring information |

**Simulation:** [SmartRoad AIoT — ROAD-01](https://wokwi.com/projects/481960013030710273)

Rain and visibility are simulated analog inputs, not calibrated physical sensors. The sensor sampling interval configured in the sketch is 2.5 seconds. Configure authorized MQTT credentials privately before running the simulation.

![Normal road simulation](docs/evidence/01_Wokwi/Normal_Low.png)

## 4. Technologies and project structure

| Layer | Technologies |
|---|---|
| Device and simulation | ESP32, Arduino C++, Wokwi |
| Connectivity | Wi-Fi, EMQX Cloud, MQTT, TLS |
| Application and persistence | Python, FastAPI, MongoDB Atlas |
| Monitoring | Streamlit, Plotly |
| Optional edge AI | Ultralytics YOLO, OpenCV, detection fusion and tracking |
| Validation | Pytest, simulated input changes, live MQTT tests |

```text
SmartRoad-IoT/
├── backend/              # MQTT ingestion, risk engine, database and API
├── dashboard/            # Monitoring UI and camera preview controls
├── edge/                 # Detection, fusion, tracking and video pipeline
├── iot/                  # MQTT client, configuration, topics and CA certificate
├── models/               # Model checkpoints (subject to redistribution rights)
├── samples/              # Sample image; local videos are ignored
├── simulation/           # Simulation reference: Wokwi link above
├── tests/                # Automated detection and MQTT tests
├── docs/
│   ├── evidence/         # Selected validation screenshots
│   ├── source_audit.md    # Model provenance notes
│   └── SmartRoad-AIoT-Report.pdf
├── .streamlit/
├── .env.example          # Configuration template, no real secrets
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## 5. Setup and configuration (Windows CMD)

Tested environment: Windows, Python 3.13.5, CPU inference. From the project root:

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

Create the `.env` file only for a fresh setup; do not overwrite an existing working configuration. Populate it with authorized credentials before launching the services.

| Configuration | Required action |
|---|---|
| MQTT_HOST / MQTT_PORT | Configure your EMQX broker hostname and TLS port (8883 in the tested setup) |
| MQTT_CA_CERT | Set the appropriate trusted CA certificate path |
| MQTT_CAMERA_USERNAME / MQTT_CAMERA_PASSWORD | Authorized camera credentials |
| MQTT_ESP32_USERNAME / MQTT_ESP32_PASSWORD | Authorized road-node credentials |
| MQTT_BACKEND_USERNAME / MQTT_BACKEND_PASSWORD | Authorized backend credentials |
| CAMERA_ID / ROAD_NODE_ID | Match the device identifiers and topic configuration |
| MONGODB_URI / MONGODB_DATABASE | Authorized MongoDB connection and database name |

Configure broker authorization rules for the three roles and permit the required topics defined in `iot/topics.py`. Authorize the running machine's IP address in MongoDB Atlas. Configure matching road-node credentials in a private Wokwi copy or other secure local simulation configuration. Do not publish real credentials in source files, screenshots or archives. The submitted template intentionally contains no passwords; authorized credentials and cloud access are prerequisites for a live demonstration.

## 6. Running the system

Activate the virtual environment in each terminal. Run only one instance of the MQTT backend.

**Terminal 1 — MQTT ingestion**

```cmd
python -m backend.mqtt_service
```

**Terminal 2 — API**

```cmd
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 3 — Dashboard**

```cmd
python -m streamlit run dashboard/app.py
```

- Dashboard: http://localhost:8501
- API documentation: http://127.0.0.1:8000/docs
- API and database health: http://127.0.0.1:8000/api/health

Start the Wokwi simulation. Confirm MQTT connectivity, change sensor inputs, and verify updated readings and historical records on the dashboard. Confirm the backend reports stored telemetry. If `Session taken over` appears repeatedly, check for duplicate MQTT clients with the same client ID and stop the duplicate service.

### Optional AI camera

In **Traffic Analytics**, select a local video or upload an authorized compatible traffic video and start analysis. The page displays periodically refreshed annotated frames. Use the stop control to end processing. Annotated video output is saved under `data/outputs/`.

Alternatively, place your own authorized video at `samples/videos/traffic_test.mp4` and run:

```cmd
python -m edge.pipeline --source samples/videos/traffic_test.mp4 --mqtt --preview --telemetry-interval 1
```

Use only one camera processing session at a time, whether launched from the dashboard or command line. Input videos and generated outputs are intentionally excluded from Git. The demonstration uses recorded video rather than a live physical camera stream.

## 7. Monitoring and risk assessment

The dashboard provides five pages: Overview, Traffic Analytics, Road Environment, Risk Events and Device Management. The central engine supports LOW, MODERATE, HIGH, CRITICAL and UNKNOWN states. Missing or stale telemetry is identified, and an incomplete assessment must not be interpreted as a confirmed safe road condition.

![Integrated dashboard](docs/evidence/04_Dashboard/Combined_Critical.png)

## 8. Validation and results

| Scenario | Expected behavior | Observed behavior |
|---|---|---|
| Normal conditions | Low road risk | LOW observed |
| Simulated rain | Estimated slipping risk indication | Rain/slip indication observed |
| Darkness | Automatic streetlight activation | Streetlight activated |
| Obstacle at 10 cm | Critical warning | CRITICAL observed |
| Obstacle removed | Road risk decreases if other hazards are absent | LOW → CRITICAL → LOW recorded |
| Camera and road telemetry | Combined assessment and dashboard update | Both available; CRITICAL observed during obstacle test |
| Both telemetry sources unavailable or stale | UNKNOWN assessment | UNKNOWN recorded |

The recovery sequence was recorded on December 5, 2026 at 20:04:07, 20:04:31 and 20:04:42 (local time). Camera telemetry was unavailable during this road-only test. A duplicate-client session conflict was observed during that run; subsequent logs showed reconnection and stored readings. A stable single-instance connection should be confirmed before the live demonstration.

### Automated tests

| Test group | Passed |
|---|---:|
| Local automated tests | 16 |
| Live MQTT device connection tests | 3 |
| Live authorized communication tests | 6 |
| Live authorization rejection tests | 4 |
| **Total across two test runs** | **29** |

No failures were reported in these runs on December 5, 2026. The 13 live tests are skipped by default and were separately enabled and passed in 9.14 seconds. They verify actual cloud connectivity and broker permissions using test clients; they do not establish physical sensor accuracy or AI detection accuracy.

```cmd
python -m pytest -q -rs
```

To run the complete suite, first stop active device publishers and the MQTT ingestion service to avoid mixing test payloads with real telemetry. With authorized cloud credentials configured:

```cmd
set RUN_MQTT_TESTS=1
python -m pytest -q
set RUN_MQTT_TESTS=
```

### Camera experiment

A recorded-video run on December 5, 2026 processed 600 frames at 7.03 processing FPS, with 55 unique vehicle tracking IDs, one unique pedestrian tracking ID and 20 telemetry messages queued. These are throughput and tracking measurements, not ground-truth detection accuracy or a guarantee of delivery of every queued message.

## 9. Supporting evidence

Ten selected screenshots document the principal functions and tests. See the [evidence directory](docs/evidence/) for the complete set.

| Evidence | Link |
|---|---|
| Critical obstacle and MQTT | [Screenshot](docs/evidence/01_Wokwi/Critical_Obstacle_MQTT.png) |
| Automatic lighting | [Screenshot](docs/evidence/01_Wokwi/Darkness_Streetlight.png) |
| Normal road conditions | [Screenshot](docs/evidence/01_Wokwi/Normal_Low.png) |
| Simulated rain | [Screenshot](docs/evidence/01_Wokwi/Rain_Slip_Risk.png) |
| AI detection and tracking | [Screenshot](docs/evidence/02_Edge_AI/Vehicle_Detection_Tracking.png) |
| Combined risk transitions | [Screenshot](docs/evidence/03_Backend/Combined_Risk_Transitions.png) |
| Stored MongoDB readings | [Screenshot](docs/evidence/03_Backend/MongoDB_Stored_Low_Critical.png) |
| Integrated dashboard | [Screenshot](docs/evidence/04_Dashboard/Combined_Critical.png) |
| Risk event history | [Screenshot](docs/evidence/04_Dashboard/Risk_Event_History.png) |
| Automated testing | [Screenshot](docs/evidence/05_Testing/Pytest_Results.png) |

The textual test summary above includes the later live MQTT run, regardless of the earlier baseline shown in the testing screenshot.

## 10. Security, limitations and future work

MQTT uses TLS, server certificate verification and separate role credentials. The Python camera publisher uses QoS 1; the observed ESP32 simulation publishes at QoS 0. Local secrets are excluded from Git and MongoDB Atlas uses IP access restrictions. Rotate any exposed credentials and review the Wokwi link and repository contents before sharing. Provide authorized demo access privately rather than committing passwords.

The road hardware is simulated. Rain, visibility and slipping risk are estimates, not physical measurements of precipitation, visibility distance or friction. AI detections may miss or misclassify objects, especially small or occluded objects. Processing speed is hardware-dependent and the browser preview is not a full-frame-rate video stream. Future work includes physical calibration, field testing and formal AI accuracy evaluation.

## 11. Individual contribution and credits

Abd Alkareem Shafie completed the IoT project individually, including simulation, local road logic, MQTT connectivity, backend integration, monitoring interface, AI integration and validation.

The fine-tuned YOLOv8n checkpoint is reused from a prior Advanced Machine Learning team project by Abd Alkareem Shafie and Bushra Hurani. The general detector is YOLO11n. Sample image source: [Palestine Vehicle Detection Dataset v2](https://universe.roboflow.com/s-workspace-2htpb/palestine-vehicle-detection/dataset/2), identified in project records as CC BY 4.0. Model provenance is documented in [source audit](docs/source_audit.md). Third-party models and media remain subject to applicable licenses and redistribution permissions; do not redistribute them without appropriate rights.

---
**SmartRoad AIoT** · An-Najah National University · IoT Course Project 2026
