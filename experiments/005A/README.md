# Experiment 005A · ESP32-S3 sampling and processing time

**20 December 2026 · MPU6050 · Nominal period 10 ms (100 Hz)**

**Result.** The last 5,000 recorded intervals were all 10.000 ms at the resolution of the timing reports. The first 1,000 intervals included a 461.011 ms gap. Its origin remains unknown.

## Measurements

The sketch uses the ESP32 clock to time the start of successive sensor updates. It collects 1,000 intervals per report. It marks the end of the IMU read and the end of the orientation calculation before sending servo commands. Each read and filter duration below is a block average. The protocol calls for USB only, servos disconnected and the frame stationary.

| Block | Rate (Hz) | Mean (ms) | Min (ms) | Max (ms) | Read (µs) | Filter (µs) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 95.67 | 10.453 | 10.000 | 461.011 | 1640.5 | 5.7 |
| 2 | 100.00 | 10.000 | 10.000 | 10.000 | 1640.5 | 5.8 |
| 3 | 100.00 | 10.000 | 10.000 | 10.000 | 1640.5 | 5.8 |
| 4 | 100.00 | 10.000 | 10.000 | 10.000 | 1640.5 | 5.7 |
| 5 | 100.00 | 10.000 | 10.000 | 10.000 | 1640.5 | 5.7 |
| 6 | 100.00 | 10.000 | 10.000 | 10.000 | 1640.5 | 5.7 |

## Calculations

- **Overall rate.** The six blocks sum to approximately 60.453 seconds of recorded intervals. Dividing 6,000 by 60.453 gives 99.25 Hz. Printed averages are rounded.
- **Timing budget.** In blocks 2–6 the read and filter used 1,640.50 + 5.74 = 1,646.24 µs on average. Dividing by 10,000 µs gives 16.46% of the nominal period. The remaining 8.354 ms includes other work and intentional waiting. The timings do not measure total CPU utilization.
- **Outlier.** Block 1 took about 453 ms longer than the 10-second target. The longest interval exceeded its target by 451.011 ms, accounting for about 99.6% of the excess. The gap spans approximately 46 nominal sampling intervals. The sketch skips gyro integration across gaps longer than 100 ms.
- **Scope.** These six summaries cannot identify exactly when the gap occurred, what caused it or the worst single read time. Calibration normally resets the sample timestamp at completion. End-to-end delay, physical response, internal sensor timing and filter lag require separate measurements.

## Decision and follow-up

Keep the same filter and nominal sampling period. With the servos and battery disconnected, leave Serial Monitor open and collect six more reports without resetting. Then reset once and save the first two reports after calibration. Keep the same monitor settings throughout and note any USB reconnects. This tests whether a long interval recurs during continuous operation or near a restart. A single repeat cannot prove the cause.


## Files

- [Original six serial lines](data/raw/timing.txt)
- [Results by block](data/processed/timing_blocks.csv)
- [Python analysis](analysis/analyze.py)

Run `py analysis/analyze.py` from this extracted folder on Windows. The analysis uses only the Python standard library. The input consists of six summaries, so the original 6,000 individual readings cannot be reconstructed.
