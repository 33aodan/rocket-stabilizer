"""Recreate the V6 learning session using the archived virtual platform."""
import csv
from pathlib import Path
from leveling import simulate, metrics

def study():
    for kp in (2,4,8):
        yield 'P',5,kp,0,0
    for kd in (0,.05,.10,.20):
        yield 'PD',5,8,0,kd
    for ki in (0,2,6,12):
        yield 'PID',5,8,ki,.10
    for kd in (.10,.11,.12,.15):
        yield 'D comparison',5,8,12,kd
    for pitch in (2,5,8,10):
        yield 'Frame comparison',pitch,8,12,.12

rows=[]
for stage,pitch,kp,ki,kd in study():
    m=metrics(simulate(pitch,kp,ki,kd))
    rows.append(dict(stage=stage,pitch_deg=pitch,kp=kp,ki=ki,kd=kd,**m))
with Path(__file__).with_name('gain_study.csv').open('w',newline='',encoding='utf-8') as stream:
    w=csv.DictWriter(stream,fieldnames=rows[0])
    w.writeheader()
    w.writerows(rows)
assert abs(rows[-3]['settling_s']-.49)<1e-9 and rows[-1]['clipped_samples']==3
print('Verified the 5 and 10 degree model results.')
