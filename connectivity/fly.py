"""
Basic Flight Test (Custom Network IP)
Connects to the Tello using its IP on our network (found via
find_drone.py, after switching to station mode with connect_hotspot.py),
rather than the default AP-mode IP. Confirms the drone is reachable on
the shared network and can still take basic flight commands.
"""

from djitellopy import Tello
import time

DRONE_IP = "10.65.164.155"  # update to match your drone's current IP (see find_drone.py)

drone = Tello(DRONE_IP)
drone.connect()
print(f"Battery: {drone.get_battery()}%")

drone.takeoff()
time.sleep(2)
drone.land()

drone.end()