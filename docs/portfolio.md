# Portfolio and résumé copy

## Project description

I built a two-axis desktop gimbal using an ESP32-S3, an MPU6050 and two SG90 servos. My main question was how to tell a sensing error from a small change in the test setup. After a hand tilt, the reported roll ended 2.65° from its initial value. When I repeated the recording without touching the case, that difference fell to 0.012°. I used a printed wedge to compare four tilt directions and kept a final flat measurement to check whether I had reproduced the initial position. I then modeled a self-leveling platform in Python to study how feedback affects oscillation and settling time.

## Résumé

**Two-axis gimbal bench and leveling simulation** · ESP32-S3, Arduino C++, Python, CAD

- Integrated an MPU6050 and two SG90 servos into a 3D-printed bench assembly and recorded orientation data at 100 Hz for a six-position tilt check.
- Analyzed 6,000 samples in Python and measured a mean absolute deviation of 0.117° from a nominal 5° wedge across four directions.
- Compared P, PD and PID feedback in a two-axis simulation and measured 0.49 s simulated settling time for a 5° input using a ±0.25° tolerance.

## Interview prompt

**How did you decide whether to change the filter?** I checked whether the discrepancy appeared across several filter settings and in the accelerometer readings themselves. Then I removed the hand motion from the test. The result made me look at the physical setup first. A future measurement would use an independent angle reference to separate fixture and sensor errors.
