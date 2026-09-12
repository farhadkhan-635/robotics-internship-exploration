"""
Drone takes off and rotates (yaw) to keep a detected face centered in
frame, using proportional control — the further the face is from
center, the faster the drone turns to correct it.

Detection runs every 2nd frame instead of every frame to reduce lag,
using the last known face position in between. Frame size is reduced
(480x360) for the same reason.

The yaw speed calculation (error * 0.25, capped at +/-55) was tuned
through testing to balance responsiveness against overshooting. Only
corrects if the face is more than 50px from center, to avoid constant
small adjustments from minor detection jitter.
"""

from djitellopy import Tello
import cv2
import time

drone = Tello()
drone.connect()
drone.streamon()

print(f"Battery: {drone.get_battery()}%")
time.sleep(2)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

FRAME_W = 480
FRAME_H = 360
center_x = FRAME_W // 2

drone.takeoff()
time.sleep(2)

frame_count = 0
faces = []

while True:
    raw_frame = drone.get_frame_read().frame
    frame = cv2.resize(raw_frame, (FRAME_W, FRAME_H))
    frame_count += 1

    if frame_count % 2 == 0:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(40, 40))

    yaw_speed = 0

    if len(faces) > 0:
        (x, y, w, h) = faces[0]   # only track the first detected face
        face_center_x = x + w // 2

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(frame, (face_center_x, y + h // 2), 5, (0, 0, 255), -1)

        error = face_center_x - center_x

        if abs(error) > 50:   # deadzone — ignore small offsets to avoid constant jitter
            calculated_speed = int(error * 0.25)
            yaw_speed = max(min(calculated_speed, 55), -55)   # cap speed to +/-55
        else:
            yaw_speed = 0

    drone.send_rc_control(0, 0, 0, yaw_speed)

    cv2.imshow("Face Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

drone.send_rc_control(0, 0, 0, 0)   # stop rotation before landing
drone.land()
drone.streamoff()
cv2.destroyAllWindows()
drone.end()