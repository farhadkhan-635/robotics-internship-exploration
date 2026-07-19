"""
Tello Connection Test
Basic sanity check: connect to Tello (AP mode, default IP 192.168.10.1),
confirm SDK mode is active, check battery, and run a minimal takeoff/land
to verify the drone responds correctly.
"""

from djitellopy import Tello
import time

drone = Tello()  # Uses default AP-mode IP: 192.168.10.1
drone.connect()
print("Connected")

# Confirm SDK command mode is active — should return "ok"
response = drone.send_command_with_return("command")
print(f"SDK mode: {response}")

print(f"Battery: {drone.get_battery()}%")

# Minimal flight test
drone.takeoff()
time.sleep(2)
drone.land()

drone.end()