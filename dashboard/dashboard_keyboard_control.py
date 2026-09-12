"""
Dashboard-based keyboard control with a Tkinter GUI.

Same keyboard-driven flight control as keyboard_control.py, but the
drone control loop runs in its own background thread instead of the
main loop, so it doesn't block the GUI from updating. The GUI shows
which movement keys are currently held, and has buttons for takeoff,
land, and flip maneuvers (triggered by number keys 1-4).

A separate thread is used for flips specifically (is_flipping flag)
so a flip command doesn't block the main flight control loop while
it's executing.
"""

import tkinter as tk
import threading
import time
from djitellopy import Tello

drone = Tello()
drone.connect()

current_keys = {
    "w": False, "s": False, "a": False, "d": False,
    "up": False, "down": False, "left": False, "right": False
}

SPEED = 65
is_flipping = False   # prevents sending movement commands while a flip is in progress

def drone_network_loop():
    """Runs continuously in a background thread, sending movement
    commands based on which keys are currently held."""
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

flight_thread = threading.Thread(target=drone_network_loop, daemon=True)
flight_thread.start()

def execute_flip(direction_code):
    """Runs a flip in its own temporary thread, so the GUI and main
    flight loop don't freeze while the flip is happening."""
    global is_flipping
    is_flipping = True
    status_label.config(text=f"FLIP: {direction_code.upper()}", fg="#7b1fa2")

    try:
        drone.flip(direction_code)   # Tello SDK expects 'f', 'b', 'l', or 'r'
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
    status_label.config(text="STATUS: GROUNDED", fg="#6c757d")

def update_ui_indicators():
    """Highlights each direction label green/blue while its key is held."""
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
root.title("Drone Keyboard Control Dashboard")
root.geometry("550x600")

status_frame = tk.LabelFrame(root, text="Status", padx=10, pady=10)
status_frame.pack(fill=tk.X, padx=20, pady=10)
tk.Label(status_frame, text=f"Battery: {drone.get_battery()}%", fg="#28a745").pack(side=tk.LEFT)
status_label = tk.Label(status_frame, text="STATUS: READY", fg="#1a73e8")
status_label.pack(side=tk.RIGHT)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Takeoff", command=press_takeoff, width=20, height=2).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Land", command=press_land, width=20, height=2).grid(row=0, column=1, padx=10)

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
flip_panel.pack(fill=tk.X, padx=20, pady=10)
tk.Label(flip_panel, text="1 = Forward   2 = Backward   3 = Left   4 = Right").pack(anchor="center")

root.bind("<KeyPress>", on_keypress)
root.bind("<KeyRelease>", on_keyrelease)

root.mainloop()