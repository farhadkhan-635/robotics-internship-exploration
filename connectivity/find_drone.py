"""
Find Tello IP on Network
After switching Tello to station mode (see connect_hotspot.py), its IP
address is assigned dynamically by the network/hotspot and isn't known
in advance. This scans the local subnet, sending a basic SDK command to
each address and listening for the drone's "ok" response to identify
which IP it landed on.
"""

import socket

def find_tello():
    base_ip = "10.211.94."  # update this prefix to match your current network's subnet
    print(f"Scanning {base_ip}1-255 for Tello drone...")

    for i in range(1, 255):
        ip = f"{base_ip}{i}"
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(0.3)
            sock.sendto(b"command", (ip, 8889))
            data, addr = sock.recvfrom(1024)
            if data == b"ok":
                print(f"Drone found at: {ip}")
                return ip
        except:
            pass
        if i % 20 == 0:
            print(f"   Scanned {i} IPs...")

    print("Drone not found.")
    return None

drone_ip = find_tello()
if drone_ip:
    print(f"\nUse this IP in your code: {drone_ip}")