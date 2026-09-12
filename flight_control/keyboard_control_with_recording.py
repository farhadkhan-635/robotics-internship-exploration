"""
Manual keyboard control combined with live video recording.

Same keyboard control setup as keyboard_control.py (send_rc_control
based on held keys), running alongside the frame-rate-limited recording
approach from video_recorder.py (MJPG + .avi, frame_interval timing to
avoid duplicate frames). Both run in the same loop so the drone can be
flown and recorded at the same time from one script.

While recording, a red "REC" label is drawn on the frame before saving
it, so it's visible in the saved video when recording was active.

Controls: T=takeoff L=land W/S=forward/back A/D=rotate left/right
Arrow keys=up/down/strafe R=start/stop recording Q=land and quit
"""

from djitellopy import Tello
import cv2
import keyboard
import time

drone = Tello()
drone.connect()
drone.streamon()
time.sleep(3)
print(f"Battery: {drone.get_battery()}%")

for _ in range(10):
    _ = drone.get_frame_read().frame
    time.sleep(0.1)

test_frame = drone.get_frame_read().frame
height, width, _ = test_frame.shape
print(f"Battery: {drone.get_battery()}%")

TARGET_FPS = 20
frame_interval = 1.0 / TARGET_FPS

fourcc = cv2.VideoWriter_fourcc(*'MJPG')
out = cv2.VideoWriter('drone_video.avi', fourcc, TARGET_FPS, (width, height))

recording = False
last_frame_time = time.time()
speed = 50

while True:
    current_time = time.time()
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

    if current_time - last_frame_time >= frame_interval:
        frame = drone.get_frame_read().frame
        last_frame_time = current_time

        if recording:
            cv2.putText(frame, "REC", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            out.write(frame)

        cv2.imshow("Drone Camera", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('r'):
        recording = not recording
        print("Recording ON" if recording else "Recording OFF")

    if key == ord('q'):
        drone.land()
        break

    time.sleep(0.01)

out.release()
drone.streamoff()
cv2.destroyAllWindows()