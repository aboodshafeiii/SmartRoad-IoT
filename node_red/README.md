# SmartRoad local alerts

Node-RED reads the central risk level and device status from FastAPI every five seconds. It sends changes to Debug and a local log. Streamlit remains the dashboard. The [exported flow](flows.json) uses built-in nodes and needs no broker or database credentials.

## Start on Windows

Run these commands from the repository root in Command Prompt. Keep the existing MQTT service and FastAPI running. Use just one MQTT backend.

```cmd
node --version
npm.cmd --version
where node-red.cmd
if exist node_red\.runtime\node_modules\.bin\node-red.cmd echo Local Node-RED found
```

If either check finds Node-RED, skip installation. Otherwise, install it once inside this project with [npm](https://nodered.org/docs/getting-started/local). Node.js 22 meets the [Node-RED 4 requirements](https://nodered.org/docs/faq/node-versions).

```cmd
npm.cmd install --prefix node_red\.runtime --no-audit --no-fund node-red@4.1.20
```

Start the flow in its own terminal.

```cmd
node_red\start.cmd
```

Open [the local editor](http://127.0.0.1:1880) and select **Debug** in the right sidebar. The launcher loads `flows.json` automatically and binds the editor to this computer. Importing a second copy would duplicate alerts. Stop with **Ctrl+C**.

Debug shows new messages. To see earlier alerts, open `node_red\alerts.log` or run the following in PowerShell after the first alert.

```powershell
Get-Content .\node_red\alerts.log -Tail 20 -Wait
```

The log uses UTC. It is local and ignored by Git. The flow remembers conditions in memory. A restart can announce an existing problem again.

## How it works

```mermaid
flowchart LR
    A[Every 5 seconds] --> B[GET /api/overview]
    B --> C[API status]
    E[Request errors] --> C
    C -->|Valid response| D[Device status]
    D --> R[Risk changes]
    C -->|API alert| T[UTC timestamp]
    D -->|Device alert| T
    R -->|Risk alert| T
    T --> G[Debug]
    T --> F[alerts.log]
```

- **API** — A connection error, four-second timeout, HTTP error or invalid overview raises one API alert. Device and risk state stay unchanged. The next valid overview confirms API recovery even if telemetry is still missing.
- **Devices** — The flow checks the central availability flags, each latest reading and offline messages. A reading must be at most 30 seconds old, using the same UTC time limit as the backend. A newer reading can supersede an older offline message. A stopped optional camera has its own warning. An API outage alone cannot mark devices offline.
- **Risk** — HIGH and CRITICAL each trigger once on entry. MODERATE, UNKNOWN and missing data never clear an incident. A recovery requires LOW and fresh road telemetry. If the camera contributed to the incident, it must also be available. A road-only recovery is labelled explicitly.
- **Limits** — The backend saves risk events only when conditions change. The flow checks telemetry timestamps instead of the age of the last risk event. A condition that starts and ends between polls can be missed.

## Verify the flow

```cmd
node node_red\alerts.test.js
node node_red\alerts.test.js --replay
```

The first command runs the exported functions in Node.js. The second also reads road and risk history from FastAPI. It replays December 5, 2026 from 18:04:10 to 18:06:00 UTC using a test clock. The API has no device-status history, so the replay uses recorded availability flags and timestamps. It skips if the original records are outside the latest 1,000 entries. Neither command starts Node-RED or writes to the backend.

### Checks on December 24, 2026

The local runtime used Node-RED 4.1.20 and Node.js 22.17.0. All test copies used their own log files.

| Check | Observed result |
|---|---|
| Exported Function nodes | Seven focused tests passed. |
| Stored Wokwi readings and central results | Replay passed. Three consecutive CRITICAL polls gave one alert. LOW produced one road-only recovery. |
| Loss and return of telemetry in the replay | One ROAD-01 warning, one UNKNOWN notification and one device recovery across 23 polls. |
| Live FastAPI connection | At startup, the editor showed API online. Both devices were offline. The log recorded one warning per device and one UNKNOWN, with no repeat over six minutes. |
| Isolated connection test | The test relay was offline for 16 seconds. Node-RED sent one API failure and one API recovery. FastAPI kept running. |
| Existing system | All five Streamlit pages rendered in AppTest. The Python suite passed 16 tests and skipped 13 opt-in MQTT tests. |

**Historical replay.** The function test used a test clock. A second run used a local Node-RED test copy and a temporary HTTP endpoint. That endpoint served the same stored readings and central assessments, adjusting each road timestamp to preserve its original age. The Debug panel and log show the time of the replay on December 24. The obstacle and telemetry gap came from December 5. The live Wokwi run is recorded separately below.

[Replay screenshot](../docs/evidence/06_Node_RED/History_Replay.png) · [Replay log](../docs/evidence/06_Node_RED/History_Replay.txt) · [Isolated API test log](../docs/evidence/06_Node_RED/API_Outage_Test.txt)

### Live Wokwi results — December 24, 2026

The camera was off. The test started with a LOW reading near 151 cm. The distance then settled at 10.07 cm. Nine critical readings triggered one CRITICAL alert. Three telemetry gaps occurred between startup and the final recovery. Each produced a stale warning and UNKNOWN. Once, data returned while the obstacle was still present. Only the device recovered at that point. Fresh readings near 150 cm then confirmed LOW and closed the incident once.

[Live timeline](../docs/evidence/06_Node_RED/Live_Wokwi.csv) · [Alert log extract](../docs/evidence/06_Node_RED/Live_Alerts.txt) · [Debug screenshot](../docs/evidence/06_Node_RED/Live_Recovery.png)

### Live demonstration

1. Open Debug and Streamlit. Run the private Wokwi simulation under normal light, rain and visibility conditions. Confirm fresh ROAD-01 data and a central LOW. Leave each state in place for at least three polls.
2. Move the obstacle to about 10 cm. Confirm CRITICAL in the central result and one matching alert. Keep it there for 15 seconds and check for duplicates.
3. Move the obstacle away. Confirm one risk recovery after the central result returns to LOW.
4. Stop Wokwi for at least 40 seconds. Check for one ROAD-01 warning and no false recovery. With both devices unavailable, expect UNKNOWN.
5. Restart Wokwi and check for one telemetry recovery. Compare Debug with the local log.
6. To check API errors without stopping SmartRoad, use a separate test copy of the flow with its HTTP URL set to an unused loopback port. Restore the real URL using **Deploy → Modified Nodes** so the API status node keeps its memory. Check for one API failure and one recovery.
