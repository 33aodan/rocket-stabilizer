# Experiment 006B • Does the IMU return to its starting angle?

20 December 2026 • ESP32-S3 and MPU6050 • Stationary and hand-tilt tests at 100 Hz

**Decision** — Keep α = 0.98 for the next check. Roll was steadier during the initial still period in 006B, yet it ended 2.646° below its starting mean. Changing α across the four settings changed that result by less than 0.007°. Test whether the offset appears when the case stays untouched.

## What the repeat showed

The goal was a smaller hand tilt, around 5–10°, with the case standing on its own during the still period. During 006A the operator had a hand on the back of the case. The recordings contain no hand-contact or independent angle measurement.

| Measurement at α = 0.98 | 006A | 006B |
|---|---:|---:|
| Stationary pitch standard deviation | 0.0306° | 0.0216° |
| Stationary roll standard deviation | 0.0925° | 0.0250° |
| Mean roll during the hold cue | −49.10° | −9.60° |
| Most negative roll | −52.17° | −10.50° |
| Mean roll during the still cue | +0.291° | +0.047° |
| Mean roll over the final 5 s | −0.753° | −2.599° |
| Final mean minus still mean | −1.044° | −2.646° |

Roll standard deviation fell by 73% between runs. This measures how tightly the readings clustered. The return shift measures whether they clustered around the same angle after the tilt. Both hand motion and initial placement could differ between runs.

![Roll through the repeat tilt and unzeroed accelerometer readings for both runs](plots/roll_comparison.png)

The right panel uses the accelerometer in its own coordinate system. For each window, calculate atan2(mean Y, mean Z) in degrees before applying the startup reference. The board sits nearly vertical, so a value near 97° can correspond to an upright case. The lines connect two window averages. The intervening trajectory appears only in the left panel.

The 006B sensor started near 99.62° and ended near 96.97°, within 0.04° of the 006A starting value of 96.94°. Check how the case sits before zeroing. This observation alone cannot tell whether the case, breadboard or IMU shifted, whether the cable pulled, or how much sensor error contributed.

## How the filters compare

Every 10 ms the filter adds the gyro's estimated rotation to the previous angle. When measured acceleration magnitude is between 0.7 g and 1.3 g, it corrects a fraction (1 − α) of the difference toward the accelerometer angle. Each setting receives the same samples within a run. At α = 0.98 the correction is 2% per accepted sample.

| α in 006B | Pitch SD | Roll SD | Pitch shift | Roll shift |
|---:|---:|---:|---:|---:|
| 0.90 | 0.0448° | 0.0644° | −0.1701° | −2.6395° |
| 0.95 | 0.0315° | 0.0425° | −0.1703° | −2.6410° |
| 0.98 | 0.0216° | 0.0250° | −0.1698° | −2.6456° |
| 0.99 | 0.0180° | 0.0172° | −0.1686° | −2.6465° |

![Stationary pitch and roll standard deviations by filter setting](plots/stationary_spread.png)

The 0.99 setting gave the smallest stationary spread. During motion, the largest difference among the four roll estimates was 0.813° in 006B and 6.984° in 006A. The motions differed considerably. An external reference would be needed to establish which filter tracked the true angle most accurately.

## Checks on the result

- Each file contains 6,499 consecutive samples. All 6,498 timestamp differences were 10,000 µs. The first 500 samples set the reference and gyro bias. Their angle fields are intentionally blank. A further 499 samples allow settling.
- SD is the sample standard deviation during the 3,000 readings at 9.99–39.98 s. Shift equals the mean of the final 500 readings at 59.99–64.98 s minus that still mean. All times include calibration.
- The accelerometer angle alone in the calibrated frame changed by −2.642° in 006B over those windows. Summing corrected gyro roll rate times elapsed seconds across the tilt, hold and return cues (39.99–54.98 s) gave −2.643°. These different calculations support a real orientation change. Both use the same IMU and startup reference.
- The gyro sum is a small-angle check over the scheduled motion only. In 006A the major return movement came after 54.98 s, so its −48.99° motion sum omits most of that return.
- Replaying the filters from raw counts reproduced all stored angles within 0.000000051°, consistent with rounding. Gravity correction was skipped for three samples in 006A and zero in 006B.

## Next check • 006C

1. Use the same Experiment 006 sketch and [logger](logger/TVC_Filter_006.html). Leave the servos disconnected for this sensor test. Mark the base position and leave slack in the USB cable.
2. Click **Start test**. Leave the case untouched for the full 65 seconds, including all movement prompts.
3. Click **Download CSV**. The little-motion warning is expected. Keep the original export and label the run 006C in your notes.
4. Compare the same two windows. A much smaller shift would point toward handling or placement. A similar shift while untouched would warrant checking the mounting and sensor settling before another tilt.

## Reproduce the comparison

Extract the ZIP and open a terminal inside the extracted experiment folder. On Windows with Python 3.10 or newer, run these commands.

```powershell
py -m pip install -r requirements.txt
py analysis/compare.py
```

The [analysis](analysis/compare.py) expects exactly the two original [CSV files](data/raw/) and validates their timing and phase lengths. Keep additional runs in a separate folder. It regenerates both plots, the [filter metrics](data/processed/metrics.csv), [recording checks](data/processed/checks.csv) and [sensor-frame averages](data/processed/reference.csv).
