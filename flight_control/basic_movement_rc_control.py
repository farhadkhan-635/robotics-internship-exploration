"""
Same movements as basic_movement_blocking.py, but using send_rc_control
instead. The problem with move_forward/move_back etc. is that each one
is blocking — the drone finishes the whole command before it can take
the next one, so there's a delay between every action and no way to
control it smoothly or in real time.

send_rc_control instead takes speed values directly (left-right,
forward-back, up-down, yaw) and keeps moving at that speed until you
tell it something different. So instead of "move forward 50cm, wait,
then move back," I set a forward speed, let it run for a bit, then set
it back to 0 or reverse — much closer to actual real-time control
"""

from djitellopy import Tello
import time

drone = Tello()
drone.connect()
print(f"Battery: {drone.get_battery()}%")

speed = 50

drone.takeoff()
time.sleep(2)

# forward
drone.send_rc_control(0, speed, 0, 0)
time.sleep(2)

# backward
drone.send_rc_control(0, -speed, 0, 0)
time.sleep(2)

# rotate clockwise
drone.send_rc_control(0, 0, 0, speed)
time.sleep(2)

# rotate counter-clockwise
drone.send_rc_control(0, 0, 0, -speed)
time.sleep(2)

# up
drone.send_rc_control(0, 0, speed, 0)
time.sleep(2)

# down
drone.send_rc_control(0, 0, -speed, 0)
time.sleep(2)

# stop before landing
drone.send_rc_control(0, 0, 0, 0)
drone.land()
drone.end()