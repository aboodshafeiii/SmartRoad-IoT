# SmartRoad AIoT

SmartRoad monitors road conditions and alerts operators when the risk changes. It combines a simulated ESP32 road node, an optional AI camera, a central risk engine and a Streamlit dashboard. Node-RED reads the central assessment and records alerts locally.

**[Final report (PDF)](docs/SmartRoad-AIoT-Report.pdf)** · **[Presentation (PPTX, 5 slides)](docs/SmartRoad-AIoT-presentation.pptx)** · **[Wokwi simulation](https://wokwi.com/projects/481960013030710273)**

**[Node-RED flow (JSON)](node_red/flows.json)** · **[Windows setup](node_red/README.md#start-on-windows)** · **[Validation evidence](docs/evidence/)** · **[Live test results](#live-wokwi-test)**

| Project information | Details |
|---|---|
| Student | Abd Alkareem Shafie |
| Student ID | 12241203 |
| University | An-Najah National University |
| Course | Internet of Things (IoT), 2026 |
| Contribution | Individual project |

## 1. Project overview

The ESP32 measures obstacle distance, temperature, humidity and light. Two controls simulate rain and visibility. The road node can warn locally even when the dashboard is closed. The optional camera detects and tracks vehicles and pedestrians in recorded video.

The original project was submitted on December 5, 2026. On December 24, I tested the Node-RED extension with live Wokwi readings. Nine critical readings produced one CRITICAL alert. When fresh readings confirmed LOW, Node-RED sent one risk recovery message.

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
    F -->|GET /api/overview| N[Local Node-RED flow]
    N -->|Changes only| L[Debug panel and alerts.log]
    H -->|Select or upload video and start analysis| C
    C -->|Local annotated frame preview| H
```

The Python MQTT service stores readings in MongoDB Atlas. The central engine evaluates the available road and camera data and saves an event when the assessment changes. Streamlit and Node-RED read FastAPI independently. Only the dashboard controls video analysis. The annotated video preview stays on the local computer.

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

The [Wokwi sketch](https://wokwi.com/projects/481960013030710273) samples the sensors every 2.5 seconds. Network and simulation delays can increase the time between readings at the backend. The rain and visibility controls represent simulated conditions.

![Normal road simulation](docs/evidence/01_Wokwi/Normal_Low.png)

## 4. Technologies and project structure

| Layer | Technologies |
|---|---|
| Device and simulation | ESP32, Arduino C++, Wokwi |
| Connectivity | Wi-Fi, EMQX Cloud, MQTT, TLS |
| Application and persistence | Python, FastAPI, MongoDB Atlas |
| Monitoring | Streamlit, Plotly |
| Local alerts | Node-RED 4.1.20 on Node.js 22.17.0 |
| Optional edge AI | Ultralytics YOLO, OpenCV, detection fusion and tracking |
| Validation | Pytest, Node.js tests, live Wokwi and MQTT tests, historical replay |

```text
SmartRoad-IoT/
├── backend/              # MQTT ingestion, risk engine, database and API
├── dashboard/            # Monitoring UI and camera preview controls
├── edge/                 # Detection, fusion, tracking and video pipeline
├── iot/                  # MQTT client, configuration, topics and CA certificate
├── node_red/             # Alert flow, local launcher and tests
├── models/               # Model checkpoints (subject to redistribution rights)
├── samples/              # Sample image and optional local videos
├── simulation/           # Simulation reference: Wokwi link above
├── tests/                # Automated detection and MQTT tests
├── docs/
│   ├── evidence/         # Screenshots, alert extracts and test timeline
│   ├── source_audit.md   # Model provenance notes
│   ├── SmartRoad-AIoT-presentation.pptx
│   └── SmartRoad-AIoT-Report.pdf
├── .streamlit/
├── .env.example          # Configuration template with blank passwords
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## 5. Setup and configuration (Windows CMD)

I tested the project on Windows with Python 3.13.5 and CPU inference. For a **new installation**, open Command Prompt in the repository root and run the following commands. Skip this step if you already have a working environment.

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
```

Enter your authorized connection details in the local `.env` file. The [configuration template](.env.example) includes role names but leaves the passwords and MongoDB connection string blank.

| Configuration | Required action |
|---|---|
| MQTT_HOST / MQTT_PORT | Configure your EMQX broker hostname and TLS port (8883 in the tested setup) |
| MQTT_CA_CERT | Set the appropriate trusted CA certificate path |
| MQTT_CAMERA_USERNAME / MQTT_CAMERA_PASSWORD | Authorized camera credentials |
| MQTT_ESP32_USERNAME / MQTT_ESP32_PASSWORD | Authorized road-node credentials |
| MQTT_BACKEND_USERNAME / MQTT_BACKEND_PASSWORD | Authorized backend credentials |
| CAMERA_ID / ROAD_NODE_ID | Match the device identifiers and topic configuration |
| MONGODB_URI / MONGODB_DATABASE | Authorized MongoDB connection and database name |

Give each MQTT role access to the required topics in [iot/topics.py](iot/topics.py). Allow the computer's IP address in MongoDB Atlas. Enter the matching ESP32 credentials privately in your Wokwi copy. Keep credentials out of source files, screenshots and shared archives.

## 6. Running the system

Open separate terminals in the project root. Run `.venv\Scripts\activate` in each Python terminal. Start only one MQTT backend.

### Terminal 1 — MQTT ingestion

```cmd
python -m backend.mqtt_service
```

### Terminal 2 — API

```cmd
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Terminal 3 — Dashboard

```cmd
python -m streamlit run dashboard/app.py
```

Open the [dashboard](http://localhost:8501). The [API documentation](http://127.0.0.1:8000/docs) and [health endpoint](http://127.0.0.1:8000/api/health) are available while FastAPI is running.

### Terminal 4 — Local Node-RED alerts

Follow the [one-time Windows setup](node_red/README.md#start-on-windows) if Node-RED is missing. Start the flow from the project root.

```cmd
node_red\start.cmd
```

Open the [local editor](http://127.0.0.1:1880) and select **Debug**. The launcher loads [flows.json](node_red/flows.json) automatically. The flow needs no MQTT or database credentials. It writes each alert to `node_red/alerts.log` with a UTC timestamp.

Start your private Wokwi simulation and confirm that new readings reach Streamlit. Use the [live demonstration steps](node_red/README.md#live-demonstration) to test alerts and recovery. If the MQTT log repeatedly shows `Session taken over`, check for another client using the same ID.

### Optional AI camera

In **Traffic Analytics**, select a local video or upload an authorized compatible traffic video and start analysis. The page displays periodically refreshed annotated frames. Use the stop control to end processing. Annotated video output is saved under `data/outputs/`.

For command-line analysis, save an authorized video as `samples/videos/traffic_test.mp4` and run the following command.

```cmd
python -m edge.pipeline --source samples/videos/traffic_test.mp4 --mqtt --preview --telemetry-interval 1
```

Run one camera session at a time. Git ignores input videos and generated outputs.

## 7. Monitoring and risk assessment

The dashboard has five pages. **Overview** summarizes the system. **Traffic Analytics** shows camera readings and video controls. **Road Environment** shows sensor readings. **Risk Events** lists past assessments. **Device Management** shows the status of each device.

The central engine reports LOW, MODERATE, HIGH, CRITICAL or UNKNOWN. The dashboard identifies missing inputs. A road-only LOW result describes the available road data and cannot confirm conditions outside that coverage.

![Integrated dashboard](docs/evidence/04_Dashboard/Combined_Critical.png)

### How the alerts work

Every five seconds, Node-RED reads the central risk level, availability flags, device status and latest readings from `GET /api/overview`.

- **Risk** — HIGH and CRITICAL trigger one alert on entry. A LOW recovery requires fresh road data and any camera data used during the incident. MODERATE and UNKNOWN keep the alert open.
- **Stale data** — A reading older than 30 seconds can trigger a warning even if the device still reports online. Each device has a separate recovery notification. The flow checks reading times because the backend only saves changed risk events.
- **API failures** — A failed request, four-second timeout or invalid response raises an API alert. The flow keeps its last known device and incident states. The next valid response confirms API recovery.

An event shorter than the polling interval can be missed. Restarting Node-RED resets the alert state in memory.

## 8. Validation and results

### Live Wokwi test

On December 24, 2026, I tested Node-RED with the optional camera off. I compared 22 ROAD-01 readings and seven central assessments with the [live log](docs/evidence/06_Node_RED/Live_Alerts.txt). The [timeline](docs/evidence/06_Node_RED/Live_Wokwi.csv) covers the first normal reading through the LOW recovery.

| Time (UTC) | Live observation | Node-RED result |
|---|---|---|
| 20:57:43 | About 151 cm, LOW | ROAD-01 recovered |
| 20:59:28 | Data stopped for over 30 seconds while status still showed online | Stale warning and UNKNOWN |
| 21:04:14 | Obstacle moved close and settled at 10.07 cm | One CRITICAL alert across nine critical readings |
| 21:04:49–21:04:59 | A gap ended while the obstacle was still present | Device recovery without a second CRITICAL alert or a false LOW |
| 21:06:09 | Another gap before the obstacle was removed | Stale warning and UNKNOWN |
| 21:07:59 | Fresh data returned and distance reached 150.30 cm | One road-only LOW recovery |

![Live Node-RED flow with the critical alert, stale warnings and LOW recovery](docs/evidence/06_Node_RED/Live_Recovery.png)

### Separate replay and connection tests

- **Historical replay** — A test copy of the flow used December 5 records over 23 polls. Three consecutive CRITICAL polls produced one warning. The replay also confirmed LOW recovery and the loss and return of road telemetry. [Replay screenshot](docs/evidence/06_Node_RED/History_Replay.png) · [Replay log](docs/evidence/06_Node_RED/History_Replay.txt)
- **API outage** — I disconnected a local test relay for 16 seconds. Node-RED logged one API failure and one recovery. FastAPI and Streamlit stayed online. [Test log](docs/evidence/06_Node_RED/API_Outage_Test.txt)
- **Software checks on December 24** — Seven flow tests and one history replay test passed. The flow tests covered HIGH, while the live obstacle test reached CRITICAL. The existing Python suite passed 16 tests and skipped 13 optional live MQTT tests. All five Streamlit pages rendered without errors in AppTest. [Test commands](node_red/README.md#verify-the-flow)

### Original scenarios — December 5, 2026

| Scenario | Expected behavior | Observed behavior |
|---|---|---|
| Normal conditions | Low road risk | LOW observed |
| Simulated rain | Estimated slipping risk indication | Rain/slip indication observed |
| Darkness | Automatic streetlight activation | Streetlight activated |
| Obstacle at 10 cm | Critical warning | CRITICAL observed |
| Obstacle removed | Road risk decreases if other hazards are absent | LOW → CRITICAL → LOW recorded |
| Camera and road telemetry | Combined assessment and dashboard update | Both available; CRITICAL observed during obstacle test |
| Both telemetry sources unavailable or stale | UNKNOWN assessment | UNKNOWN recorded |

The December 5 road-only test recorded LOW at 20:04:07, CRITICAL at 20:04:31 and LOW at 20:04:42 local time. A duplicate MQTT client caused a session conflict during that run. Later logs confirmed reconnection and stored readings.

### Original automated tests — December 5, 2026

| Test group | Passed |
|---|---:|
| Local automated tests | 16 |
| Live MQTT device connection tests | 3 |
| Live authorized communication tests | 6 |
| Live authorization rejection tests | 4 |
| **Total across two test runs** | **29** |

On December 5, all 29 tests passed across two runs. The 13 live MQTT tests passed in a separate 9.14-second run. They check cloud access and broker permissions. They do not measure sensor or AI accuracy.

The default test command skips live MQTT tests.

```cmd
python -m pytest -q -rs
```

For a separate live MQTT test, first stop active publishers and the ingestion service so test messages stay out of the project history. Use authorized cloud credentials.

```cmd
set RUN_MQTT_TESTS=1
python -m pytest -q
set RUN_MQTT_TESTS=
```

### Camera experiment

A recorded-video run on December 5, 2026 processed 600 frames at 7.03 processing FPS, with 55 unique vehicle tracking IDs, one unique pedestrian tracking ID and 20 telemetry messages queued. These are throughput and tracking measurements, not ground-truth detection accuracy or a guarantee of delivery of every queued message.

## 9. Supporting evidence

The original screenshots and [Node-RED evidence](docs/evidence/06_Node_RED/) document the two test dates. See the [evidence directory](docs/evidence/) for the complete set.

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
| Live Node-RED alerts | [Normal](docs/evidence/06_Node_RED/Live_Normal.png) · [Stale](docs/evidence/06_Node_RED/Live_Stale.png) · [Critical](docs/evidence/06_Node_RED/Live_Critical.png) · [Recovery](docs/evidence/06_Node_RED/Live_Recovery.png) |

The original testing screenshot shows an earlier run. The December 5 results table also includes the later live MQTT tests.

## 10. Security, limitations and future work

MQTT uses TLS with server certificate verification and separate accounts for each role. The Python camera publisher uses QoS 1. The Wokwi ESP32 published at QoS 0 during testing. MongoDB Atlas restricts access by IP address. Keep the Node-RED editor on the local computer and share demo credentials privately.

SmartRoad is an academic prototype. Simulated rain, visibility and slip risk do not measure real road friction or weather. The AI can miss or misclassify small or partly hidden objects. Processing speed depends on the computer. Future work includes physical calibration, field testing and a formal evaluation of detection accuracy.

## 11. Individual contribution and credits

Abd Alkareem Shafie completed the IoT project individually, including simulation, local road logic, MQTT connectivity, backend integration, monitoring interface, AI integration, local alert automation and validation.

The fine-tuned YOLOv8n checkpoint is reused from a prior Advanced Machine Learning team project by Abd Alkareem Shafie and Bushra Hurani. The general detector is YOLO11n. The sample image comes from [Palestine Vehicle Detection Dataset v2](https://universe.roboflow.com/s-workspace-2htpb/palestine-vehicle-detection/dataset/2), identified in project records as CC BY 4.0. Model provenance is documented in [source audit](docs/source_audit.md). Check redistribution rights before sharing third-party models or media.

---
**SmartRoad AIoT** · An-Najah National University · IoT Course Project 2026
