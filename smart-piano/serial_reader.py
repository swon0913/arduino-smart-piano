import threading
import time


# Only these values from Arduino are saved as notes.
VALID_NOTES = {"C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"}


def read_serial_loop(port, baud_rate, on_note_received, on_status_changed=None):
    """Read Arduino Serial lines forever without stopping the Flask server."""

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

            # timeout=1 lets the loop continue even when no data arrives.
            with serial.Serial(port, baud_rate, timeout=1) as ser:
                message = f"{port} 연결됨"
                print(f"[Serial] {message}")
                update_status("connected", message)

                while True:
                    raw_line = ser.readline()
                    note_name = raw_line.decode("utf-8", errors="ignore").strip()

                    # Ignore empty lines.
                    if not note_name:
                        continue

                    if note_name in VALID_NOTES:
                        on_note_received(note_name)
                        print(f"[Serial] note: {note_name}")
                    else:
                        # START or debug text from Arduino is harmless.
                        print(f"[Serial] ignored: {note_name}")

        except Exception as error:
            message = f"{port} 연결 실패: {error}"
            print(f"[Serial] {message}")
            print("[Serial] 3초 후 다시 연결을 시도합니다.")
            update_status("error", message)
            time.sleep(3)


def start_serial_reader(port, baud_rate, on_note_received, on_status_changed=None):
    """Start the serial reader in a background thread."""
    thread = threading.Thread(
        target=read_serial_loop,
        args=(port, baud_rate, on_note_received, on_status_changed),
        daemon=True,
    )
    thread.start()
    return thread
