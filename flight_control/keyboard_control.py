"""
Manual drone control using keyboard input.

Uses send_rc_control(left_right, forward_back, up_down, yaw) to send
continuous speed values to the drone based on which keys are held down,
so movement responds in real time instead of one command at a time.

Controls:
  T = takeoff
  L = land
  W / S = move forward / backward
  A / D = rotate left / right (yaw)
  Up / Down arrows = move up / down
  Left / Right arrows = strafe left / right
  Q = land and quit

speed = 50 sets how fast the drone moves/rotates when a key is held.
The main loop checks all keys every cycle, builds up the four control
values (lr, fb, ud, yaw), and sends them together each time — small
delay (0.05s) between loops so commands aren't sent too fast.
"""

from djitellopy import Tello
import keyboard
import time

drone = Tello()
drone.connect()
print(f"Battery: {drone.get_battery()}%")

speed = 50

while True:
    lr, fb, ud, yaw = 0, 0, 0, 0

    if keyboard.is_pressed('t'):
        drone.takeoff()
        time.sleep(1)
    if keyboard.is_pressed('l'):
        drone.land()
        time.sleep(1)
    if keyboard.is_pressed('w'):
        fb = speed
    if keyboard.is_pressed('s'):
        fb = -speed
    if keyboard.is_pressed('a'):
        yaw = -speed
    if keyboard.is_pressed('d'):
        yaw = speed
    if keyboard.is_pressed('up'):
        ud = speed
    if keyboard.is_pressed('down'):
        ud = -speed
    if keyboard.is_pressed('left'):
        lr = -speed
    if keyboard.is_pressed('right'):
        lr = speed

    drone.send_rc_control(lr, fb, ud, yaw)

    if keyboard.is_pressed('q'):
        drone.land()
        break

    time.sleep(0.05)

drone.end()