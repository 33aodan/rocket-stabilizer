# Engineering log • December closeout

The [September and October entries](early-log.md) cover the original setup and assembly. This log records what changed afterward. Experiment numbers describe topics and differ from the version numbers.

## V0–V4 • September and October 2026

I set up an ESP32-S3, detected the MPU6050 at 0x68, and converted accelerometer and gyro readings to physical units. I estimated gyro bias with 500 stationary samples and combined gyro and gravity estimates with a complementary filter. After testing two servo channels, I installed the servos and linkages in the BPS.space mount. I observed motion in both directions. No independent shaft angle measurement was recorded.

## V5 • December 2026

I installed the electronics above the gimbal in a separate case. The original base exceeded my printer's build area, so the base revision retained the post spacing and flattened the sides. With the board upright, its sensor axes differed from the original horizontal setup. The later software used the initial gravity direction to define a local level reference.

After moving to a new PC I saw intermittent missing-IMU messages and a serial session that showed only the ESP-ROM startup banner. A complete 6,000-sample wedge file later confirmed data collection resumed. I did not isolate which change restored it.

## What changed my interpretation

The second tilt trial ended 2.646° below its initial roll. I suspected I had set the case down at a different angle. With the case left alone for the same recording period, roll changed by only +0.012°. The accelerometer alone showed nearly the same offset as the filtered readings in the tilt trial. This made placement or internal movement a better explanation than a particular filter setting. I kept α = 0.98 for the wedge comparison.

I placed the case on a printed 5° wedge in four orientations. The largest deviation was 0.291° in the left position. After I removed the wedge the case was 0.393° from the original flat position. This showed why the test needed a final flat measurement. The printed slope was not independently measured, and each direction had a single placement.

## V6 • Simulation

The sensor on the case could not measure whether the inner mechanism reached its requested angle. I explored a different setup in software, with a virtual sensor on a moving platform. Higher proportional gain reduced residual tilt while producing more oscillation. Derivative feedback damped that motion. Integral feedback brought the residual closer to zero and introduced some overshoot in one trial.

At a 5° frame disturbance the selected simulated controller entered and stayed in a ±0.25° band 0.49 s after the frame stopped moving. Increasing the simulated disturbance to 10° extended that time to 1.04 s and the command clipped for three samples. The [gain study](../simulation/gain_study.csv) records each trial. The original simulator presets use different gains. The [model notes](../simulation/README.md) spell out the assumptions.

## V7 • Closeout

I chose to reuse the ESP32-S3 for another project. The archive preserves the recordings, the acquisition code available at closeout, the fixture design revisions, and a simulation that runs without the board. I left the mechanical return-to-center experiment (004B), repeated wedge placements, and physical closed-loop verification open. There is no rating for loaded operation, no measured travel envelope and no flight test.

If I revisit the bench, I would mark the case orientation and measure the printed slope before repeating the four placements. An independent view of the moving platform would let me compare commanded and actual motion.
