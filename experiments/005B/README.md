# Experiment 005B · Checking the 461 ms sampling gap

**20 December 2026 · ESP32-S3 and MPU6050 · 10 ms target interval**

**Question.** Does the unusually long interval from Experiment 005A recur during continuous operation or after a reset?

**Finding.** The 461.011 ms gap did not recur in 8,000 additional measured intervals. The largest new interval was 10.474 ms. One reset cannot establish the cause of the earlier event.

## Test and interpretation

Each timing report summarizes 1,000 intervals. The planned run used the same timing sketch with the servos disconnected and Serial Monitor open. The first six reports are treated as continuous operation and the final two as the first reports after pressing RST, based on the requested procedure. The pasted lines contain no reset marker. The firmware resets its sampling timestamp after calibration, so this test excludes the time spent rebooting and calibrating.

| Recording | Intervals | Largest interval | Excess over 10 ms |
|---|---:|---:|---:|
| 005A, original run | 6,000 | 461.011 ms | 451.011 ms |
| 005B, reports 1–6 | 6,000 | 10.000 ms | 0 µs |
| 005B, report 7 | 1,000 | 10.474 ms | 474 µs |
| 005B, report 8 | 1,000 | 10.000 ms | 0 µs |

All eight new reports display 100.00 Hz. The averages hide small variations. For example, if 999 intervals were exactly 10 ms and one were 10.474 ms, the mean would be 10.000474 ms. The sketch would display 10.000 ms and 100.00 Hz. This example illustrates rounding. The summaries do not give the individual durations.

The read and filter took approximately 1.646 ms combined on average, or 16.46% of the nominal period. These timings describe software work and sampling intervals. They do not establish total CPU utilization or physical actuator latency.

## Decision

Retain the current sampling period and filter settings. Keep the original event open in the log. If it recurs, record the interval index, elapsed time and nearby startup, reconnection or serial messages. A reset marker in the next recording would make the boundary unambiguous.


## Reproduction

The [original reports](data/raw/005A.txt), [follow-up reports](data/raw/005B.txt) and [comparison table](data/processed/timing_comparison.csv) are included. Run `py analysis/compare.py` from this extracted directory with Python 3 on Windows to regenerate the table and calculations. The [analysis](analysis/compare.py) uses only the standard library.
