# Experiment 006 · Complementary filter sensitivity

**20 December 2026 · ESP32-S3 and MPU6050 · 100 Hz · One shared sensor stream**

**Decision.** Keep α = 0.98 as the working baseline. In this trial, 0.99 gave the smallest stationary spread. The reduction in roll standard deviation from 0.98 to 0.99 was only 0.0010° (about 1%). The hand motion did not establish which setting tracks the true angle most accurately.

## What changed as α increased?

Every 10 ms the logger predicts the angle from the previous estimate and the gyro rate. It then corrects that prediction toward the accelerometer angle.

    prediction = previous angle + corrected gyro rate × elapsed time
    estimate   = α × prediction + (1 − α) × accelerometer angle

For example, 0.98 corrects 2% of the difference on each accepted sample. At 0.99, the correction drops to 1%. If both inputs were otherwise ideal and only an initial angle error remained, the error would halve in about 0.34 s and 0.69 s respectively at 100 Hz. These are calculated correction times from ln(0.5) / ln(α) × 0.01 s. The gyro still tracks rotation on every sample. The calculation does not measure motion latency.

## Stationary variation

The stationary window contains 3,000 readings from 9.99 to 39.98 seconds. SD is the sample standard deviation. The last two columns compare the final five seconds of the entire recording with this stationary mean.

| α | Pitch SD | Roll SD | Pitch change | Roll change |
|---:|---:|---:|---:|---:|
| 0.90 | 0.0590° | 0.1319° | −0.1759° | −1.0412° |
| 0.95 | 0.0415° | 0.1048° | −0.1763° | −1.0410° |
| 0.98 | 0.0306° | 0.0925° | −0.1771° | −1.0443° |
| 0.99 | 0.0285° | 0.0915° | −0.1864° | −1.0600° |

![Pitch and roll during the scheduled stationary interval](plots/filter_stationary.png)

At 0.98, mean roll increased from +0.1960° in the first five seconds of the stationary window to +0.4027° in the last five. The SD includes that movement in the baseline. The cause is unknown. Removing a fitted straight line from each trace as a sensitivity check leaves roll SDs of 0.1117°, 0.0772°, 0.0567° and 0.0508°, respectively. These still include short disturbances. No rows were removed.

## Movement and return

![Roll throughout the hand tilt, with detail during the fast return](plots/filter_return.png)

The intended tilt was 5–10°. The α = 0.98 estimate reached −52.17° at 54.41 s. The guide labeled 49.99–54.98 s as the return, but the main return motion occurred around 55.4–56.4 s, after the rest cue appeared. The time axis above starts with calibration. The logger's live chart starts about 10 seconds later.

At 56.19 s the roll estimates were +1.269°, −2.098°, −4.626° and −5.715°, in order of increasing α. The 6.984° difference between the extremes measures disagreement. There was no independent reference to identify the true angle. Acceleration magnitude at that instant was 0.841 g, inside the 0.7–1.3 g gate. The accelerometer angle was +14.286°, pulling the lower-α estimates further toward positive roll. A magnitude inside that range can still include motion.

The accelerometer-only roll angle also changed by −1.039° between the stationary window and final five seconds. All four filters showed a similar shift. Check the seating, cable tension and zero before changing the coefficient to address it. This comparison alone cannot isolate what moved or why. Large, coupled rotations can also exceed the assumptions of the simple two-axis gyro model.

## Data checks and reproduction

- The device recorded 6,499 consecutive packets, including 500 zeroing samples and 499 settling samples. All 6,498 successive intervals were 10,000 µs. The calibration rows intentionally have empty filter outputs.
- The analysis independently computes the initial tilt reference and gyro bias from raw counts and replays all four filters over 5,999 updates. The maximum difference from the stored angles was under 0.000000051°, consistent with CSV rounding. This checks computation, not absolute accuracy.
- Only three samples fell outside the gravity gate, at 55.63, 55.98 and 56.06 seconds. All four filters used the gyro prediction alone on those samples.
- Keep the original [data](data/raw/TVC_006_2026-12-20T09-39-55-062Z.csv) and [logger](logger/TVC_Filter_006.html) together. The [Python script](analysis/analyze.py) regenerates the figures, [filter metrics](data/processed/filter_metrics.csv), [peak differences](data/processed/disagreement.csv) and [phase checks](data/processed/phases.csv). It validates the timing and counts of this specific recording.

From the extracted folder on Windows, use Python 3.10 or later.

```powershell
py -m pip install -r requirements.txt
py analysis/analyze.py
```

## Next run

Repeat with the same Experiment 006 sketch and logger. Keep the case untouched through the still cue. Use the 5° wedge as a physical stop during the tilt and hold if available. Start returning at the return prompt and finish by the rest prompt. Keep USB slack and match the footprint and facing marks. Record the measured wedge angle separately if available. Static checks can establish agreement at known positions. A time-synchronized angle reference is needed to measure true dynamic lag.
