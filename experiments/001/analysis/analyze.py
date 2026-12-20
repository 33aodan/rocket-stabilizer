"""Rebuild the Experiment 001 tables and graphs from its three original CSVs."""
import csv
from datetime import datetime
from pathlib import Path
from statistics import mean, stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
PLOTS = ROOT / "plots"
PROCESSED = ROOT / "data" / "processed"
PLOTS.mkdir(exist_ok=True)
PROCESSED.mkdir(exist_ok=True)
paths = sorted((ROOT / "data" / "raw").glob("V5_2_stationary_*.csv"))
if len(paths) != 3:
    raise ValueError("Keep the three original recordings in data/raw for this comparison.")

def write_rows(name, rows):
    with (PROCESSED / name).open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

# Time is PC receipt time. Never bridge the unrecorded intervals between files.
traces, stats, checks = [], [], []
for trial, path in enumerate(paths, 1):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    t = [float(r["elapsed_s"]) for r in rows]
    gaps = [b-a for a,b in zip(t,t[1:])]
    if len(t) != 300 or not (0 <= t[0] < .3 and 59.7 <= t[-1] < 60) or min(gaps)<=0 or max(gaps)>.3:
        raise ValueError(f"Review the timing or completeness of {path.name}")
    stamp = [datetime.fromisoformat(r["received_utc"].replace("Z","+00:00")) for r in rows]
    if any(a >= b for a,b in zip(stamp, stamp[1:])):
        raise ValueError(f"Review clock order in {path.name}")
    checks.append(dict(trial=trial, source=path.name, samples=len(t),first_utc=rows[0]['received_utc'],
                       last_utc=rows[-1]['received_utc'], mean_rate_hz=round((len(t)-1)/(t[-1]-t[0]),5),
                       min_interval_ms=round(min(gaps)*1000,2), max_interval_ms=round(max(gaps)*1000,2),
                       filtered_samples=sum(r['filter_mode']=='filtered' for r in rows),
                       mean_accel_g=round(mean(float(r["accel_g"]) for r in rows),6)))
    for axis in ["Pitch", "Roll"]:
        y = [float(r[axis.lower()+"_deg"]) for r in rows]
        cmd = [int(r[axis.lower()+"_command_us"]) for r in rows]
        # End shift compares two windows, not two individual noisy readings.
        first = mean(v for s,v in zip(t,y) if s<5)
        last = mean(v for s,v in zip(t,y) if s>=55)
        stats.append(dict(trial=trial, axis=axis, mean_deg=round(mean(y),7),sample_sd_deg=round(stdev(y),7),
                          min_deg=min(y), max_deg=max(y), peak_to_peak_deg=round(max(y)-min(y),4),
                          first_5s_mean_deg=round(first,6),last_5s_mean_deg=round(last,6),
                          end_shift_deg=round(last-first,6),min_command_us=min(cmd),max_command_us=max(cmd)))
        traces.append((t,y))
write_rows("angle_summary.csv", stats)
write_rows("recording_checks.csv", checks)

ink, muted, grid = "#152f44", "#495f70", "#dce5eb"
colors = ["#0069ac", "#b34c15"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":ink,
                     "axes.labelcolor":muted,"xtick.color":muted,"ytick.color":muted,
                     "axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.left":False,"axes.spines.bottom":False,"axes.unicode_minus":True})
def heading(fig,title,sub):
    fig.text(.065,.943,"TVC    /    V5.2      •      EXPERIMENT 001                                   20 DEC 2026",
             color=muted,fontsize=10,weight="bold")
    fig.text(.065,.862,title,weight="bold",fontsize=22)
    fig.text(.065,.81,sub,color=muted,fontsize=12)

fig, axes = plt.subplots(2,3,figsize=(13,7.6),sharey=True,sharex=True)
fig.subplots_adjust(left=.10,right=.974,top=.695,bottom=.118,hspace=.47,wspace=.15)
heading(fig,"Stationary tilt over three 60-second trials","Each trace shows 300 filtered readings. A dashed line marks the trial mean.")
for j, (item, (t, y)) in enumerate(zip(stats,traces)):
    col, row = divmod(j,2)
    ax = axes[row,col]
    ax.set_xlim(0,60)
    ax.set_ylim(-.13,.13)
    ax.set_xticks(range(0,61,15))
    ax.set_yticks([-.10,-.05,0,.05,.10])
    ax.tick_params(length=0,pad=5,labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=grid,lw=.8)
    ax.axhline(0,color="#8195a5",lw=.95)
    ax.plot(t,y,color=colors[row],lw=1.05,alpha=.77)
    ax.axhline(item['mean_deg'],color=ink,lw=1.65,ls=(0,(4,3)))
    ax.set_title(f"Trial {col+1}    /    {item['mean_deg']:+.4f}° mean",loc='left',pad=10,
                 color=colors[row],fontsize=12,weight="bold")
    if col==0:
        ax.set_ylabel(item['axis']+" (°)",color=colors[row],weight='bold')
fig.text(.535,.035,"Elapsed time within each recording (s)",ha='center',color=muted)
fig.savefig(PLOTS/"stationary_traces.png",dpi=160)
plt.close(fig)

fig, axes = plt.subplots(1,2,figsize=(12,5.6),sharex=True)
fig.subplots_adjust(left=.12,right=.945,top=.64,bottom=.17,wspace=.36)
heading(fig,"Roll shifted between the first two recordings","Dots show trial means. Bars extend one sample standard deviation in each direction.")
for i, ax in enumerate(axes):
    ax.set_xlim(-.085,.085)
    ax.set_xticks([-.08,-.04,0,.04,.08])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos: f"{v:.2f}°" if v else "0°"))
    ax.set_ylim(-.55,2.65)
    ax.set_yticks([0,1,2],["Trial 3","Trial 2","Trial 1"])
    ax.tick_params(length=0,pad=7)
    ax.grid(axis="x",color=grid)
    ax.axvline(0,color="#8094a4",lw=1.2)
    ax.set_title(["Pitch","Roll"][i],loc="left",color=colors[i],fontsize=14,weight="bold")
    for j,item in enumerate(stats[i::2]):
        mu = item["mean_deg"]
        ax.errorbar(mu,2-j,xerr=item['sample_sd_deg'],fmt='o',color=colors[i],capsize=5,
                    capthick=2,lw=2.5,ms=9)
        ax.text(mu,2-j+.22,f"{mu:+.4f}°",ha="center",fontsize=11,weight='bold')
fig.text(.53,.045,"Angle relative to the chosen zero",color=muted,ha='center')
fig.savefig(PLOTS/"trial_comparison.png",dpi=160)
plt.close(fig)
print("Wrote two CSV tables and two plots.")
