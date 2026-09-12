"""
Records video from the drone's live camera feed and saves it as a file.

Uses MJPG codec + .avi container — tried mp4 with several codecs
(mp4v, avc1, H264, X264) first, but they failed to open properly on
Windows (missing codec support), MJPG/.avi worked reliably.

Frame rate is limited to a target FPS (20) using frame_interval timing,
instead of grabbing every frame as fast as possible — without this,
get_frame_read().frame was pulling frames faster than the drone was
actually sending new ones, causing duplicate frames and the saved
video looking like it was in slow motion.

A short warm-up period (grabbing and discarding a few frames after
streamon()) is included since the first frames after starting the
stream were sometimes inconsistent in size/quality.

Press R to start/stop recording, Q to quit.
"""

from djitellopy import Tello
import cv2
import time

drone = Tello()
drone.connect()
drone.streamon()
time.sleep(3)

# discard the first few frames while the stream stabilizes
for _ in range(10):
    _ = drone.get_frame_read().frame
    time.sleep(0.1)

test_frame = drone.get_frame_read().frame
height, width, _ = test_frame.shape
print(f"Frame size: {width}x{height}")

TARGET_FPS = 20
frame_interval = 1.0 / TARGET_FPS

fourcc = cv2.VideoWriter_fourcc(*'MJPG')
out = cv2.VideoWriter('drone_video.avi', fourcc, TARGET_FPS, (width, height))

if not out.isOpened():
    print("ERROR: VideoWriter failed to open!")

recording = False
last_frame_time = time.time()

print("Press R to start/stop recording, Q to quit")

while True:
    current_time = time.time()

    if current_time - last_frame_time >= frame_interval:
        frame = drone.get_frame_read().frame
        last_frame_time = current_time

        if frame.shape[1] != width or frame.shape[0] != height:
            print(f"Size mismatch: expected {width}x{height}, got {frame.shape[1]}x{frame.shape[0]}")
        else:
            cv2.imshow("Drone Camera", frame)
            if recording:
                out.write(frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('r'):
        recording = not recording
        print("Recording ON" if recording else "Recording OFF")

    if key == ord('q'):
        break

out.release()
drone.streamoff()
cv2.destroyAllWindows()
print("Saved as drone_video.avi")