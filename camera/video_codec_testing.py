"""
Tests which video codecs OpenCV can use for saving video on this
machine. Note: isOpened() returning True doesn't necessarily mean the
requested codec actually works — OpenCV silently falls back to a
different codec (usually mp4v) if the one requested fails to load,
so this test alone can't be fully trusted. Running this showed avc1,
H264, and X264 all failing to load the openh264 library underneath,
despite isOpened() reporting True — this is what was actually causing
the codec issues in video_recorder.py, and part of why MJPG + .avi
ended up being the reliable choice instead.
"""

import cv2

codecs_to_test = ['mp4v', 'avc1', 'H264', 'X264', 'MJPG', 'XVID']

for codec in codecs_to_test:
    fourcc = cv2.VideoWriter_fourcc(*codec)
    test_writer = cv2.VideoWriter(f'test_{codec}.mp4', fourcc, 20.0, (640, 480))

    if test_writer.isOpened():
        print(f"{codec}: works (isOpened True — check console output above for hidden fallback errors)")
    else:
        print(f"{codec}: failed")

    test_writer.release()