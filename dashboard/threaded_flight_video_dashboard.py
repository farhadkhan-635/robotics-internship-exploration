"""
Dashboard keyboard control with live video display and recording,
running on separate threads.

This extends dashboard_keyboard_control.py by adding a second
background thread dedicated to grabbing video frames, displaying them,
and recording when active. Flight control was originally combined with
video handling in one loop, which caused noticeable lag — splitting
video into its own thread fixed this, since the flight control loop no
longer waits on frame grabbing/processing to run each cycle.

Video recording uses the same frame-rate-limited approach as
video_recorder.py (MJPG + .avi, TARGET_FPS timing) to avoid duplicate
frames.
"""

import tkinter as tk
import threading
import time
import cv2
from djitellopy import Tello

drone = Tello()
drone.connect()

drone.streamon()
time.sleep(2.5)   # give the video stream time to actually start sending frames

current_keys = {
    "w": False, "s": False, "a": False, "d": False,
    "up": False, "down": False, "left": False, "right": False
}

SPEED = 65
is_flipping = False
recording = False

def drone_network_loop():
    """Background thread: sends movement commands based on held keys."""
    global is_flipping
    while True:
        if not is_flipping:
            roll, pitch, throttle, yaw = 0, 0, 0, 0

            if current_keys["w"]: pitch = SPEED
            elif current_keys["s"]: pitch = -SPEED

            if current_keys["a"]: roll = -SPEED
            elif current_keys["d"]: roll = SPEED

            if current_keys["up"]: throttle = SPEED
            elif current_keys["down"]: throttle = -SPEED

            if current_keys["left"]: yaw = -SPEED
            elif current_keys["right"]: yaw = SPEED

            drone.send_rc_control(roll, pitch, throttle, yaw)
        time.sleep(0.05)

def opencv_video_loop():
    """Background thread: grabs frames, displays them, and records
    when active — runs independently of the flight control thread so
    video processing doesn't slow down movement responsiveness."""
    global recording

    # discard the first few frames while the stream stabilizes
    for _ in range(10):
        _ = drone.get_frame_read().frame
        time.sleep(0.05)

    test_frame = drone.get_frame_read().frame
    height, width, _ = test_frame.shape
    print(f"Stream verified: {width}x{height}")

    TARGET_FPS = 20
    frame_interval = 1.0 / TARGET_FPS
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter('drone_video.avi', fourcc, TARGET_FPS, (width, height))

    last_frame_time = time.time()

    try:
        while True:
            current_time = time.time()

            if current_time - last_frame_time >= frame_interval:
                raw_frame = drone.get_frame_read().frame
                last_frame_time = current_time

                # Tello sends frames in RGB, OpenCV expects BGR — without
                # this conversion, colors display/save incorrectly
                frame = cv2.cvtColor(raw_frame, cv2.COLOR_RGB2BGR)

                if frame.shape[1] == width and frame.shape[0] == height:
                    cv2.imshow("Live Feed", frame)

                    if recording:
                        out.write(frame)

            cv2.waitKey(1)

    except Exception as e:
        print(f"Video error: {e}")
    finally:
        out.release()
        cv2.destroyAllWindows()
        print("Video saved and closed.")

flight_thread = threading.Thread(target=drone_network_loop, daemon=True)
video_thread = threading.Thread(target=opencv_video_loop, daemon=True)
flight_thread.start()
video_thread.start()

def execute_flip(direction_code):
    global is_flipping
    is_flipping = True
    status_label.config(text=f"FLIP: {direction_code.upper()}", fg="#7b1fa2")
    try:
        drone.flip(direction_code)
    except Exception as e:
        print(f"Flip failed: {e}")
    is_flipping = False
    status_label.config(text="STATUS: ACTIVE", fg="#28a745")

def on_keypress(event):
    key = event.keysym.lower()

    if not is_flipping:
        if key == "1":
            threading.Thread(target=execute_flip, args=("f",), daemon=True).start()
        elif key == "2":
            threading.Thread(target=execute_flip, args=("b",), daemon=True).start()
        elif key == "3":
            threading.Thread(target=execute_flip, args=("l",), daemon=True).start()
        elif key == "4":
            threading.Thread(target=execute_flip, args=("r",), daemon=True).start()

    if key in current_keys:
        current_keys[key] = True
    update_ui_indicators()

def on_keyrelease(event):
    key = event.keysym.lower()
    if key in current_keys:
        current_keys[key] = False
    update_ui_indicators()

def toggle_recording_state():
    global recording
    recording = not recording
    if recording:
        rec_button.config(text="Stop Recording", bg="#dc3545", fg="white")
        status_label.config(text="STATUS: RECORDING", fg="#dc3545")
    else:
        rec_button.config(text="Start Recording", bg="#ffc107", fg="black")
        status_label.config(text="STATUS: ACTIVE", fg="#28a745")
    root.focus_set()

def press_takeoff():
    status_label.config(text="STATUS: TAKING OFF", fg="#1a73e8")
    root.update()
    drone.takeoff()
    status_label.config(text="STATUS: ACTIVE", fg="#28a745")
    root.focus_set()

def press_land():
    status_label.config(text="STATUS: LANDING", fg="#dc3545")
    root.update()
    for k in current_keys:
        current_keys[k] = False
    drone.send_rc_control(0, 0, 0, 0)
    drone.land()
    drone.streamoff()
    status_label.config(text="STATUS: GROUNDED", fg="#6c757d")

def update_ui_indicators():
    lbl_w.config(bg="#28a745" if current_keys["w"] else "#e0e0e0")
    lbl_s.config(bg="#28a745" if current_keys["s"] else "#e0e0e0")
    lbl_a.config(bg="#28a745" if current_keys["a"] else "#e0e0e0")
    lbl_d.config(bg="#28a745" if current_keys["d"] else "#e0e0e0")
    lbl_up.config(bg="#007bff" if current_keys["up"] else "#e0e0e0")
    lbl_down.config(bg="#007bff" if current_keys["down"] else "#e0e0e0")
    lbl_left.config(bg="#007bff" if current_keys["left"] else "#e0e0e0")
    lbl_right.config(bg="#007bff" if current_keys["right"] else "#e0e0e0")

# --- UI layout ---
root = tk.Tk()
root.title("Drone Control Dashboard — Live Video")
root.geometry("560x720")

status_frame = tk.LabelFrame(root, text="Status", padx=10, pady=10)
status_frame.pack(fill=tk.X, padx=20, pady=5)
tk.Label(status_frame, text=f"Battery: {drone.get_battery()}%", fg="#28a745").pack(side=tk.LEFT)
status_label = tk.Label(status_frame, text="STATUS: READY", fg="#1a73e8")
status_label.pack(side=tk.RIGHT)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Takeoff", command=press_takeoff, width=22, height=2).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Land", command=press_land, width=22, height=2).grid(row=0, column=1, padx=10)

media_frame = tk.Frame(root)
media_frame.pack(pady=5)
rec_button = tk.Button(media_frame, text="Start Recording", bg="#ffc107", command=toggle_recording_state, width=46, height=2)
rec_button.pack()

matrix_container = tk.Frame(root)
matrix_container.pack(pady=10)

wasd_panel = tk.LabelFrame(matrix_container, text="Movement (WASD)", padx=10, pady=10)
wasd_panel.grid(row=0, column=0, padx=10)
lbl_w = tk.Label(wasd_panel, text="W\nForward", width=8, height=2, bg="#e0e0e0")
lbl_w.grid(row=0, column=1, pady=4, padx=4)
lbl_a = tk.Label(wasd_panel, text="A\nLeft", width=8, height=2, bg="#e0e0e0")
lbl_a.grid(row=1, column=0, pady=4, padx=4)
lbl_s = tk.Label(wasd_panel, text="S\nBack", width=8, height=2, bg="#e0e0e0")
lbl_s.grid(row=1, column=1, pady=4, padx=4)
lbl_d = tk.Label(wasd_panel, text="D\nRight", width=8, height=2, bg="#e0e0e0")
lbl_d.grid(row=1, column=2, pady=4, padx=4)

arrows_panel = tk.LabelFrame(matrix_container, text="Rotation/Altitude (Arrows)", padx=10, pady=10)
arrows_panel.grid(row=0, column=1, padx=10)
lbl_up = tk.Label(arrows_panel, text="Up", width=8, height=2, bg="#e0e0e0")
lbl_up.grid(row=0, column=1, pady=4, padx=4)
lbl_left = tk.Label(arrows_panel, text="Yaw L", width=8, height=2, bg="#e0e0e0")
lbl_left.grid(row=1, column=0, pady=4, padx=4)
lbl_down = tk.Label(arrows_panel, text="Down", width=8, height=2, bg="#e0e0e0")
lbl_down.grid(row=1, column=1, pady=4, padx=4)
lbl_right = tk.Label(arrows_panel, text="Yaw R", width=8, height=2, bg="#e0e0e0")
lbl_right.grid(row=1, column=2, pady=4, padx=4)

flip_panel = tk.LabelFrame(root, text="Flips (Number Keys)", padx=15, pady=10)
flip_panel.pack(fill=tk.X, padx=20, pady=5)
tk.Label(flip_panel, text="1 = Forward   2 = Backward   3 = Left   4 = Right").pack(anchor="center")

root.bind("<KeyPress>", on_keypress)
root.bind("<KeyRelease>", on_keyrelease)

root.mainloop()