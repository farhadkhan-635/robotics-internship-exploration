"""
Raw UDP Command Test
Bypasses djitellopy entirely and talks to the Tello directly over raw
UDP sockets, sending SDK text commands manually. Used to understand how
Tello's command protocol actually works underneath the library, before
relying on djitellopy for everything.
"""

import socket
import time

drone_ip = "10.65.164.155"  # update to match your drone's current IP (see find_drone.py)
port = 8889

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send_command(cmd, wait=1):
    print(f"Sending: {cmd}")
    sock.sendto(cmd.encode('utf-8'), (drone_ip, port))
    time.sleep(wait)

# Enter SDK mode
send_command("command", 1)

# Take off
send_command("takeoff", 3)  # extra wait for stabilization

# Move forward
send_command("forward 30", 2)

# Land
send_command("land", 2)

sock.close()
print("Mission complete.")