"""
Detects a face and calculates how far it is from the horizontal center
of the frame. This offset (error_x) is the value needed to eventually
tell the drone which direction to turn to keep a face centered — this
file only calculates and prints it, no drone movement yet.
"""

from djitellopy import Tello
import cv2

drone = Tello()
drone.connect()
drone.streamon()

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

FRAME_WIDTH = 640
FRAME_HEIGHT = 480
SCREEN_CENTER_X = FRAME_WIDTH // 2

while True:
    frame = drone.get_frame_read().frame
    frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))   # fixed size so SCREEN_CENTER_X stays accurate

    # grayscale is used for detection since Haar Cascade doesn't need
    # color information and it's faster to process
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

    for (x, y, w, h) in faces:
        face_center_x = x + (w // 2)

        # negative = face is left of center, positive = face is right of center
        error_x = face_center_x - SCREEN_CENTER_X

        print(f"Face Box: x={x}, y={y} | Face Center X: {face_center_x} | Error from Screen Center: {error_x}")

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(frame, (face_center_x, y + (h // 2)), 5, (0, 0, 255), -1)

    cv2.imshow("Drone Camera - Data Testing", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

drone.streamoff()
cv2.destroyAllWindows()
drone.end()