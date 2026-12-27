#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(115200);
  Wire.begin();

  if (!mpu.begin()) {
    Serial.println("ERROR,MPU6050_NOT_FOUND");
    while (1) delay(1000);
  }

  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  delay(500);
  Serial.println("OrthoSense,READY");
}

void loop() {
  sensors_event_t accel, gyro, temp;
  mpu.getEvent(&accel, &gyro, &temp);

  // timestamp, ax, ay, az, gx, gy, gz, temperature
  Serial.print(millis());
  Serial.print(",");
  Serial.print(accel.acceleration.x, 3); Serial.print(",");
  Serial.print(accel.acceleration.y, 3); Serial.print(",");
  Serial.print(accel.acceleration.z, 3); Serial.print(",");
  Serial.print(gyro.gyro.x, 3); Serial.print(",");
  Serial.print(gyro.gyro.y, 3); Serial.print(",");
  Serial.print(gyro.gyro.z, 3); Serial.print(",");
  Serial.println(temp.temperature, 2);

  delay(50); // ~20 samples/sec
}
