# This code runs on your LAPTOP
import serial
import time
from math import floor
from adafruit_rplidar import RPLidar

# === CONFIG: EDIT THESE VALUES! ===
PORT_LIDAR = 'COM9'   # Find your lidar COM port in Device Manager
PORT_PICO  = 'COM7'   # Find your Pico's COM port in Device Manager
BAUDRATE   = 115200
DIST_THRESHOLD = 600  # Obstacle detection distance in millimeters

# === SETUP ===
lidar = RPLidar(None, PORT_LIDAR, timeout=3)
pico  = serial.Serial(PORT_PICO, BAUDRATE, timeout=1)
scan_data = [0]*360

def send_cmd(cmd):
    pico.write((cmd + "\n").encode())

def decide_and_act(data):
    # ... (decision logic from previous answer) ...
    front_view = data[350:] + data[:10]
    left_view  = data[270:330]
    right_view = data[30:90]
    valid_front = [d for d in front_view if d > 0]
    valid_left  = [d for d in left_view if d > 0]
    valid_right = [d for d in right_view if d > 0]
    front_min = min(valid_front or [9999])
    left_min  = min(valid_left or [9999])
    right_min = min(valid_right or [9999])
    print(f"Distances -> Front: {front_min:.0f} | Left: {left_min:.0f} | Right: {right_min:.0f}")
    if front_min > DIST_THRESHOLD:
        print("Decision: Forward")
        send_cmd("/forward")
    else:
        print("Decision: Obstacle ahead! Choosing a turn.")
        send_cmd("/stop")
        time.sleep(0.1)
        if left_min > right_min:
            print("Decision: Turning Left")
            send_cmd("/left")
        else:
            print("Decision: Turning Right")
            send_cmd("/right")

# === MAIN LOOP ===
try:
    print("Starting autonomous brain...")
    print("Waiting for LiDAR to stabilize...")
    scan_iterator = lidar.iter_scans()
    next(scan_iterator)
    next(scan_iterator)
    print("LiDAR is ready. Starting main loop.")
    for scan in scan_iterator:
        for (_, angle, distance) in scan:
            scan_data[min([359, floor(angle)])] = distance
        decide_and_act(scan_data)
        time.sleep(0.1)
except KeyboardInterrupt:
    print("Stopping.")
    send_cmd("/stop")
finally:
    lidar.stop()
    lidar.disconnect()
    pico.close()
    print("Clean exit.")