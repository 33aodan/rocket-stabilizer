# Two-axis gimbal bench and leveling simulation

**ESP32-S3 · MPU6050 · Arduino C++ · Python · 3D printing**  
Independent engineering project, September–December 2026

I built a tabletop gimbal to explore how an orientation estimate becomes a servo command. The most revealing result came after I stopped moving it. A hand tilt left a 2.646° roll offset. When I repeated the recording without touching the case, the offset fell to 0.012°. That comparison led me to check the physical placement before adjusting the filter.

[One-page project brief](docs/TVC_Portfolio.pdf) · [Engineering log](docs/engineering-log.md) · [Hardware and wiring](hardware/README.md) · [Simulation](simulation/README.md)

<img src="hardware/cage/Bench_Cage.png" width="490" alt="CAD rendering of the tabletop stand and two round electronics case options">

*CAD view of the bench assembly. The Slim case is seated on its deck. The Roomy case is raised to show how the parts fit. The original round base was revised for an A1 Mini.*

## What I built and measured

The bench uses a BPS.space R2-74 gimbal with two SG90-style servos. I mounted the electronics in a separate case, logged the case orientation, and compared filtered readings against a printed tilt fixture. The physical prototype demonstrated two-axis movement. The IMU was attached to the case, so it could not directly verify the inner gimbal angle. Closed-loop leveling was studied in software.

![Tilt from the flat baseline and the change on each axis](experiments/003/plots/wedge_tilt.png)

Four placements on a nominal 5° wedge produced a **5.070° mean tilt** and **0.117° mean absolute deviation**. The final flat position was 0.393° from the first. Only one placement per direction was recorded. The printed slope and its seating both contribute uncertainty.

| Bench record | Key observation |
|---|---|
| [001 · Stationary variation](experiments/001/) | Three 60 s windows. Pitch standard deviation ranged from 0.019° to 0.023°. |
| [002 · Ten-minute change](experiments/002/) | The final minute averaged 0.038° higher in roll than the first. |
| [003 · Wedge comparison](experiments/003/) | Six holds of 1,000 readings each at 100 Hz. |
| [004A · Case reseating](experiments/004A/) | Five reseats differed from the baseline by 0.128° on average. |
| [005A · Loop timing](experiments/005A/) and [005B · Follow-up](experiments/005B/) | One 461.011 ms interval appeared in the first test. The longest of 8,000 follow-up intervals was 10.474 ms. |
| [006A · Filter settings](experiments/006A/), [006B · Smaller tilt](experiments/006B/) and [006C · No motion](experiments/006C/) | Four settings gave closely matching return offsets. The no-motion trial helped isolate the effect of handling. |

The 006 folders preserve self-contained comparisons, so later folders repeat earlier raw files. There are nine unique sensor CSVs plus two sets of serial timing reports. Earlier stationary logs have fewer reports per second than the 100 Hz raw stream.

## Reproduce the work without the ESP32

**Interactive simulation.** Download or extract the repository, then open [Leveling_Lab.html](simulation/Leveling_Lab.html) in a desktop browser. Choose PID, set Kp = 8, Ki = 12 and Kd = 0.12, then replay the 5° pitch example. The simulated platform settles within ±0.25° in 0.49 s after the frame finishes tilting. The [gain study](simulation/gain_study.csv) includes this custom setting and three other disturbance sizes. These values describe a simplified model with an ideal moving-platform sensor.

**Python.** From the repository root on Windows, run these commands with Python 3.10 or later. On macOS or Linux, replace `py` with `python3`.

```powershell
py -m pip install -r requirements.txt
py reproduce.py
```

This rebuilds the processed results, figures and model comparisons. It leaves raw measurements intact. The CAD generators are separate. The individual experiment notes preserve the decisions and possible follow-ups at the time of each run.

## Source map

- [F6 Arduino source](firmware/F6.md) streamed raw counts for the [wedge logger](experiments/003/logger/TVC_003_Wedge_v2.html) and [filter logger](experiments/006C/logger/TVC_Filter_006.html). The [earlier continuous sketch](firmware/continuous.md) used a different serial format and activated servo outputs. Both are archived as copyable text. The timing experiment preserves serial summaries and analysis. Its exact instrumented sketch was unavailable.
- [Case and cage CAD](hardware/cage/), [A1 Mini revision](hardware/a1-mini/), [cradle](hardware/cradle/) and [wedge](hardware/wedge/) document the printed fixtures. The original gimbal design is credited to BPS.space. Its third-party source archive is excluded.
- [Early log](docs/early-log.md), [closeout](docs/engineering-log.md) and [portfolio copy](docs/portfolio.md) trace the project from bring-up to the decision to reuse the board.

**Scope at closeout.** The project ended at the bench and simulation stages. Physical gimbal return repeatability, loaded travel limits, and closed-loop hardware stabilization remain unverified.
