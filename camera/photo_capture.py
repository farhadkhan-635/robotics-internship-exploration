"""
Captures photos from the drone's live camera feed.

streamon() starts the video stream from the drone. get_frame_read().frame
grabs the current frame as an image (numpy array) that OpenCV can work
with — this needs to be called continuously in a loop since it's just
reading whatever the latest frame is, not waiting for a new one.

cv2.imshow() displays that frame in a window, updated every loop so it
looks like live video. cv2.waitKey(1) checks if a key was pressed during
that 1ms wait — pressing P saves the current frame as a .jpg file with
an increasing number, pressing Q exits the loop and closes everything
down properly (stopping the stream, closing the window).
"""

from djitellopy import Tello
import cv2

drone = Tello()
drone.connect()
drone.streamon()

photo_count = 0

while True:
    frame = drone.get_frame_read().frame
    cv2.imshow("Drone Camera", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('p'):
        photo_count += 1
        filename = f"photo_{photo_count}.jpg"
        cv2.imwrite(filename, frame)
        print(f"Saved {filename}")

    if key == ord('q'):
        break

drone.streamoff()
cv2.destroyAllWindows()