"""
Connect Tello to Our Hotspot (Station Mode)

Why this is needed: my laptop can only be connected to ONE WiFi network
at a time. Tello's default mode makes IT the WiFi network (its own
hotspot) — so if I want to control two drones from one laptop, or get
the drone on the same network as other hardware (like JD), that doesn't
work, since my laptop can't join two Tello hotspots at once.

The fix: put the Tello into "station mode" instead — the Tello JOINS
our hotspot/network as a client, just like a phone or laptop would,
instead of being its own separate network. Now everything is on one
shared network and can talk to each other.

The command that actually does this is send_control_command('ap
NETWORK_NAME PASSWORD') — this is different from set_wifi_credentials(),
which only renames the Tello's own hotspot (see set_wifi_credentials.py).

After running this, the drone reboots and joins the network — it won't
be reachable at the default 192.168.10.1 anymore.
"""

from djitellopy import Tello

drone = Tello()
drone.connect()

# have to enter SDK command mode first before anything else works
drone.send_control_command("command")

# this is the command that joins an external network
drone.send_control_command("ap YOUR_NETWORK_NAME YOUR_NETWORK_PASSWORD")
print("Credentials sent. Drone will reboot and join the network.")

drone.end()