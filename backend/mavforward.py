from flask import Flask
from flask_cors import CORS
from flask_sock import Sock
import json
import time
import threading
import socket
from pymavlink import mavutil

# ---------------------------
# Flask App (WebSocket Server)
# ---------------------------
app = Flask(__name__)
CORS(app)
sock = Sock(app)

WS_CLIENTS = []

# UDP target for Node backend
UDP_IP = "127.0.0.1"
UDP_PORT = 14551
udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


@sock.route('/ws')
def ws_connect(ws):
    print("Client connected")
    WS_CLIENTS.append(ws)
    try:
        while True:
            ws.receive()
    except:
        WS_CLIENTS.remove(ws)
        print("Client disconnected")


# ---------------------------
# MAVLink Reader Thread
# ---------------------------
def start_mavlink_reader():
    print("Connecting to MAVLink...")

    m = mavutil.mavlink_connection("udp:127.0.0.1:14550")
    m.wait_heartbeat()
    print("Heartbeat received")

    while True:
        msg = m.recv_msg()
        if msg:
            d = msg.to_dict()

            # Convert to normalized JSON
            packet = {
                "name": d.get("mavpackettype"),
                "fields": d
            }

            json_data = json.dumps(packet)

            # ---- SEND TO NODE BACKEND (UDP) ----
            udp_socket.sendto(json_data.encode(), (UDP_IP, UDP_PORT))

            # ---- SEND TO WS CLIENTS ----
            dead = []
            for ws in WS_CLIENTS:
                try:
                    ws.send(json_data)
                except:
                    dead.append(ws)

            for ws in dead:
                WS_CLIENTS.remove(ws)

        time.sleep(0.01)


# ---------------------------
# Start background thread
# ---------------------------
t = threading.Thread(target=start_mavlink_reader)
t.daemon = True
t.start()


# ---------------------------
# Run Flask server
# ---------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
