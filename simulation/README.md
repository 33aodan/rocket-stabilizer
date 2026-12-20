# V6.1 · Leveling lab

Open **Leveling_Lab.html** in your browser. Everything runs locally. The simulation requires no USB connection or Arduino upload.

## First run

1. Leave pitch at 5° and roll at 0°. Click **Off**. The amber frame tips and the green platform moves with it.
2. Click **P**. Watch the platform return partway. The final angle is about 1.67°.
3. Change Kp from 2 to 4. Look for a smaller final tilt and larger oscillations around the final value. The preset table keeps the original P row and adds your adjustment as Custom.
4. Choose **PD**. Compare the first peak with P at the original gain. Does the final angle change?
5. Choose **PID**. Turn Ki down to zero and back to 6 to isolate the effect of integral action.
6. Move the roll slider to −5° to see both axes together. The graph shows the selected axis. Export run saves one CSV with both axes, including gains and clipping flags.

![Comparison plot](leveling_response.png)

## Why proportional control leaves a tilt

The model treats the sensor as attached to the moving platform. At each sample the platform angle equals the frame angle plus the relative joint angle. Error equals the desired level angle (0°) minus the measured platform angle.

A proportional controller requests Kp times this error. At rest, when the joint can reach the requested position without clipping, its angle equals the command. Substituting gives platform angle = frame angle / (1 + Kp). At 5° and Kp = 2, a 1.67° platform angle creates the −3.33° joint correction required to stay there. With the platform exactly level, proportional control alone would request zero correction.

D reacts to angular speed, which disappears at rest. I stores accumulated error, which can continue to command the required joint offset when the platform reaches level. These conclusions depend on the model's commanded-position joint and the lack of a separate frame-angle compensation term.

## Scope

The 100 Hz rate and nominal 5° example come from the bench project. The response data here are synthetic. The model assumes independent small-angle pitch and roll, an ideal platform sensor, and a damped second-order joint per axis. Its acceleration is ω² times the difference between commanded and current joint angles minus 2ζω times joint speed. The assumed natural frequency ω is 15 rad/s, the damping ratio ζ is 0.45 and the joint command is limited to ±15°. A 2 ms integration step runs five times per 10 ms controller update. The integral pauses when it would drive a saturated request farther out of range.

There is no simulated backlash, cable load, IMU filtering or communication delay. The position limits and gains are model inputs. They have no calibration to a physical mechanism.

## Reading the metrics

The frame tips over 0.35–0.50 s and stays tilted. Peak tilt is the largest absolute angle during the run. Overshoot is the largest angle past zero opposite the imposed tilt after 0.50 s. An oscillating platform may never cross zero. Settling time starts at 0.50 s and ends when the response enters and stays inside ±0.25° until the end of the 5 s run. At least 0.5 s of observations in the band must remain. A dash indicates that this requirement was unmet. Final angles are displayed to two decimal places.

## Python

Open a terminal in this folder on Windows. The calculation uses Python 3.10 or newer and its standard library. The optional plot requires Matplotlib.

```powershell
py leveling.py
py -m pip install matplotlib
py plot_response.py
```

The first command regenerates **comparison.csv** for four presets on both axes. Edit the pitch and roll examples near the bottom of **leveling.py** to try other inputs. The plotting script uses its own 5° example. The browser implements the same equations independently. Changing the Python source leaves the HTML unchanged.
