# TVC V5.2 · Stationary IMU baseline

**Experiment 001 · 20 December 2026 · ESP32-S3 and MPU6050**

**Question** — How much do the filtered pitch and roll readings vary when the assembled bench prototype sits still? Does the average stay close to the same zero across recordings?

**Finding** — Pitch averaged within 0.004° of the chosen zero in all three trials. Roll had a similar spread each minute, but its average shifted down by 0.0749° from Trial 1 to Trial 2. Trials 2 and 3 differed by only 0.0026° in mean roll. Keep all three runs in the baseline.

![Pitch and roll means with one sample standard deviation on each side](plots/trial_comparison.png)

## Procedure and assumptions

1. The planned setup was an upright, stationary frame with the ESP32 powered over USB and both servos disconnected. The logger cannot verify the physical setup or whether anyone touched the frame or recalibrated it between runs.
2. The ESP32 estimated pitch and roll relative to its startup pose with a complementary filter. The PC captured three separate 60-second windows of the serial stream.
3. I ordered the recordings by timestamp, checked their timing and filter modes, then calculated statistics separately for each window. I kept every sample and left the angles relative to the original recorded zero. Subtracting each run’s mean would hide the shift in roll.

## Measurements

All angle values below are in degrees. SD is the sample standard deviation, which measures how tightly the readings cluster around their mean. Peak-to-peak is the maximum minus the minimum.

| Trial | Axis | Mean | SD | Minimum | Maximum | Peak-to-peak | End shift |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Pitch | +0.0006 | 0.0186 | −0.04 | +0.06 | 0.10 | +0.0136 |
| 2 | Pitch | +0.0030 | 0.0198 | −0.05 | +0.06 | 0.11 | +0.0116 |
| 3 | Pitch | +0.0031 | 0.0227 | −0.06 | +0.06 | 0.12 | +0.0124 |
| 1 | Roll | +0.0440 | 0.0274 | −0.03 | +0.12 | 0.15 | +0.0244 |
| 2 | Roll | −0.0309 | 0.0300 | −0.10 | +0.05 | 0.15 | −0.0048 |
| 3 | Roll | −0.0335 | 0.0290 | −0.10 | +0.05 | 0.15 | +0.0104 |

**End shift** compares the average over the last five seconds with the average over the first five seconds. For example, Trial 1 roll went from +0.0304° to +0.0548°, a change of +0.0244°. This comparison alone cannot establish a long-term drift rate. The logger reports angles in 0.01° steps. The extra decimal places help compare averages and do not imply greater sensor accuracy.

![All 900 filtered pitch and roll pairs on shared scales, separated by trial](plots/stationary_traces.png)

## Data quality and interpretation

- Each window contained 300 readings at about 5 Hz. Within each recording, PC receipt intervals ranged from 196.4 to 203.8 ms across the dataset. All 900 rows reported filtered mode. This describes the serial log. The filter updates more frequently than the logger receives data.
- The interval between the last sample of Trial 1 and the first sample of Trial 2 was 224.884 seconds. The corresponding interval before Trial 3 was 4.800 seconds. No measurements show when or why the roll reading shifted.
- Mean acceleration magnitude was 0.9971 g, 0.9973 g and 0.9971 g in chronological order. The pitch command stayed at 1500 µs. Roll commands spanned 1499–1501 µs. These are software commands. Actual shaft positions were not measured.
- The results describe short-term variation relative to the chosen zero. Absolute angle accuracy would require an independent reference. This experiment also leaves mechanical repeatability and closed-loop performance untested.

## Next test

For a cleaner comparison, collect three more 60-second recordings back to back with the same zero. Keep the USB connection open, leave the frame untouched and note any resets, bumps or cable movement. Compare the range of the three roll means with the current 0.0775° range. Keep the next experiment in a separate folder so these results remain reproducible.

## Files and reproduction

- [Original recordings](data/raw/) contain the three CSVs exported by the logger.
- [Angle statistics](data/processed/angle_summary.csv) include first and last five-second averages and command ranges.
- [Recording checks](data/processed/recording_checks.csv) map each trial to the original filename, timestamps and sampling intervals.
- [Analysis script](analysis/analyze.py) rebuilds both summary tables and both graphs. This README records the conclusions for the original three runs.

From the extracted folder on Windows with Python 3.10 or later, run the following commands.

```powershell
py -m pip install -r requirements.txt
py analysis/analyze.py
```
