"""
Detects faces in the drone's live camera feed using OpenCV's built-in
Haar Cascade classifier and draws a box around each one found.
"""

from djitellopy import Tello
import cv2

drone = Tello()
drone.connect()
drone.streamon()

# pre-trained face detection model that ships with OpenCV
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

while True:
    frame = drone.get_frame_read().frame

    # detectMultiScale scans the frame at different sizes to find faces
    # of different distances from the camera
    faces = face_cascade.detectMultiScale(frame, scaleFactor=1.1, minNeighbors=5)

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, "Face", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("Drone Camera - Face Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

drone.streamoff()
cv2.destroyAllWindows()