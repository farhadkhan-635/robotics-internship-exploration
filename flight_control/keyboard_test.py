"""
Basic test of the 'keyboard' library — checking key press detection works.
"""

import keyboard
import time

while True:
    if keyboard.is_pressed('w'):
        print("W pressed")
    time.sleep(0.1)