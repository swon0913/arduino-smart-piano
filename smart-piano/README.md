# Arduino Smart Piano

아두이노 버튼 피아노에서 입력된 음을 Python Flask 서버가 시리얼 통신으로 읽고, 웹 화면에서 음 목록을 확인한 뒤 MusicXML 악보 파일로 생성하는 프로젝트입니다.

이 버전은 실행 가능한 최소 버전입니다. PDF 변환, 로그인, DB, Docker, React, AI 기능은 사용하지 않습니다.

## 사용 기술

- Python 3
- Flask
- pyserial
- music21
- HTML/CSS/JavaScript
- Arduino Serial 통신

## 파일 구조

```text
arduino-smart-piano/
├─ arduino/
│  └─ smart_piano_arduino/
│     └─ smart_piano_arduino.ino
└─ smart-piano/
   ├─ app.py
   ├─ serial_reader.py
   ├─ sheet_generator.py
   ├─ requirements.txt
   ├─ README.md
   ├─ templates/
   │  └─ index.html
   ├─ static/
   │  ├─ style.css
   │  └─ main.js
   └─ output/
      └─ generated_score.musicxml
```

`output/generated_score.musicxml` 파일은 웹에서 악보 생성 버튼을 누르면 자동으로 만들어집니다.

## 설치 방법

터미널 또는 PowerShell에서 `smart-piano` 폴더로 이동합니다.

```powershell
cd C:\dev\arduino-smart-piano\smart-piano
```

필요한 패키지를 설치합니다.

```powershell
pip install -r requirements.txt
```

또는 아래처럼 직접 설치해도 됩니다.

```powershell
pip install flask pyserial music21
```

## 실행 방법

1. Arduino IDE에서 `arduino/smart_piano_arduino/smart_piano_arduino.ino`를 열고 Arduino UNO에 업로드합니다.
2. Arduino UNO를 PC에 연결합니다.
3. Arduino IDE의 Serial Monitor를 닫습니다.
4. PowerShell에서 Flask 서버를 실행합니다.

```powershell
python app.py
```

5. 브라우저에서 아래 주소로 접속합니다.

```text
http://127.0.0.1:5000
```

## Arduino 포트 변경 방법

기본 포트는 `COM3`입니다.

포트가 다르면 `app.py` 상단의 값을 바꾸면 됩니다.

```python
SERIAL_PORT = "COM3"
```

예를 들어 Arduino가 `COM4`에 연결되어 있으면 이렇게 바꿉니다.

```python
SERIAL_PORT = "COM4"
```

Windows에서 포트는 장치 관리자에서 확인할 수 있습니다.

## 사용 방법

1. 웹 화면에서 `녹음 시작` 버튼을 누릅니다.
2. Arduino 버튼을 눌러 `C4`, `D4`, `E4`, `F4`, `G4`, `A4`, `B4`, `C5` 음을 입력합니다.
3. 웹 화면에서 마지막 입력 음과 전체 음 목록을 확인합니다.
4. 입력이 끝나면 `녹음 종료` 버튼을 누릅니다.
5. `악보 생성` 버튼을 눌러 MusicXML 파일을 생성합니다.
6. `다운로드` 버튼을 눌러 `generated_score.musicxml` 파일을 다운로드합니다.
7. 다시 시작하려면 `초기화` 버튼을 누릅니다.

## 웹 화면에서 확인할 수 있는 상태

- `Arduino 상태`: 시리얼 포트 연결 성공/실패 여부를 표시합니다.
- `악보 파일`: MusicXML 파일이 생성되었는지 표시합니다.
- `마지막 입력 음`: 가장 최근에 입력된 음을 표시합니다.
- `입력된 음 개수`: 현재 저장된 음 개수를 표시합니다.

## 발표 시연 순서

1. Arduino 버튼을 누르면 OLED에 음이 표시되는 것을 보여줍니다.
2. 웹 화면에서 `Arduino 상태`가 연결됨인지 확인합니다.
3. `녹음 시작` 버튼을 누릅니다.
4. Arduino 버튼을 여러 번 눌러 음을 입력합니다.
5. 웹 화면의 마지막 입력 음과 음 목록이 바뀌는 것을 보여줍니다.
6. `녹음 종료` 버튼을 누릅니다.
7. `악보 생성` 버튼을 눌러 MusicXML 파일을 만듭니다.
8. `다운로드` 버튼으로 파일을 저장합니다.
9. MuseScore Studio에서 MusicXML 파일을 열어 악보를 확인합니다.

## Arduino Serial 출력 형식

Arduino에서는 한 줄에 하나의 음을 출력해야 합니다.

```text
C4
D4
E4
G4
C5
```

Python 서버는 아래 값만 유효한 음으로 저장합니다.

```text
C4, D4, E4, F4, G4, A4, B4, C5
```

빈 문자열이나 다른 값은 무시합니다.

## 예상 오류 해결

### 포트를 열 수 없다는 오류가 나올 때

Arduino IDE의 Serial Monitor가 켜져 있으면 Python이 같은 포트를 사용할 수 없습니다.

해결 방법:

- Arduino IDE Serial Monitor를 닫습니다.
- 서버를 다시 실행합니다.

### COM3 포트를 찾을 수 없을 때

Arduino가 다른 포트에 연결되어 있을 수 있습니다.

해결 방법:

- Windows 장치 관리자에서 Arduino 포트를 확인합니다.
- `app.py`의 `SERIAL_PORT = "COM3"` 값을 `COM4`, `COM5` 등 실제 포트로 변경합니다.

### 웹 화면에 음이 안 들어올 때

확인할 것:

- 웹에서 `녹음 시작` 버튼을 눌렀는지 확인합니다.
- Arduino 코드에서 `Serial.println("C4")`처럼 한 줄씩 출력하는지 확인합니다.
- Arduino IDE Serial Monitor가 닫혀 있는지 확인합니다.
- PowerShell 터미널에 `[Serial] note: C4` 같은 로그가 찍히는지 확인합니다.

### 다운로드가 안 될 때

MusicXML 파일이 아직 생성되지 않았을 수 있습니다.

해결 방법:

- 먼저 `악보 생성` 버튼을 누릅니다.
- 그 다음 `다운로드` 버튼을 누릅니다.
