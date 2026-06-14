#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

const int buttonPins[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const char* noteNames[8] = {"C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"};

const int noteFreqs[8] = {
  262, 294, 330, 349, 392, 440, 494, 523
};

const int buzzerPin = 10;
const bool USE_BUZZER = true;  // Set to false when you do not want sound.

bool lastState[8] = {HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH, HIGH};

String lastNote = "-";
int noteCount = 0;

void showOLED(String note) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(1);
  display.setCursor(0, 0);
  display.println("Smart Piano");

  display.setCursor(0, 16);
  display.print("Status: ");
  display.println("Ready");

  display.setTextSize(2);
  display.setCursor(0, 32);
  display.print("Note:");
  display.println(note);

  display.setTextSize(1);
  display.setCursor(0, 56);
  display.print("Count: ");
  display.println(noteCount);

  display.display();
}

void setup() {
  Serial.begin(9600);

  for (int i = 0; i < 8; i++) {
    pinMode(buttonPins[i], INPUT_PULLUP);
  }

  pinMode(buzzerPin, OUTPUT);

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED failed");
    while (true);
  }

  display.clearDisplay();
  showOLED("-");
  Serial.println("START");
}

void loop() {
  for (int i = 0; i < 8; i++) {
    bool currentState = digitalRead(buttonPins[i]);

    if (lastState[i] == HIGH && currentState == LOW) {
      lastNote = noteNames[i];
      noteCount++;

      Serial.println(noteNames[i]);
      showOLED(lastNote);

      if (USE_BUZZER) {
        tone(buzzerPin, noteFreqs[i], 200);
      }
    }

    lastState[i] = currentState;
  }

  delay(30);
}
