import logging
import socket
import threading

from flask import Flask, render_template
from flask_socketio import SocketIO

from config import PORT

app = Flask(__name__)
socketio = SocketIO(app, async_mode="threading")

# The latest buttons pressed on the phone. The game reads this every frame.
phone_controls = {"gas": False, "brake": False, "steer": 0, "start": False}


@app.route("/")
def index():
    return render_template("controller.html")


@socketio.on("controls")
def receive_controls(data):
    phone_controls.update(data)


@socketio.on("disconnect")
def phone_left(*args):
    phone_controls.update(gas=False, brake=False, steer=0, start=False)


def get_local_ip():
    # Finds this laptop's address on the Wi-Fi network
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def start_server():
    # A thread lets the web server run at the same time as the game loop
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    thread = threading.Thread(
        target=socketio.run,
        args=(app,),
        kwargs={"host": "0.0.0.0", "port": PORT, "allow_unsafe_werkzeug": True},
        daemon=True,
    )
    thread.start()
    return f"http://{get_local_ip()}:{PORT}"
