# Experiment 004A · Electronics case seating repeatability

**20 December 2026 · ESP32-S3 and MPU6050 · Bench measurements**

**Question.** How close does the case come to its original tilt after each lift and replacement on the same surface?

**Finding.** Across five reseats, the mean angular difference from the baseline was **0.128°** and the median was **0.090°**. Reseat 2 had the largest difference at **0.250°**. Roll accounted for most of that change. Reseats 2 and 4 were the furthest apart, with **0.340°** between them. This describes the combined behavior of the case, desk, cable and sensor. The IMU on the case cannot measure how accurately the inner gimbal returns to center.

![Changes in pitch and roll from the original placement, with within-hold spread](plots/reseat_comparison.png)

## Procedure and recording quality

The planned procedure was to leave the servos disconnected, keep the USB connection and initial calibration, and mark the case footprint and facing direction. After the baseline, the operator lifted and replaced the case five times, allowing five seconds to settle before each recording. The CSV records the holds only. The setup and events between them cannot be verified from the file.

All six holds contain 50 filtered reports over a 10-second window. The logger received successive reports 199.3–200.9 ms apart within the holds. No samples were excluded. The original baseline averaged +0.0064° pitch and +0.0104° roll.

| Placement | Mean pitch | Mean roll | Pitch change | Roll change | Total tilt change |
|---|---:|---:|---:|---:|---:|
| Baseline | +0.0064° | +0.0104° | 0° | 0° | 0° |
| Reseat 1 | +0.0064° | −0.1944° | 0.0000° | −0.2048° | 0.2048° |
| Reseat 2 | −0.0324° | −0.2368° | −0.0388° | −0.2472° | 0.2502° |
| Reseat 3 | +0.0078° | +0.0556° | +0.0014° | +0.0452° | 0.0452° |
| Reseat 4 | +0.0338° | +0.0964° | +0.0274° | +0.0860° | 0.0903° |
| Reseat 5 | +0.0328° | −0.0296° | +0.0264° | −0.0400° | 0.0479° |

Each signed change is the hold mean minus the baseline mean. Total tilt change is the angle between the gravity directions represented by the two mean orientations. For small tilts near zero, a close approximation for Reseat 2 is √(0.0388² + 0.2472²) ≈ 0.2502°. This measures tilt only. Rotation about the vertical axis is outside this test. The extra decimal places show differences between averages of readings logged at 0.01° resolution.

## What changed between placements?

The plot below separates holds because the logger did not record the lift and replacement. The two negative roll offsets persisted throughout the first two reseats. Later holds returned closer to the baseline.

![Individual pitch and roll readings for the six holds](plots/hold_traces.png)

| Axis | Standard deviation of the five reseat means | Pooled standard deviation within those holds |
|---|---:|---:|
| Pitch | 0.0269° | 0.0232° |
| Roll | 0.1484° | 0.0301° |

The first column describes how much the five placement averages differed from each other. The second describes variation in individual readings while the case sat still, using the square root of the average sample variance across the five equally sized holds. These statistics describe different sources of variation and are not confidence intervals. The first graph's bars show each hold's individual sample standard deviation.

## Decision and next test

Keep the filter settings unchanged. Check cable loading first. Repeat 004A with the same surface, orientation marks, settling time and lift procedure. Anchor the USB lead to the desk with a loose loop so the cable does not pull on the case. Compare the spread of the five mean roll readings against 0.1484°. A decrease would warrant a repeat to see if the improvement persists. If the spread remains large, check the lower ring for rocking and the breadboard for movement separately.

For the 5° wedge check, record a flat reading before and after, keep the case facing the same way and rotate only the wedge. Report the return-to-flat change alongside the nominal angle comparison. This run alone cannot establish a tolerance or determine absolute angle accuracy.

## Reproduce the analysis

The folder includes the [original CSV](data/raw/TVC_004A_2026-12-20T09-17-20-003Z.csv), [bench logger](logger/TVC_Bench_Tests.html), [Python analysis](analysis/analyze.py), [hold statistics](data/processed/hold_summary.csv) and [all pairwise differences](data/processed/pairwise_tilt.csv).

From this extracted directory on Windows with Python 3.10 or later, run the following commands to rebuild the graphs and summary files.

```powershell
py -m pip install -r requirements.txt
py analysis/analyze.py
```

Keep repeat runs in separate folders. The script validates this exact six-hold recording, and the written findings refer to this recording only.
