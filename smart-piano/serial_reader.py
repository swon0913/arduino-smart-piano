import threading
import time


# Arduino에서 들어오는 값 중 아래 음만 저장합니다.
VALID_NOTES = {"C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"}


def read_serial_loop(port, baud_rate, on_note_received, on_status_changed=None):
    """Flask 서버를 멈추지 않고 Arduino Serial 데이터를 계속 읽습니다."""

    def update_status(status, message):
        if on_status_changed:
            on_status_changed(status, message)

    try:
        import serial
    except ImportError:
        message = "pyserial이 설치되어 있지 않습니다."
        print(f"[Serial] {message}")
        update_status("error", message)
        return

    while True:
        try:
            message = f"{port} 연결 시도 중"
            print(f"[Serial] {message}")
            update_status("connecting", message)

            # timeout=1은 데이터가 없어도 1초마다 다시 확인하게 해줍니다.
            with serial.Serial(port, baud_rate, timeout=1) as ser:
                message = f"{port} 연결됨"
                print(f"[Serial] {message}")
                update_status("connected", message)

                while True:
                    raw_line = ser.readline()
                    note_name = raw_line.decode("utf-8", errors="ignore").strip()

                    # 빈 줄은 무시합니다.
                    if not note_name:
                        continue

                    if note_name in VALID_NOTES:
                        on_note_received(note_name)
                        print(f"[Serial] note: {note_name}")
                    else:
                        # Arduino의 START나 디버그 문구는 음이 아니므로 무시합니다.
                        print(f"[Serial] ignored: {note_name}")

        except Exception as error:
            message = f"{port} 연결 실패: {error}"
            print(f"[Serial] {message}")
            print("[Serial] 3초 후 다시 연결을 시도합니다.")
            update_status("error", message)
            time.sleep(3)


def start_serial_reader(port, baud_rate, on_note_received, on_status_changed=None):
    """시리얼 읽기를 백그라운드 스레드로 시작합니다."""
    thread = threading.Thread(
        target=read_serial_loop,
        args=(port, baud_rate, on_note_received, on_status_changed),
        daemon=True,
    )
    thread.start()
    return thread
