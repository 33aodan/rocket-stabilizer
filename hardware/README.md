# Bench assembly and wiring record

The hardware combined an ESP32-S3, an MPU6050 breakout, a full-length breadboard, jumper wires, an HW-131 breadboard supply, a pair of SG90-style servos with horns and linkages, and an assembled BPS.space R2-74 gimbal. The printed cradle supports the gimbal. The cage puts the electronics case on its own support above it. The IMU sits in the electronics case.

## Wiring recorded in the project log

| Device | Connection | Evidence |
|---|---|---|
| ESP32-S3 | USB to computer, 115200 baud | Both archived sketches |
| MPU6050 VCC / GND | 3.3 V / ground | September build log |
| MPU6050 SDA / SCL | GPIO 8 / GPIO 9 | F6 and continuous sketches, 100 kHz I²C |
| MPU6050 address | 0x68 | Detected during setup |
| Pitch / roll signals | GPIO 4 / GPIO 5 | Earlier servo sketch, inactive in F6 |
| Servo power | Separate regulated 5 V rail with a shared ground | Early log. Voltage under load and current headroom were not recorded. |

This is a historical connection map. Final wire colors and rail connections were not independently traced. The sensor tests called for USB power with the battery and both servo plugs disconnected. The earlier setup described an HW-131 module. Its presence does not establish that the supply could reliably drive two loaded servos.

## CAD revisions

| Part | Files and design decision |
|---|---|
| Cradle | [Stand files](cradle/) fit around the fixed mount and leave space below. |
| Case | [Slim and Roomy variants](cage/Existing/) use removable panels and round ends. The exact printed variant is unconfirmed. |
| Cage | [Four posts and interchangeable deck](cage/Print/) carry the case separately. The original 186 mm round base exceeded the available print area. |
| A1 Mini revision | [Revised base](a1-mini/) uses a 164 mm square envelope with rounded corners while retaining the original post locations. Use this revision when reviewing the A1 Mini assembly. |
| Wedge | [Fixture source, STEP and STL](wedge/) define a nominal 5° slope and two stops for the lower case ring. |

The original cage render and assembly STEP snapshots show the earlier round base. The A1 Mini files supersede that base. CAD generators are separate from the data analysis and can overwrite exports. Work in a copy. The original files reference CadQuery 2.7.

## Visual guide

- [Cage assembly PDF](Cage_Assembly.pdf) and [animation](Cage_Assembly.mp4)
- [Electronics case PDF](Case_Assembly.pdf) and [animation](Case_Assembly.mp4)

![Placement of the case on the low end of the printed wedge](wedge/Wedge_placement.jpg)

These are assembly illustrations. No recorded hardware demonstration is included. The stand and enclosure were developed for an unloaded tabletop project. The original BPS.space gimbal design belongs to its creator. Its source archive is excluded here.
