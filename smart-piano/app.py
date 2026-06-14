import os
import threading

from flask import Flask, jsonify, render_template, send_file

from serial_reader import start_serial_reader
from sheet_generator import generate_musicxml


# Arduino 포트가 COM4, COM5 등으로 잡히면 이 값을 바꾸면 됩니다.
# 서버 실행 중에는 Arduino IDE의 Serial Monitor를 닫아두어야 합니다.
SERIAL_PORT = "COM5"
BAUD_RATE = 9600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "generated_score.musicxml")

app = Flask(__name__)

# 이 프로젝트는 데이터베이스 없이 서버 메모리만 사용합니다.
# 서버를 끄면 녹음된 음 목록도 초기화됩니다.
notes = []
recording = False
last_note = None

# 웹 화면에 보여줄 Arduino 연결 상태입니다.
serial_status = "starting"
serial_message = "Arduino 연결 준비 중"

# 시리얼 읽기 스레드와 Flask 요청이 동시에 상태를 바꿀 수 있어 Lock을 사용합니다.
state_lock = threading.Lock()


def on_serial_status_changed(status, message):
    """serial_reader.py에서 전달한 연결 상태를 저장합니다."""
    global serial_status, serial_message

    with state_lock:
        serial_status = status
        serial_message = message


def on_note_received(note_name):
    """serial_reader.py에서 전달한 유효한 음을 저장합니다."""
    global last_note

    with state_lock:
        # 녹음 중일 때만 음을 저장합니다.
        if recording:
            notes.append(note_name)
            last_note = note_name


@app.route("/")
def index():
    """메인 웹 페이지를 보여줍니다."""
    return render_template("index.html")


@app.route("/start", methods=["POST"])
def start_recording():
    """녹음을 시작합니다."""
    global recording

    with state_lock:
        recording = True

    return jsonify({"ok": True, "message": "녹음을 시작했습니다."})


@app.route("/stop", methods=["POST"])
def stop_recording():
    """녹음을 종료합니다."""
    global recording

    with state_lock:
        recording = False

    return jsonify({"ok": True, "message": "녹음을 종료했습니다."})


@app.route("/reset", methods=["POST"])
def reset_notes():
    """저장된 음 목록과 생성된 MusicXML 파일을 초기화합니다."""
    global last_note

    with state_lock:
        notes.clear()
        last_note = None

    if os.path.exists(OUTPUT_FILE):
        os.remove(OUTPUT_FILE)

    return jsonify({"ok": True, "message": "초기화했습니다."})


@app.route("/notes")
def get_notes():
    """현재 녹음 상태와 음 목록을 JSON으로 반환합니다."""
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
    """현재 음 목록으로 output/generated_score.musicxml 파일을 생성합니다."""
    with state_lock:
        current_notes = list(notes)

    if not current_notes:
        return jsonify({"ok": False, "message": "먼저 음을 입력해 주세요."}), 400

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    generate_musicxml(current_notes, OUTPUT_FILE)

    return jsonify({"ok": True, "message": "MusicXML 악보를 생성했습니다."})


@app.route("/download")
def download_score():
    """생성된 MusicXML 파일을 다운로드합니다."""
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

    # use_reloader=False는 Flask가 시리얼 포트를 두 번 여는 문제를 막기 위해 사용합니다.
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
