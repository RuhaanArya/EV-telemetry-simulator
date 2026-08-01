import time
import math
import can
import cantools

# load dbc file (rules governing web socket upload)
db = cantools.database.load_file('ev_telemetry.dbc')

# setting up CAN bus on channel
bus = can.interface.Bus(channel='224.1.1.1', interface='udp_multicast')

print("Starting EV Simulation. Broadcasting on UDP Multicast...")

t = 0
try:
    while True:
        # simulating vehicle physics and data
        rpm = int(5000 + 4000 * math.sin(t / 2.0))
        voltage = 380.0 - (rpm / 1000) 
        current = rpm / 20.0
        soc = max(0, 100 - (t / 10.0)) 
        inverter_temp = 45 + (rpm / 500) 

        # clamping torque so it never exceeds the 300 Nm limit set in DBC file
        raw_torque = current * 1.5
        torque = min(300, max(-100, raw_torque)) 

        # encoding motor data
        motor_msg = db.get_message_by_name('Motor_Status')
        motor_data = motor_msg.encode({'Motor_RPM': rpm, 'Motor_Torque': torque})
        bus.send(can.Message(arbitration_id=motor_msg.frame_id, data=motor_data, is_extended_id=False))

        # encoding battery data
        bms_msg = db.get_message_by_name('BMS_Status')
        bms_data = bms_msg.encode({'Battery_Voltage': voltage, 'Battery_Current': current, 'State_Of_Charge': soc})
        bus.send(can.Message(arbitration_id=bms_msg.frame_id, data=bms_data, is_extended_id=False))
        
        # encoding thermal data
        thermal_msg = db.get_message_by_name('Thermal_Status')
        thermal_data = thermal_msg.encode({'Inverter_Temp': inverter_temp, 'Cell_Max_Temp': 35})
        bus.send(can.Message(arbitration_id=thermal_msg.frame_id, data=thermal_data, is_extended_id=False))

        t += 0.1
        time.sleep(0.1) 
# shut down bus
except KeyboardInterrupt:
    print("Simulation stopped.")
finally:
    bus.shutdown()