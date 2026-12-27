// ============================================================
// POSTURE DETECTOR — MPU-6050 raw accel (no DMP) + Flex Sensor
// Arduino Nano | Vibration motors on D4, D5
// ============================================================

#include <Wire.h>

// --- PINS ---
const int FLEX_PIN    = A0;
const int VIBR_MOTOR1 = 4;
const int VIBR_MOTOR2 = 5;

// --- MPU ADDRESS ---
#define MPU_ADDR 0x68

// --- MPU CALIBRATION ---
float baselinePitch = 0.0;
const float HUNCH_THRESHOLD = 10.0;  // degrees forward = vibrate

// --- FLEX SENSOR (display only) ---
float flatBase;
float bentLimit;

// ============================================================
// AVERAGED READING (original, unchanged)
// ============================================================
float readAvg(int pin) {
  long sum = 0;
  for (int j = 0; j < 30; j++) {
    sum += analogRead(pin);
    delay(100);
  }
  return sum / 30.0;
}

// ============================================================
// RAW MPU READ — direct I2C, no library needed
// ============================================================
void readMPURaw(int16_t &ax, int16_t &ay, int16_t &az) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);  // starting register for accel data
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 6, true);
  ax = (Wire.read() << 8) | Wire.read();
  ay = (Wire.read() << 8) | Wire.read();
  az = (Wire.read() << 8) | Wire.read();
}

// ============================================================
// GET PITCH — averaged over 10 samples
// MPU flat side against back, vertical:
//   Y axis = forward/back tilt = pitch we care about
// ============================================================
float getPitch() {
  long ax_sum = 0, ay_sum = 0, az_sum = 0;
  int16_t ax, ay, az;
  for (int i = 0; i < 10; i++) {
    readMPURaw(ax, ay, az);
    ax_sum += ax;
    ay_sum += ay;
    az_sum += az;
    delay(1000);
  }
  float axf = ax_sum / 10.0;
  float ayf = ay_sum / 10.0;
  float azf = az_sum / 10.0;

  // Pitch = forward/back tilt angle in degrees
 float pitch = atan2(axf, azf) * 180.0 / M_PI;
  return pitch;
}

// ============================================================
// SETUP
// ============================================================
void setup() {
  Serial.begin(115200);
  while (!Serial);

  pinMode(VIBR_MOTOR1, OUTPUT);
  pinMode(VIBR_MOTOR2, OUTPUT);
  digitalWrite(VIBR_MOTOR1, LOW);
  digitalWrite(VIBR_MOTOR2, LOW);

  // ---- WAKE UP MPU-6050 (exits sleep mode) ----
  Wire.begin();
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);  // PWR_MGMT_1 register
  Wire.write(0x00);  // set to 0 = wake up
  Wire.endTransmission(true);
  delay(100);
  Serial.println("MPU-6050 awake.");

// Flex sensor: no calibration, display raw only
  flatBase  = 0.0;
  bentLimit = 1023.0;

  // ---- MPU POSTURE CALIBRATION: 5s STRAIGHT ----
  Serial.println("\n=== MPU CALIBRATION ===");
  Serial.println("Sit STRAIGHT for 5 seconds...");
  float pitchSum = 0;
  int   pitchCount = 0;
  unsigned long calStart = millis();

  while (millis() - calStart < 5000) {
    float p = getPitch();
    pitchSum += p;
    pitchCount++;
    Serial.print("Calibrating... Pitch: "); Serial.println(p, 1);
    delay(2000);
  }
  baselinePitch = pitchSum / pitchCount;
  Serial.print("Baseline pitch locked: "); Serial.println(baselinePitch, 1);

  // ---- MPU POSTURE CALIBRATION: 5s HUNCHED ----
  Serial.println("\nNow HUNCH FORWARD for 5 seconds...");
  float hunchSum = 0;
  int   hunchCount = 0;
  unsigned long hunchStart = millis();

  while (millis() - hunchStart < 5000) {
    float p = getPitch();
    hunchSum += p;
    hunchCount++;
    Serial.print("Hunch reading... Pitch: "); Serial.println(p, 1);
    delay(2000);
  }
  float hunchPitch = hunchSum / hunchCount;
  Serial.print("Max hunch pitch: ");   Serial.println(hunchPitch, 1);
  Serial.print("Total hunch range: "); Serial.println(hunchPitch - baselinePitch, 1);

  Serial.println("\n=== MONITORING STARTED ===");
  Serial.println("Pitch | Delta | Vibrating | FlexRaw | FlexBend%");
}

// ============================================================
// LOOP
// ============================================================
void loop() {
  float pitch    = getPitch();
  int16_t ax, ay, az;
  readMPURaw(ax, ay, az);
  Serial.print("AX:"); Serial.print(ax);
  Serial.print(" AY:"); Serial.print(ay);
  Serial.print(" AZ:"); Serial.println(az);
  float deltaDeg = pitch - baselinePitch;

  // --- MPU CONTROLS VIBRATION ---
  bool vibrating = false;
  if (deltaDeg > HUNCH_THRESHOLD) {
    digitalWrite(VIBR_MOTOR1, HIGH);
    digitalWrite(VIBR_MOTOR2, HIGH);
    vibrating = true;
  } else {
    digitalWrite(VIBR_MOTOR1, LOW);
    digitalWrite(VIBR_MOTOR2, LOW);
  }

  // --- FLEX SENSOR: display only, no vibration control ---
  float current   = readAvg(FLEX_PIN);
  float flexRange = bentLimit - flatBase;
  if (abs(flexRange) < 10) flexRange = 1.0;
  float flexPercent = ((current - flatBase) / flexRange) * 100.0;
  flexPercent = constrain(flexPercent, 0.0, 100.0);

  // --- SERIAL OUTPUT ---
  Serial.print("Pitch: ");       Serial.print(pitch, 1);
  Serial.print("deg | Delta: "); Serial.print(deltaDeg, 1);
  Serial.print("deg | Vib: ");   Serial.print(vibrating ? "ON " : "off");
  Serial.print(" | FlexRaw: ");  Serial.print(current, 0);
  Serial.print(" | FlexBend: "); Serial.print(flexPercent, 1);
  Serial.println("%");
}