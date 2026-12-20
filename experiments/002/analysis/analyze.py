"""Rebuild Experiment 002 graphics and CSVs. Run from any directory."""
from pathlib import Path
from datetime import datetime
from statistics import mean, stdev, linear_regression
import csv
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root = Path(__file__).resolve().parents[1]
out, plots = root/'data/processed', root/'plots'
for path in (out,plots):
    path.mkdir(parents=True,exist_ok=True)
source, = (root/'data/raw').glob('TVC_002_drift_10min_*.csv')
with source.open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
def col(k):
    vals=[float(r[k]) for r in rows]
    assert all(math.isfinite(v) for v in vals)
    return vals
def table(name, data):
    with (out/name).open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

# Use the PC's elapsed timer, matching the logger. Keep all data, including the dip.
t=col('elapsed_s')
ts=[datetime.fromisoformat(r['received_utc'].replace('Z','+00:00')) for r in rows]
dt=[b-a for a,b in zip(t,t[1:])]
assert 0<=t[0]<0.3 and 599.7<=t[-1]<600 and 0<min(dt)<=max(dt)<0.3
assert all(x<y for x,y in zip(ts,ts[1:]))
p,r,g=col('pitch_deg'),col('roll_deg'),col('accel_g')
def grouped(step):
    result=[]
    for start in range(0,600,step):
        ix=[i for i,s in enumerate(t) if start<=s<start+step]
        rec=dict(start_s=start,end_s_exclusive=start+step,n=len(ix))
        for field,vals in [('pitch_deg',p),('roll_deg',r),('accel_g',g)]:
            subset=[vals[i] for i in ix]
            rec[field+'_mean']=round(mean(subset),8)
            rec[field+'_sd']=round(stdev(subset),8)
        result.append(rec)
    return result
mins=grouped(60)
assert len(rows)==3000 and all(a['n']==300 for a in mins)
table('minute_stats.csv',mins)
short=grouped(10)
table('ten_second_stats.csv',short)
angles={'pitch':p,'roll':r}
summary=[]
for key,values in angles.items():
    # Use unrounded data to compare the 0–60 s and 540–600 s windows.
    first=mean(y for s,y in zip(t,values) if s<60)
    last=mean(y for s,y in zip(t,values) if s>=540)
    fit=linear_regression([s/60 for s in t],values)
    summary.append(dict(axis=key,mean_deg=round(mean(values),8),sd_deg=round(stdev(values),8),
                   min_deg=min(values),max_deg=max(values),first_min_deg=round(first,8),
                   last_min_deg=round(last,8),change_deg=round(last-first,8),
                   fitted_slope_deg_per_min=round(fit.slope,8)))
table('angle_summary.csv',summary)
table('recording_checks.csv',[dict(n=len(rows),first_elapsed_s=t[0],last_elapsed_s=t[-1],
    interval_min_ms=round(min(dt)*1000,2),interval_max_ms=round(max(dt)*1000,2),
    mean_rate_hz=round(1/mean(dt),6),filtered=sum(a['filter_mode']=='filtered' for a in rows),
    accel_mean_g=round(mean(g),6),accel_min_g=min(g),accel_min_time_s=t[g.index(min(g))],
    accel_max_g=max(g))])

ink,muted,grid='#142f44','#486276','#d7e3ec'
colors=['#006bac','#b4470c']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
   'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
   **{'axes.spines.'+s:False for s in ('left','top','right','bottom')}})
def heading(fig,headline,line):
    fig.text(.065,.937,'TVC    /    EXPERIMENT 002                                      20 DEC 2026',color=muted,fontsize=10,weight='bold')
    fig.text(.065,.847,headline,weight='bold',fontsize=21)
    fig.text(.065,.788,line,color=muted,fontsize=12)
fig,ax=plt.subplots(figsize=(11,5.9))
fig.subplots_adjust(top=.71,bottom=.16,left=.115,right=.79)
heading(fig,'Roll rose unevenly over the ten minutes','Each point averages 300 filtered readings. The labels show the change from minute 1 to minute 10.')
ax.set(xlim=(.8,10.2),xticks=range(1,11),ylim=(-.017,.032),yticks=[-.01,0,.01,.02,.03])
ax.grid(axis='y',color=grid,linewidth=.9)
ax.axhline(0,color='#869cac',lw=1.1)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f'{v:+.2f}°' if v else '0°'))
ax.tick_params(length=0,pad=8)
ax.set_xlabel('Recording minute',labelpad=10)
for k,key in enumerate(angles):
    vals=[v[key+'_deg_mean'] for v in mins]
    ax.plot(range(1,11),vals,color=colors[k],marker='o' if k==0 else 's',ms=7,mec='white',lw=2.4)
    ax.annotate(key.capitalize()+'   '+format(summary[k]['change_deg'],'+.4f')+'°',(10,vals[-1]),xytext=(15,0),
       textcoords='offset points',va='center',color=colors[k],weight='bold',fontsize=12,annotation_clip=False)
fig.savefig(plots/'minute_means.png',dpi=175)
plt.close(fig)

fig,axs=plt.subplots(3,1,figsize=(12,8),sharex=True,gridspec_kw={'height_ratios':[1,1,.7]})
fig.subplots_adjust(top=.722,bottom=.095,left=.12,right=.955,hspace=.26)
heading(fig,'Filtered tilt and acceleration over 600 seconds','Light traces show individual angle readings. Dark traces show 10-second means. The bottom plot shows each g reading.')
for i,ax in enumerate(axs):
    ax.set(xlim=(0,10),xticks=range(11))
    ax.tick_params(length=0,pad=7)
    ax.grid(color=grid,lw=.7)
    ax.set_axisbelow(True)
    if i<2:
        key=list(angles)[i]
        ax.set_ylabel(key.capitalize()+' (°)',weight='bold',color=colors[i])
        ax.set(ylim=(-.145,.145),yticks=[-.1,0,.1])
        ax.axhline(0,color='#869cac',lw=.9)
        ax.plot([s/60 for s in t],angles[key],color=colors[i],alpha=.36,lw=.85)
        ax.plot([(v['start_s']+5)/60 for v in short],[v[key+'_deg_mean'] for v in short],color=colors[i],lw=2)
    else:
        ax.set_ylabel('Magnitude (g)',weight='bold')
        ax.set(ylim=(.885,1.023),yticks=[.9,.95,1])
        ax.plot([s/60 for s in t],g,color='#367971',alpha=.68,lw=.85)
        m=g.index(min(g))
        ax.scatter(t[m]/60,g[m],color=ink,zorder=4)
        ax.annotate(f'{g[m]:.2f} g at {t[m]:.1f} s',(t[m]/60,g[m]),xytext=(-165,10),textcoords='offset points',arrowprops=dict(arrowstyle='->',color=ink))
        ax.set_xlabel('Elapsed time (min)',labelpad=9)
fig.savefig(plots/'full_recording.png',dpi=160)
plt.close(fig)
