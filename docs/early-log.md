> Historical entries through October 2026. The open tasks at the end are the status at that time. See the [closeout log](engineering-log.md) for the final scope.

# Engineering Log

## Entry 001 - ESP32-S3 Setup
**Date:** September 25, 2026

### Objective
Set up the ESP32-S3 development board and verify that it can be programmed from the Arduino IDE.

### Setup
- ESP32-S3 development board
- USB connection to computer
- Arduino IDE
- ESP32 board package by Espressif Systems

### Test Procedure
1. Connected the ESP32-S3 to the computer using USB.
2. Selected `ESP32S3 Dev Module` in the Arduino IDE.
3. Uploaded a simple serial test program.
4. Opened the Serial Monitor at `115200 baud`.

### Result
The ESP32-S3 successfully uploaded code and printed messages to the Serial Monitor.

### Conclusion
The development environment and USB communication were working correctly.

### Next Step
Connect the MPU6050 and test I2C communication.

---

## Entry 002 - MPU6050 I2C Communication
**Date:** September 25, 2026

### Objective
Verify communication between the ESP32-S3 and MPU6050 IMU.

### Wiring

| MPU6050 | ESP32-S3 |
|---|---|
| VCC | 3.3 V |
| GND | GND |
| SDA | GPIO 8 |
| SCL | GPIO 9 |

### Test Procedure
1. Connected the MPU6050 to the ESP32-S3 using I2C.
2. Uploaded an I2C scanner program.
3. Monitored the detected I2C addresses through the Serial Monitor.

### Result

The MPU6050 was detected at:

```text
0x68
```

### Conclusion
The ESP32-S3 and MPU6050 were successfully communicating over I2C.

### Next Step
Read accelerometer and gyroscope measurements.

---

## Entry 003 - Raw IMU Measurements
**Date:** September 25, 2026

### Objective
Read raw acceleration and gyroscope measurements from the MPU6050.

### Test Procedure
1. Used the MPU6050 library to read all six motion values.
2. Observed raw accelerometer values.
3. Observed raw gyroscope values.
4. Moved and tilted the IMU by hand to verify that the readings changed.

### Result
The MPU6050 responded correctly to motion and orientation changes.

The accelerometer changed when the board was tilted, while the gyroscope changed primarily when the board was actively rotating.

### Conclusion
Both sensing systems inside the MPU6050 were functioning.

### Next Step
Convert the raw readings into meaningful physical units.

---

## Entry 004 - Servo and Hardware Integration
**Date:** September 25, 2026

### Objective
Connect two SG90 servos and verify that they can operate alongside the MPU6050.

### Hardware
- ESP32-S3
- MPU6050
- 2x SG90 micro servos
- Breadboard
- HW-131 breadboard power supply
- Jumper wires

### Servo Wiring

| Device | Connection |
|---|---|
| Pitch servo signal | GPIO 4 |
| Roll servo signal | GPIO 5 |
| Servo power | Regulated 5 V |
| Servo ground | Common ground |

The ESP32, MPU6050, servo power supply, and servos shared a common ground.

### Test Procedure
1. Powered the servos from the 5 V rail.
2. Connected Servo 1 to GPIO 4.
3. Connected Servo 2 to GPIO 5.
4. Commanded both servos to several positions.
5. Read MPU6050 data at the same time.

### Test Angles

```text
60 degrees
90 degrees
120 degrees
90 degrees
```

### Result
Both servos moved successfully while the ESP32 continued reading the MPU6050.

### Conclusion
The ESP32-S3, MPU6050, and both SG90 servos could operate simultaneously.

### Next Step
Convert the MPU6050 measurements into physical units.

---

## Entry 005 - Converting IMU Data to Physical Units
**Date:** September 26, 2026

### Objective
Convert the MPU6050 raw values into acceleration in `g` and angular velocity in `degrees/second`.

### Conversion Factors

For the default MPU6050 configuration:

```text
Accelerometer: 16384 counts/g
Gyroscope: 131 counts/(deg/s)
```

### Equations

```text
acceleration = raw acceleration / 16384
```

```text
angular velocity = raw gyro / 131
```

### Example Stationary Measurements

```text
Gyro (deg/s): 0.73, 1.13, -0.44
Accel (g):   -0.04, -0.01, 0.92
```

### Observation
The accelerometer showed most of gravity along the Z axis, which was expected while the board was lying approximately flat.

The gyroscope showed small non-zero values even though the board was stationary.

### Problem
The gyroscope had a noticeable zero-rate bias.

### Next Step
Implement automatic gyroscope calibration.

---

## Entry 006 - Gyroscope Bias Calibration
**Date:** September 26, 2026

### Objective
Reduce the false gyroscope rotation readings while the MPU6050 is stationary.

### Method
At startup:

1. Keep the MPU6050 completely still.
2. Collect 500 gyroscope samples.
3. Calculate the average reading for each axis.
4. Treat those averages as the gyro bias.
5. Subtract the bias from future measurements.

### Example Corrected Measurements

```text
Gyro corrected (deg/s): 0.17, -0.02, 0.01
Gyro corrected (deg/s): 0.02, -0.11, 0.17
Gyro corrected (deg/s): 0.06, -0.04, -0.07
Gyro corrected (deg/s): -0.13, 0.00, -0.05
Gyro corrected (deg/s): -0.07, 0.16, -0.18
```

### Result
The corrected gyroscope readings stayed close to zero when the board was stationary.

### Observation
Small variations remained because of normal sensor noise.

### Conclusion
Automatic gyro calibration significantly improved the zero-rate measurement.

### Next Step
Calculate pitch and roll from the accelerometer.

---

## Entry 007 - Pitch and Roll Estimation
**Date:** September 26, 2026

### Objective
Use accelerometer measurements to estimate the orientation of the MPU6050.

### Method
Gravity was used as the reference direction.

Roll was calculated using:

```text
roll = atan2(ay, az)
```

Pitch was calculated using:

```text
pitch = atan2(-ax, sqrt(ay^2 + az^2))
```

The angles were converted from radians to degrees.

### Example Level Measurements

```text
Pitch: 1.49 deg   Roll: 0.22 deg
Pitch: 1.37 deg   Roll: 0.17 deg
Pitch: 1.36 deg   Roll: 0.00 deg
Pitch: 1.48 deg   Roll: 0.38 deg
```

### Test Procedure
1. Held the MPU6050 approximately level.
2. Tilted it forward and backward.
3. Tilted it left and right.
4. Observed the pitch and roll values.

### Result
The measured angles responded correctly to the direction of tilt.

### Conclusion
Accelerometer-based pitch and roll estimation was working.

### Next Step
Combine accelerometer and gyroscope measurements using a complementary filter.

---

## Entry 008 - Complementary Filter
**Date:** September 26, 2026

### Objective
Create a smoother and more reliable pitch and roll estimate.

### Problem
The two MPU6050 sensors each have different weaknesses:

- The accelerometer gives a good long-term gravity reference but is sensitive to vibration and linear acceleration.
- The gyroscope responds smoothly to rotation but slowly drifts over time.

### Method
Implemented a complementary filter using:

```text
filtered angle =
alpha * (previous angle + gyro rate * dt)
+
(1 - alpha) * accelerometer angle
```

### Initial Filter Constant

```text
alpha = 0.98
```

### Sampling
The control loop used approximately:

```text
10 ms
```

between updates, corresponding to roughly:

```text
100 Hz
```

### Result
Pitch and roll measurements became smoother while still returning toward the accelerometer-based gravity reference.

### Conclusion
The complementary filter successfully combined the strengths of the accelerometer and gyroscope.

### Next Step
Use the measured orientation to control a servo.

---

## Entry 009 - One-Axis Proportional Servo Control
**Date:** September 26, 2026

### Objective
Command one SG90 servo based on measured pitch.

### Control Concept

The target orientation was:

```text
Target pitch = 0 degrees
```

The pitch error was calculated using:

```text
error = target pitch - measured pitch
```

A proportional controller converted the error into a servo command:

```text
servo command = 90 + Kp * error
```

### Initial Gain

```text
Kp = 1.0
```

### Servo Limits

```text
60 degrees to 120 degrees
```

### Test Procedure
1. Held the MPU6050 level.
2. Tilted the sensor forward and backward.
3. Observed both the measured pitch and servo position.

### Result
The pitch servo moved proportionally with the measured pitch error.

The servo moved in opposite directions depending on the sign of the pitch angle.

### Conclusion
The sensing-to-control-to-actuation chain worked successfully for one axis.

### Next Step
Add the second servo for two-axis control.

---

## Entry 010 - Two-Axis Proportional Control
**Date:** September 26, 2026

### Objective
Control two SG90 servos independently using measured pitch and roll.

### Configuration

```text
Pitch servo -> GPIO 4
Roll servo  -> GPIO 5
```

### Control Equations

```text
pitch error = target pitch - measured pitch
roll error  = target roll - measured roll
```

```text
pitch command = 90 + Kp_pitch * pitch error
roll command  = 90 + Kp_roll * roll error
```

### Initial Gains

```text
Kp_pitch = 1.0
Kp_roll  = 1.0
```

### Test Procedure
1. Tilted the MPU6050 forward and backward.
2. Verified that the pitch servo responded.
3. Tilted the MPU6050 left and right.
4. Verified that the roll servo responded.
5. Checked the direction of both servo responses.

### Result
Both servos responded correctly.

Forward/backward motion primarily controlled the pitch servo.

Left/right motion primarily controlled the roll servo.

### Conclusion
The two-axis sensing and control logic was functioning correctly.

### Next Step
Integrate the servos with the physical TVC gimbal.

---

## Entry 011 - 3D-Printed TVC Gimbal Assembly
**Date:** October 5, 2026

### Objective
Integrate the SG90 servos into a physical two-axis thrust-vectoring mechanism.

### Mechanical Hardware
- BPS.Space-style 3D-printed TVC gimbal
- 2x SG90 micro servos
- Servo horns
- Mechanical linkages
- Printed gimbal frame

### Assembly
Both SG90 servos were installed in the printed gimbal and connected to the linkage mechanism.

The mechanism was able to move in two axes.

### Current Status
The electronics and control software are functional, and the physical gimbal has been assembled.

### Important Design Note
The MPU6050 should ultimately be rigidly mounted to the main prototype body rather than the moving nozzle section.

The IMU measures the orientation that the controller is trying to stabilize, while the servos move the thrust-vectoring mechanism.

### Next Test
Before allowing large servo commands, determine the safe mechanical travel of the assembled gimbal.

Initial test commands should remain conservative:

```text
80 degrees
90 degrees
100 degrees
```

### Things to Check
- Mechanical binding
- Linkage interference
- Servo stalling
- Excessive linkage flex
- Maximum safe pitch travel
- Maximum safe roll travel
- Whether 90 degrees corresponds to the mechanical center

### Next Step
Determine safe servo limits and begin complete bench-prototype testing.

---

# Current Project Status

## Completed
- [x] ESP32-S3 programming setup
- [x] MPU6050 I2C communication
- [x] Raw accelerometer measurements
- [x] Raw gyroscope measurements
- [x] Physical-unit conversion
- [x] Gyroscope calibration
- [x] Pitch and roll estimation
- [x] Complementary filtering
- [x] One-axis proportional control
- [x] Two-axis proportional control
- [x] Two-servo integration
- [x] 3D-printed TVC gimbal assembly

## Current Work
- [ ] Center both servos mechanically
- [ ] Determine safe gimbal travel limits
- [ ] Check for mechanical binding
- [ ] Establish software servo limits
- [ ] Mount the MPU6050 to the prototype body

## Upcoming
- [ ] Complete bench prototype
- [ ] Begin closed-loop testing
- [ ] Tune proportional gains
- [ ] Investigate PD/PID control
- [ ] Log control data
- [ ] Plot system response
- [ ] Measure overshoot and settling time
