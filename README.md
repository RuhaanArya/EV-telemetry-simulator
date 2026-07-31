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
