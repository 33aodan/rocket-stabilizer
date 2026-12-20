"""V6.1 • Two independent tilt axes. Run with Python 3.10+ and no packages."""
import csv
import math
from pathlib import Path

# The 100 Hz rate and 5 degree example match the earlier bench work.
# All other parameters are illustrative simulation choices.
HZ = 100
DT = 1 / HZ
DURATION = 5.0
START, RISE = 0.35, 0.15
OMEGA, DAMPING = 15.0, 0.45
LIMIT, BAND = 15.0, 0.25
PRESETS = {'Off': (0, 0, 0), 'P': (2, 0, 0),
           'PD': (2, 0, 0.10), 'PID': (2, 6, 0.10)}

def frame_angle(t, amplitude):
    # The frame tips once, then stays tilted.
    s = max(0.0, min(1.0, (t - START) / RISE))
    return amplitude * (1 - math.cos(math.pi * s)) / 2

def simulate(amplitude, kp, ki, kd):
    """Return rows of time, frame, absolute platform, joint, command and clipping."""
    q = speed = integral = previous = 0.0
    rows = []
    for k in range(round(HZ * DURATION) + 1):
        t = k / HZ
        frame = frame_angle(t, amplitude)
        platform = frame + q  # Ideal angle sensor on the moving platform
        error = -platform    # Desired angle is zero
        rate = (platform - previous) / DT
        previous = platform
        request = kp * error + ki * integral - kd * rate
        command = min(LIMIT, max(-LIMIT, request))
        rows.append((t, frame, platform, q, command, int(command != request)))
        # Integrate only when the error would not drive clipping deeper.
        if (request - command) * error <= 0:
            integral += error * DT
        # Damped second-order joint. Five integration steps per control update.
        h = DT / 5
        for _ in range(5):
            acceleration = OMEGA**2 * (command - q) - 2 * DAMPING * OMEGA * speed
            speed += h * acceleration
            q += h * speed
    return rows

def metrics(rows):
    """Measure against zero. Require at least 0.5 s in the band at the end."""
    end = round((START + RISE) * HZ)
    sign = 1 if rows[-1][1] >= 0 else -1
    last_outside = max((k for k in range(end, len(rows))
                        if abs(rows[k][2]) > BAND), default=end-1)
    first = last_outside + 1
    settled = (first-end) / HZ if len(rows)-1-first >= HZ/2 else None
    return dict(peak_abs_deg=max(abs(r[2]) for r in rows),
                overshoot_deg=max(0, max(-sign*r[2] for r in rows[end:])),
                final_deg=rows[-1][2],settling_s=settled,
                clipped_samples=sum(r[-1] for r in rows))

if __name__ == '__main__':
    folder = Path(__file__).resolve().parent
    with (folder/'comparison.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['mode','axis','time_s','frame_deg','platform_deg',
                         'joint_deg','command_deg','clipped'])
        for mode, gains in PRESETS.items():
            for axis, angle in [('pitch', 5), ('roll', 0)]:
                rows = simulate(angle, *gains)
                for row in rows:
                    writer.writerow([mode,axis,*row])
                if axis == 'pitch':
                    print(mode, metrics(rows))
