"""
Basic drone movement using blocking commands. Each command runs fully
before the next one starts — the drone can't do anything else until
it finishes the current move.
"""

from djitellopy import Tello
import time

drone = Tello()
drone.connect()
print(f"Battery: {drone.get_battery()}%")

drone.takeoff()
time.sleep(2)   # let it stabilize in the air before moving

drone.move_forward(50)   # moves 50cm forward, waits until done before returning
time.sleep(2)

drone.move_back(50)
time.sleep(2)

drone.rotate_clockwise(90)
time.sleep(2)

drone.rotate_counter_clockwise(90)
time.sleep(2)

drone.move_up(30)
time.sleep(2)

drone.move_down(30)
time.sleep(2)

drone.land()
drone.end()