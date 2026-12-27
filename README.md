# OrthoSense — Joint Ventures

A lightweight local prototype for AI-assisted Osteoarthritis early screening.

## Stack
- Frontend: HTML/CSS/JavaScript
- Local backend: Python + Flask
- Database: SQLite
- Hardware: Arduino Nano + MPU6050
- Hardware communication: USB Serial

## 1. Install
Open this folder in VS Code and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

If `py` is unavailable, use `python`.

## 2. Arduino
Install these Arduino libraries:
- Adafruit MPU6050
- Adafruit Unified Sensor

Open `arduino/orthosense_nano.ino` in Arduino IDE, select your Arduino Nano and COM port, then upload.

Set Serial Monitor to 115200 baud to verify readings. Close Serial Monitor before running Python.

## 3. Run OrthoSense
In VS Code:

```powershell
.venv\Scripts\activate
python app.py
```

Open the address shown by Flask, normally:

http://127.0.0.1:5000

## Important
The current "AI-assisted" result is a transparent screening-support heuristic, not a trained medical AI model and not a diagnosis. Replace/augment it with a clinically validated model or approved AI service only after the data pipeline is working.

## Wiring — classic Arduino Nano
MPU6050 SDA -> A4
MPU6050 SCL -> A5
MPU6050 GND -> GND
MPU6050 VCC -> follow your breakout board's voltage requirement (many boards accept 5V; bare sensors require 3.3V).

If your board is a Nano ESP32 or another Nano variant, use its correct pinout instead.
