import os
import threading

from flask import Flask, jsonify, render_template, send_file

from serial_reader import start_serial_reader
from sheet_generator import generate_musicxml


# Change this value if your Arduino uses COM4, COM5, etc.
# Keep the Arduino IDE Serial Monitor closed while this server is running.
SERIAL_PORT = "COM5"
BAUD_RATE = 9600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "generated_score.musicxml")

app = Flask(__name__)

# This project intentionally uses server memory only.
# If the server is closed, the recorded notes are cleared.
notes = []
recording = False
last_note = None

# Simple UI status values shown on the web page.
serial_status = "starting"
serial_message = "Arduino 연결 준비 중"

# The serial thread and Flask routes can touch state at the same time.
state_lock = threading.Lock()


def on_serial_status_changed(status, message):
    """Receive connection status updates from serial_reader.py."""
    global serial_status, serial_message

    with state_lock:
        serial_status = status
        serial_message = message


def on_note_received(note_name):
    """Receive a valid note from serial_reader.py."""
    global last_note

    with state_lock:
        # Save notes only while recording is active.
        if recording:
            notes.append(note_name)
            last_note = note_name


@app.route("/")
def index():
    """Show the main page."""
    return render_template("index.html")


@app.route("/start", methods=["POST"])
def start_recording():
    """Start recording notes."""
    global recording

    with state_lock:
        recording = True

    return jsonify({"ok": True, "message": "녹음을 시작했습니다."})


@app.route("/stop", methods=["POST"])
def stop_recording():
    """Stop recording notes."""
    global recording

    with state_lock:
        recording = False

    return jsonify({"ok": True, "message": "녹음을 종료했습니다."})


@app.route("/reset", methods=["POST"])
def reset_notes():
    """Clear notes and remove the generated MusicXML file."""
    global last_note

    with state_lock:
        notes.clear()
        last_note = None

    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)

    return jsonify({"ok": True, "message": "초기화했습니다."})


@app.route("/notes")
def get_notes():
    """Return the current app state as JSON."""
    with state_lock:
        return jsonify(
            {
                "recording": recording,
                "notes": list(notes),
                "last_note": last_note,
                "serial_status": serial_status,
                "serial_message": serial_message,
                "score_generated": os.path.exists(OUTPUT_FILE),
            }
        )


@app.route("/generate", methods=["POST"])
def generate_score():
    """Generate output/generated_score.musicxml from the current notes."""
    with state_lock:
        current_notes = list(notes)

    if not current_notes:
        return jsonify({"ok": False, "message": "먼저 음을 입력해 주세요."}), 400

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    generate_musicxml(current_notes, OUTPUT_FILE)

    return jsonify({"ok": True, "message": "MusicXML 악보를 생성했습니다."})


@app.route("/download")
def download_score():
    """Download the generated MusicXML file."""
    if not os.path.exists(OUTPUT_FILE):
        return (
            jsonify({"ok": False, "message": "먼저 악보 생성 버튼을 눌러 주세요."}),
            404,
        )

    return send_file(
        OUTPUT_FILE,
        as_attachment=True,
        download_name="generated_score.musicxml",
    )


if __name__ == "__main__":
    start_serial_reader(
        port=SERIAL_PORT,
        baud_rate=BAUD_RATE,
        on_note_received=on_note_received,
        on_status_changed=on_serial_status_changed,
    )

    # use_reloader=False prevents Flask from opening the serial port twice.
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
