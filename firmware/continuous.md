# Earlier bench source • Continuous angle stream

Archived reference from the development workspace. This sketch automatically starts servo signals after calibration. It was written for unloaded servos. The pulse bounds in the sketch do not establish safe mechanical travel for an assembled gimbal. Reproducing the plots requires only the saved data. The later [F6 sensor sketch](F6.md) is separate.

```cpp
// ESP32-S3 tabletop hand-tilt demonstration. Unloaded SG90s only.
// Both outputs start automatically after a stationary zero on every boot.
// X stops pulses, B resumes, Z recalibrates. 115200 baud, one letter at a time.
// 1500 us is a nominal neutral command, not a verified mechanical center.
#include <Wire.h>
#include <MPU6050.h>     // Electronic Cats
#include <ESP32Servo.h>
#include <math.h>

constexpr uint8_t IMU_ADDR = 0x68;
constexpr int PITCH_PIN = 4, ROLL_PIN = 5;
constexpr float TO_DEGREES = 57.2957795f;
MPU6050 imu(IMU_ADDR);
Servo pitchMotor, rollMotor;
float ax, ay, az, gx, gy, gz; // g and degrees/second
float biasX, biasY, biasZ;
float sp, cp, sr, cr;         // sine and cosine of reference pitch and roll
float pitch, roll;

bool enabled = true, calibrated = false, online = false;
uint32_t lastSample, lastPrint, lastRetry;
int pUs = 0, rUs = 0;

void outputsOff() {
  if (pitchMotor.attached()) pitchMotor.detach();
  if (rollMotor.attached()) rollMotor.detach();
  enabled = false;
  pitch=roll=0; // resume from neutral after a manual stop
  pUs = rUs = 0;
}

int16_t wordFromIMU() {
  int hi = Wire.read();
  int lo = Wire.read();
  return (int16_t)((hi << 8) | lo);
}

bool readIMU() {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write((uint8_t)0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(IMU_ADDR, (size_t)14, true) != 14) return false;
  ax = wordFromIMU() / 16384.0f;
  ay = wordFromIMU() / 16384.0f;
  az = wordFromIMU() / 16384.0f;
  wordFromIMU(); // temperature
  gx = wordFromIMU() / 131.0f;
  gy = wordFromIMU() / 131.0f;
  gz = wordFromIMU() / 131.0f;
  return true;
}

int demoPulse(float tilt) {
  // A small visible movement on an unloaded servo. Not a measured shaft angle.
  float offset=fmaxf(-50.0f,fminf(50.0f,tilt*5.0f));
  return 1500+(int)lroundf(offset);
}

void sendBoth(int p, int r) {
  if (!enabled) return;
  if (!pitchMotor.attached() || !rollMotor.attached()) {
    pitchMotor.setPeriodHertz(50);
    rollMotor.setPeriodHertz(50);
    pitchMotor.attach(PITCH_PIN,1000,2000);
    rollMotor.attach(ROLL_PIN,1000,2000);
    if (!pitchMotor.attached() || !rollMotor.attached()) {
      outputsOff();
      Serial.println("Servo attach failed. Check GPIO 4/5, then send B.");
      return;
    }
  }
  pUs=p; rUs=r;
  pitchMotor.writeMicroseconds(pUs);
  rollMotor.writeMicroseconds(rUs);
}

// Handle a stop even while collecting the 500 calibration readings.
bool stopRequested() {
  while (Serial.available()) {
    int c=Serial.read();
    if (c=='X' || c=='x') {
      outputsOff();
      Serial.println("PWM off. Send B to resume.");
      return true;
    }
  }
  return false;
}

bool zeroHere() {
  if (pitchMotor.attached()) sendBoth(1500,1500);
  Serial.println("Keep still at zero for about 6 seconds.");
  delay(400);
  float x=0, y=0, z=0, tx=0, ty=0, tz=0;
  float a2=0, g2=0;
  constexpr int N=500;
  for (int i=0; i<N; ++i) {
    if (stopRequested()) return false;
    if (!readIMU()) { online=false; return false; }
    x+=ax; y+=ay; z+=az;
    tx+=gx; ty+=gy; tz+=gz;
    a2+=ax*ax+ay*ay+az*az;
    g2+=gx*gx+gy*gy+gz*gz;
    delay(10);
  }
  x/=N; y/=N; z/=N; tx/=N; ty/=N; tz/=N;
  float len2=x*x+y*y+z*z, rate2=tx*tx+ty*ty+tz*tz;
  float yz=sqrtf(y*y+z*z);
  // Reject a moving sensor, bad data, or the sensor X axis pointing straight up.
  if (len2<0.64f || len2>1.44f || yz<0.25f || rate2>25.0f ||
      a2/N-len2>0.0025f || g2/N-rate2>2.25f) {
    Serial.println("Zero rejected. Hold still with sensor X near horizontal. Retrying.");
    return false;
  }
  biasX=tx; biasY=ty; biasZ=tz;
  // Re-express both vectors with the average gravity direction as local +Z.
  // The sensor X axis projected onto the horizontal plane defines local +X.
  sp=-x/sqrtf(len2); cp=yz/sqrtf(len2);
  sr=y/yz; cr=z/yz;
  pitch=roll=0;
  calibrated=true;
  Serial.println("Zero set.");
  return true;
}

bool connectIMU() {
  if (!imu.testConnection()) return false;
  imu.initialize();
  delay(150);
  return imu.testConnection() && readIMU();
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  if (!Wire.begin(8,9,100000)) {
    for (;;) {Serial.println("I2C start failed. Check pins 8/9 and reset."); delay(1000);}
  }
  lastRetry=millis()-1000U;
}

void loop() {
  int key=Serial.available() ? Serial.read() : -1;
  if (key>='a' && key<='z') key-='a'-'A';
  if (key=='X') {
    outputsOff();
    Serial.println("PWM off. Send B to resume.");
    return;
  }
  if (key=='B') enabled=true;
  if (key=='Z') calibrated=false; // does not override a manual stop
  if (!enabled) { delay(1); return; }

  if (!online) {
    if (millis()-lastRetry<1000U) { delay(1); return; }
    lastRetry=millis();
    online=connectIMU();
    if (!online) { Serial.println("Waiting for IMU at 0x68. Retrying."); return; }
    lastSample=micros();
    Serial.println("IMU connected.");
    return;
  }
  if (!calibrated) {
    if (!zeroHere() || stopRequested()) return;
    sendBoth(1500,1500);
    lastSample=micros();
    return;
  }

  uint32_t now=micros(), elapsed=now-lastSample;
  if (elapsed<10000U) { delay(1); return; }
  lastSample=now;
  if (!readIMU()) {
    // Keep both pulse trains active during a sensor outage. Preserve zero.
    sendBoth(1500,1500);
    pitch=roll=0; // do not replay the old tilt on reconnect
    online=false;
    lastRetry=millis();
    Serial.println("IMU read failed. Commanding neutral and retrying.");
    return;
  }
  float mag2=ax*ax+ay*ay+az*az;
  bool useGravity=(mag2>=0.49f && mag2<=1.69f);
  float x=cp*ax+sp*(sr*ay+cr*az);
  float y=cr*ay-sr*az;
  float z=-sp*ax+cp*(sr*ay+cr*az);
  float rollRate=cp*(gx-biasX)+sp*(sr*(gy-biasY)+cr*(gz-biasZ));
  float pitchRate=cr*(gy-biasY)-sr*(gz-biasZ);
  float tiltP=atan2f(-x,sqrtf(y*y+z*z))*TO_DEGREES;
  float tiltR=atan2f(y,z)*TO_DEGREES;
  // During a bump, keep tracking rotation with the gyro. Skip the
  // acceleration correction until the magnitude is plausible again.
  // Never integrate a stale rate across a long sampling gap.
  float dt=elapsed<=100000U ? elapsed*0.000001f : 0.0f;
  float alpha=useGravity ? 0.49f/(0.49f+dt) : 1.0f;
  pitch=alpha*(pitch+pitchRate*dt)+(1-alpha)*tiltP;
  roll=alpha*(roll+rollRate*dt)+(1-alpha)*tiltR;

  // Always command both channels. Large tilts saturate at the pulse limits.
  sendBoth(demoPulse(pitch),demoPulse(roll));
  if (millis()-lastPrint>=200U) {
    lastPrint=millis();
    Serial.printf("P %.2f deg | R %.2f deg | %.2f g | %s | P %d R %d us\n",
                  pitch,roll,sqrtf(mag2),useGravity?"filtered":"gyro only",pUs,rUs);
  }
  delay(1);
}

```
