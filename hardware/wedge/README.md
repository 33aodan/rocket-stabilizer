> Original fixture instructions. For the recorded Experiment 003 use the [F6 sketch](../../firmware/F6.md) and [v2 wedge logger](../../experiments/003/logger/TVC_003_Wedge_v2.html). The earlier continuous angle logger below applies to 004A.

# Experiment 003 and 004A · Case tilt and seating

The 5° wedge holds the separate upright electronics case. The two short stops fit the lower end ring of both Rev B cases (72.8 mm Slim and 100 mm Roomy). The arrow points downhill. The cage and the gimbal stay on the flat desk.

![Print orientation and Roomy case seating](Wedge_placement.jpg)

## Print one wedge

Open IMU_Wedge_5deg.stl in Bambu Studio. Check 110 × 108 × 12.81 mm at 100% scale with the large flat face on the bed. The two stops point up. Suggested PLA starting profile for a 0.4 mm nozzle is 0.16 mm layers, 3 walls, 4 top and bottom layers, 15% infill and no supports. Check the slice preview for a flat base and two complete stops. If available, use a finer layer height on the slope. Let it cool on the plate, then check for rocking, curl and high spots. No brim should be needed on a clean bed.

The STL has been checked for closed, paired edges and correct dimensions. In the CAD model each case rests on the sloping surface against both stops without interference. Physical fit and angle still need checking. The STEP file is for editing. Rebuilding with Python and CadQuery 2.7 replaces the exports in the script folder.

## Preparation for either test

1. Disconnect USB, battery and both servo plugs before removing the case. Support both ends and the panels. Lift the case out of the top recess without tugging the wires. Do not use loose parts that can come apart. Secure the breadboard and rings first, keeping the underside flat. Leave the base, cradle and gimbal where they are.
2. Keep the printer on a separate surface to prevent vibration. Put the case upright on a clean, flat desk with cable slack. If anything protrudes below the lower ring or the case does not stand securely, resolve that before testing.
3. Use USB only with the existing continuous sketch. Close Arduino Serial Monitor, Serial Plotter and other loggers. Download the [original bench logger](../../experiments/004A/logger/TVC_Bench_Tests.html) and open it locally in desktop Chrome or Edge. Choose the test and connect the ESP32. Let it finish zeroing with the case on the flat desk. Keep the same zero during each test.
4. Record a 10-second hold only after the case has been stationary for five seconds. Each test has six holds and produces one CSV with about 300 rows. Save each CSV before choosing New test. If the ESP32 resets, restart that test.

## 004A · Mechanical repeatability of the case seating

Mark the footprint with small pieces of tape on the desk outside the ring. Add a facing mark. Record the baseline. Then lift the case just clear of the desk by supporting the bottom and sides. Set it back on the marks, release it, wait five seconds and record the next hold. Repeat for five reseats total. Do not twist the case or strain the USB lead. The largest change from baseline measures how consistently you can reproduce the case orientation, including sensor noise, cable pull and mechanical play.

This first test does not measure gimbal return accuracy. For 004B the case sensor cannot see the inner tube. A fixed camera and a scale next to a mark on the moving tube can independently measure return position. Set up the camera and scale on the stationary frame while unpowered. Check power, mechanical clearance and travel limits before any powered linkage test.

## 003 · Known-angle check

Select 003 and record the flat baseline. Put the wedge down, then place the upright case with its lower ring touching both stops. Keep the case face pointed toward you. Lift the case clear before turning the wedge. Record one hold with the arrow pointing left, right, away, then toward you. Remove the wedge and finish with a second flat hold at the original position. Do not zero while tilted. If the case slides or rocks, stop and correct the seating. The case leans toward the arrow.

The logger compares mean orientations with the baseline using the angle between their estimated gravity directions. For small movements this is close to the square root of the sum of squared pitch and roll changes. It tests tilt magnitude even when the axes are not perfectly aligned. The final flat measurement checks return to zero.

### Measure the printed angle independently

The design rises 9.624 mm across a 110 mm horizontal run. The CAD surface at the center of the low end is 3.188 mm above the base and the high end is 12.812 mm. Measure the actual heights on the centerline away from the stops and the horizontal spacing of those exact points. For example, for points 5 mm in from each end the nominal separation is 100 mm, with an 8.749 mm rise. Use the measured separation in the calculation.

    printed angle in degrees = atan((high height − low height) / horizontal run) × 180 / π

If possible, measure a straightedge resting on the same slope that supports the ring. Print layers and warp can affect the effective angle. A 0.1 mm rise error over 100 mm changes the reference by about 0.057°. With no independent measurement, report a comparison to nominal 5° only. Keep the original raw CSV files along with the measured dimensions.
