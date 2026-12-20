# Experiment 006C • No-motion control

20 December 2026 • ESP32-S3 and MPU6050 • 100 Hz

**Question** — Can the 2.65° roll change in 006B also occur over the same time with the case left alone?

**Result** — Roll changed by +0.012° during the no-motion run. The hand-tilt run changed by −2.646°. A change in the physical angle of the sensor during handling is the leading explanation. The data cannot distinguish the case leaning from the IMU moving inside the case. This trial measures short-term repeatability. Absolute accuracy and the position of the inner gimbal require separate measurements.

![Hand-tilt and no-motion roll changes, shown on different vertical scales](plots/no_motion_control.png)

## Method

The 006C procedure uses the same sketch, [logger](logger/TVC_Filter_006.html) and filter settings as 006B. Leave the case untouched throughout all prompts. The tilt, hold and return labels in the file represent timed cues. There is no independent record of contact.

For each run, average the readings during the initial still period (9.99–39.98 s, 3,000 samples) and during the final five seconds (59.99–64.98 s, 500 samples). Subtract the first mean from the last. The shaded windows on the graph mark these two periods. All values below use α = 0.98.

| Run | Mean initial roll | Mean final roll | Roll change | Pitch change |
|---|---:|---:|---:|---:|
| 006A • large tilt | +0.291° | −0.753° | −1.044° | −0.177° |
| 006B • smaller tilt | +0.047° | −2.599° | −2.646° | −0.170° |
| 006C • no motion | −0.035° | −0.023° | +0.012° | +0.005° |

In 006C the initial roll standard deviation was 0.029°. Across all four coefficients the roll change ranged from +0.0096° to +0.0119°. The accelerometer alone showed a change of +0.0065° in 006C and −2.642° in 006B. A similar offset across the filters and accelerometer in 006B makes a filter setting an unlikely cause.

## Decision and next test

Keep α = 0.98. Use the 5° wedge for a repeatable tilt. With the case alone on a flat desk, mark its position and facing direction, leave USB slack and check that the lower ring sits flush. Record flat, tilted and flat again under one calibration. Let go for each measurement. Repeat the same direction three times to see whether the offset comes back. A side view showing the case and a fixed reference can help distinguish a lean from an internal shift. Treat 5° as nominal until the printed angle is measured.

## Reproduction

The [analysis](analysis/compare.py) reads the three [original CSVs](data/raw/) in timestamp order. From the extracted folder on Windows, run with Python 3.10 or newer.

```powershell
py -m pip install -r requirements.txt
py analysis/compare.py
```

The script checks each recording for 6,499 packets and 6,498 consecutive intervals of 10,000 µs. It reconstructs the filter from the raw measurements using the first 500 rows for calibration. Every recorded angle agrees within 0.000000051° of the replay.

See [filter metrics](data/processed/metrics.csv), [checks](data/processed/checks.csv) and [unzeroed accelerometer averages](data/processed/reference.csv). The gyro sum in the checks covers only the three timed movement cues. In 006A the main return happened later, so this sum misses that movement.
