# Experiment 003 • Four-direction wedge test

20 December 2026 · ESP32-S3 · MPU6050 · 100 Hz · Complementary filter α = 0.98

**Objective** — Check the indicated tilt of the upright electronics case on a nominal 5° printed wedge and measure the change when the case returns to the desk.

**Outcome** — The four directions averaged **5.070°**. Their mean absolute difference from the design angle was **0.117° (2.34%)**. The final flat position differed from the original by **0.393°**. Repeat the left placement before changing any calibration settings.

![Four measured angles with changes on the pitch and roll axes](plots/wedge_tilt.png)

## Measurements

Pitch and roll changes are relative to the first flat hold. The total tilt combines both axes. Each row summarizes 1,000 consecutive readings over a 10 s recording window.

| Position | Pitch change | Roll change | Tilt from first flat | Difference from 5° | Relative difference |
|---|---:|---:|---:|---:|---:|
| Flat before | 0° | 0° | 0° | — | — |
| Left | −5.243° | +0.706° | 5.291° | +0.291° | +5.81% |
| Right | +5.084° | +0.020° | 5.084° | +0.084° | +1.68% |
| Away | −0.452° | −4.892° | 4.913° | −0.087° | −1.75% |
| Toward you | −0.089° | +4.993° | 4.994° | −0.006° | −0.13% |
| Flat after | −0.174° | +0.352° | 0.393° | — | — |

The **mean signed difference** was +0.070°. Readings above and below 5° partly cancel in this value. The **mean absolute difference** of 0.117° counts each deviation by its size. Dividing by 5° and multiplying by 100 gives 2.34%. Both averages use only the four wedge placements and the unrounded readings.

## What the data show

- Left and right primarily changed the logged pitch channel. Away and toward primarily changed roll. The mapping applies to this case orientation.
- The left hold included a +0.706° change in roll alongside the −5.243° pitch change. The right hold showed only +0.020° of roll change. This makes the left setup a useful repeat test. A small rotation of the case relative to the wedge can change the split between axes. It cannot by itself explain the entire difference in total tilt.
- The final change on the desk exceeded the largest wedge deviation. An additional calculation using the raw accelerometer vectors gave 0.388° for the return and matched each filtered wedge tilt within 0.003°. Both calculations use the same sensor.
- The actual slope of the printed wedge was not independently measured. The data describe agreement with the design value across four placements. Sensor error, case seating, cable pull and the printed slope remain possible contributors. The case IMU measures the case orientation. The inner gimbal angle was outside this test.

## Stability during each hold

![Pitch and roll variation about each individual hold mean](plots/wedge_holds.png)

During wedge holds, the pitch sample standard deviation ranged from 0.016° to 0.025° and roll from 0.024° to 0.030°. Small variation within a hold can coexist with a larger difference after lifting and replacing the case. Each direction was placed once. A thousand samples at one position still represent one placement.

## Method and checks

1. Start with the electronics case upright on a bare desk and keep the same zero. Use USB power with the servos and battery disconnected.
2. Record the flat baseline. Turn the wedge left, right, away and toward the operator in sequence while keeping the case facing forward. Seat the lower ring against both stops. Remove the wedge and finish flat.
3. The logger allows 5 s for settling before each 10 s recording. Each position is identified by the logger prompt. The CSV cannot verify the physical placement.
4. Convert each hold's mean pitch and roll into a unit gravity direction. The angle between this direction and the initial flat direction gives the reported tilt. For small angles, the square root of the sum of squared pitch and roll changes gives a close estimate.
5. All 6,000 rows were present. Each hold contained 999 successive 10,000 µs intervals with consecutive sample numbers. The intervals between holds include positioning time and were excluded. All recorded samples used gravity correction. The initial zero and transitions were outside the exported windows.

## Next check

Run the same six-position sequence twice more for three total trials. Save a separate CSV for each run. Mark the case facing direction and footprint, keep USB slack, and make sure the bottom ring sits flush without rocking. Use one zero per run. Compare left tilt and the return to flat across runs. A repeatable left offset would justify measuring the wedge slope and inspecting alignment. Wide variation between placements would make seating the first thing to address.

## Reproduce

The [original CSV](data/raw/TVC_003_2026-12-20T19-57-13-957Z.csv), [Python analysis](analysis/analyze.py), [hold statistics](data/processed/holds.csv) and [summary](data/processed/summary.csv) are included. The [v2 wedge logger](logger/TVC_003_Wedge_v2.html) is included for future six-position runs. The export does not identify the logger revision. Use the same Experiment 006 F6 sketch for that logger.

From this folder on Windows with Python 3.10 or later, run the following to regenerate the tables and plots.

```powershell
py -m pip install -r requirements.txt
py analysis/analyze.py
```
