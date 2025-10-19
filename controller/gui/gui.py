from flask import Flask, render_template, send_file
from flask_socketio import SocketIO
from flask_cors import CORS  # Import CORS
import time
import threading
import serial
import json

serial_port = "/dev/tty.usbmodem11401"
baud_rate = 512000

ser = serial.Serial(
    serial_port,
    baud_rate,
    timeout=0.4,
)


app = Flask(
    __name__,
)  # static_folder="/static", static_url_path="/static")
socketio = SocketIO(app)


CORS(app, resources={r"/socket.io/*": {"origins": "*"}})


@app.route("/")
def index():
    return send_file("index.html")


def background_task():
    while True:
        raw_pkt = ser.read_all()
        try:
            data = json.loads(raw_pkt.decode("utf-8"))
        except:
            time.sleep(0.05)
            continue
        print(data)
        socketio.emit("update_flight_data", data)
        time.sleep(0.2)


# Start the background task when the server is started
background_thread = threading.Thread(target=background_task)
background_thread.daemon = (
    True  # Set the thread as a daemon so it stops when the main thread exits
)
background_thread.start()


if __name__ == "__main__":
    socketio.run(app, debug=True, port=3030, host="192.168.1.249")
