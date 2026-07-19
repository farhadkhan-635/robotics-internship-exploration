"""
Set Tello's Own WiFi Name/Password

This changes the name and password of the Tello's OWN hotspot — it does
NOT connect the drone to an external network. The drone still creates
its own separate WiFi network, just with a custom name/password instead
of the default one.

Useful if multiple Tellos are around and you want to tell them apart by
network name, or just want a password on the drone's hotspot. For
joining an external network instead (needed for multi-drone or
multi-device setups), use connect_hotspot.py instead.
"""

from djitellopy import Tello

drone = Tello()
drone.connect()

drone.send_control_command("command")

# renames the drone's own hotspot — doesn't join an external network
drone.set_wifi_credentials("YOUR_DRONE_WIFI_NAME", "YOUR_DRONE_WIFI_PASSWORD")
print("Drone's own WiFi name/password updated.")

drone.end()