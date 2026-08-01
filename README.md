# EV-telemetry-simulator

This is a fun summer project I've worked on. Watching Formula 1 and Formula E functioned as my inspiration for this, as it got me thinking about how the race engineers in the pits process and decode countless real-time telemetry data points recorded by the hundreds of sensors inside the car. This led me to try and simulate this data transfer.

The project consists of a Software-in-the-Loop (SIL) telemetry test bench for electric vehicles. This platform simulates EV powertrain dynamics, encodes this telemetry data into raw CAN 2.0B frames using a custom `.dbc` database, and broadcasts data over a UDP Multicast virtual network. A distributed backend receives and decodes the incoming CAN traffic, logs time-series data to SQLite, evaluates predictive maintenance alerts, and streams updates via WebSockets to a live dashboard, as if it was being received in the pits.

-~-

## Tech Stack + Protocols

**Network Protocol:** CAN 2.0B, UDP Multicast, WebSockets
**Data Definition:** Vector `.dbc` (the database for CAN)
**Backend:** Python 3.12 (`python-can`, `cantools`, `asyncio`, `websockets`, `sqlite3`)
**Frontend:** HTML5, Tailwind CSS, JavaScript (ES6+), Chart.js

-~-

## Key Features

1. **Powertrain Physics Simulation:** Emulates motor RPM, torque curve, inverter thermals, and battery pack voltage under load.
2. **Strict Protocol Enforcement:** Encodes and decodes telemetry data using `ev_telemetry.dbc`, throwing runtime errors if signals breach defined physical limits.
3. **Data Recorder Database:** Logs all decoded telemetry data with fixed timestamps into a local SQLite database for "post-test analysis".
4. **Predictive Anomaly Detection:** Automated monitoring provides alers to voltage sags (<365V) or thermal runaway warnings (>60°C).
5. **Interactive Pit-Wall UI:** Real-time dashboard featuring live gauge cards, a dual-axis line chart (Voltage vs. RPM), and a database data logger.

-~-

## Quick Start
### 1. Clone the Repository
```bash
git clone [https://github.com/YOUR_GITHUB_USERNAME/EV-Telemetry-SIL-Simulator.git](https://github.com/YOUR_GITHUB_USERNAME/EV-Telemetry-SIL-Simulator.git)
cd EV-Telemetry-SIL-Simulator
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the platform
Open 3 terminal windows and run the following. 
#### Terminal 1:
```bash
python telemetry_server.py
```
#### Terminal 2:
```bash
python simulator.py
```
#### Terminal 3:
```bash
open dashboard.html
```

## Usage
Once all three components are running, you can interact with the system:
**Live Telemetry Tab:** Watch the dashboard gauges update in real-time as the vehicle simulator generates dynamic data. The dual-axis chart will map Battery Voltage against Motor RPM.
**Predictive Alerts:** If the simulator generates an anomaly (e.g. Inverter Temperature > 60°C), a red warning banner will automatically pulse on the dashboard.
**Data Recorder Tab:** Click the "Data Recorder DB" tab and hit "Refresh Logs" to query the SQLite database. This will display the 50 most recent decoded CAN messages, which allows for a "post-race review"

Thank you for checking out my project!
