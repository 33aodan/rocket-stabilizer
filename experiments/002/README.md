# Experiment 002 · Ten-minute stationary IMU test

**20 December 2026 · ESP32-S3 and MPU6050 · V5.2 bench measurements**

**Objective.** Measure the change in the filtered angle estimates while the frame is intended to remain still. Experiment 001 showed a −0.0749° difference in mean roll between two separate recordings. This time the logger ran continuously so the intervening readings are visible.

**Result.** The final minute averaged 0.0040° higher in pitch and 0.0379° higher in roll than the first minute. Roll rose unevenly. The change between minutes 9 and 10 alone was +0.0195°, about 52% of the overall change. The earlier shift was larger and in the opposite direction. Its cause remains unresolved.

![Ten one-minute averages for pitch and roll](plots/minute_means.png)

## Measurements

| Quantity | Pitch | Roll |
|---|---:|---:|
| First minute mean | −0.0043° | −0.0117° |
| Last minute mean | −0.0003° | +0.0262° |
| Last minus first | +0.0040° | +0.0379° |
| Full run mean | −0.0049° | +0.0045° |
| Full run sample standard deviation | 0.0200° | 0.0317° |
| Lowest reading | −0.06° | −0.13° |
| Highest reading | +0.08° | +0.12° |
| Fitted linear slope | +0.00094°/min | +0.00283°/min |

The first window covers 0 to under 60 seconds. The last covers 540 to under 600 seconds. Each contains 300 samples. Their midpoints are nine minutes apart. The change compares window means, while the fitted slope uses a least-squares line through all 3,000 readings against elapsed minutes. The slopes describe this run only. The CSV stores angles in 0.01° steps, so extra digits help compare averages but do not establish absolute accuracy.

## Recording checks

- All ten minutes contain 300 readings each. Successive receipt times were 196.1–203.8 ms apart, consistent with 5 Hz. The timestamps describe when the PC received the lines.
- All 3,000 logged rows report filtered mode. No rows were removed. The planned setup was stationary with USB power, both servos disconnected and one zero. The CSV cannot verify physical conditions.
- The average acceleration magnitude was 0.99692 g. One reading dipped to 0.90 g at 509.8346 s, between readings of 0.99 g and 1.00 g. The dip was outside both endpoint windows. Its cause and any effect on later readings are unknown.
- Roll varied in both directions. Its mean fell from +0.0125° in minute 7 to +0.0021° in minute 8 before rising again. A constant rate would miss that pattern.

![All 3,000 measurements with 10-second angle means and the acceleration dip marked](plots/full_recording.png)

## Decision and next test

Keep the current filter settings as the baseline. A single trial cannot separate sensor drift, small movements of the mount and other disturbances. Repeat under the same conditions if the size or direction of the change matters. Note any contact with the desk or USB cable. For Experiment 003, compare the measured angles with an independent known tilt to evaluate accuracy separately.

## Reproduce the results

The [original recording](data/raw/TVC_002_drift_10min_2026-12-20T08-49-50-829Z.csv) and [logger](logger/TVC_Experiment_002.html) are included unchanged. With Python 3.10 or later, run the commands below from the extracted folder.

```powershell
py -m pip install -r requirements.txt
py analysis/analyze.py
```

The [analysis script](analysis/analyze.py) rebuilds both figures, the [angle summary](data/processed/angle_summary.csv), [recording checks](data/processed/recording_checks.csv), [minute statistics](data/processed/minute_stats.csv) and [10-second statistics](data/processed/ten_second_stats.csv). The written findings refer to this specific run.
