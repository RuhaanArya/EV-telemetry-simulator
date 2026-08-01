import asyncio
import json
import sqlite3
import can
import cantools
import websockets

# initialize ev data recording database
db_conn = sqlite3.connect('data_recorder.db', check_same_thread=False)
cursor = db_conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS telemetry_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        message_type TEXT,
        data_payload TEXT
    )
''')
db_conn.commit()
print("Data recorder initialized")

# load database
db = cantools.database.load_file('ev_telemetry.dbc')
CLIENTS = set()

async def handle_client(websocket):
    """Register client and handle incoming query requests from the dashboard."""
    CLIENTS.add(websocket)
    try:
        async for message in websocket:
            request = json.loads(message)
            
            # when dashboard requests logs, query SQLite and return them
            if request.get("action") == "get_logs":
                cursor.execute(
                    "SELECT timestamp, message_type, data_payload FROM telemetry_log ORDER BY id DESC LIMIT 50"
                )
                rows = cursor.fetchall()
                logs = [
                    {"timestamp": r[0], "type": r[1], "payload": json.loads(r[2])}
                    for r in rows
                ]
                await websocket.send(json.dumps({"type": "HISTORICAL_LOGS", "logs": logs}))

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        CLIENTS.remove(websocket)

async def can_bus_reader():
    bus = can.interface.Bus(channel='224.1.1.1', interface='udp_multicast')
    loop = asyncio.get_running_loop()
    print("Telemetry Transfer Running. Listening on CAN bus...")

    while True:
        msg = await loop.run_in_executor(None, bus.recv)
        if msg:
            try:
                decoded = db.decode_message(msg.arbitration_id, msg.data)
                msg_name = db.get_message_by_frame_id(msg.arbitration_id).name

                # log data to the database
                cursor.execute(
                    "INSERT INTO telemetry_log (message_type, data_payload) VALUES (?, ?)",
                    (msg_name, json.dumps(decoded))
                )
                db_conn.commit()

                # predictive maintenance check
                alert = None
                if msg_name == 'Thermal_Status' and decoded.get('Inverter_Temp', 0) > 60:
                    alert = "WARNING: Inverter Temperature High"
                elif msg_name == 'BMS_Status' and decoded.get('Battery_Voltage', 0) < 365:
                    alert = "WARNING: Voltage Sag Detected"

                payload = {
                    "type": msg_name,
                    "data": decoded,
                    "alert": alert
                }

                if CLIENTS:
                    message_str = json.dumps(payload)
                    await asyncio.gather(*[client.send(message_str) for client in CLIENTS], return_exceptions=True)

            except KeyError:
                pass 

async def main():
    server = await websockets.serve(handle_client, "localhost", 8765)
    print("WebSocket Server started on ws://localhost:8765")
    await asyncio.gather(server.wait_closed(), can_bus_reader())

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped. Saving database...")
        db_conn.close()