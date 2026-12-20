"""Analyze the original Experiment 004A log. Run from any directory."""
import csv
from math import radians, degrees, sin, cos, sqrt, atan2
from itertools import combinations
from datetime import datetime
from statistics import mean, median, stdev
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root=Path(__file__).resolve().parents[1]
out=root/'data/processed'
plots=root/'plots'
for folder in (plots,out):
    folder.mkdir(exist_ok=True,parents=True)
source,=(root/'data/raw').glob('TVC_004A_*.csv')
with source.open(newline='',encoding='utf-8-sig') as f:
    data=list(csv.DictReader(f))
assert len(data)==300 and all(r['experiment']=='TVC_004A' and r['filter_mode']=='filtered' for r in data)
times=[datetime.fromisoformat(r['received_utc'].replace('Z','+00:00')) for r in data]
assert all(a<b for a,b in zip(times,times[1:]))
def save(file,records):
    with (out/file).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys())
        w.writeheader()
        for r in records:
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()})

def separation(a,b):
    # Same gravity-vector angle as the logger, using a half-angle identity.
    p,q=map(radians,[a['pitch_mean_deg'],b['pitch_mean_deg']])
    dr=radians(a['roll_mean_deg']-b['roll_mean_deg'])
    h=sin((p-q)/2)**2+cos(p)*cos(q)*sin(dr/2)**2
    return degrees(2*atan2(sqrt(h),sqrt(1-h)))

holds=[]
traces=[]
axes=['pitch','roll']
for i in range(6):
    rows=[r for r in data if int(r['hold'])==i+1]
    name=f'Reseat {i}' if i else 'Baseline'
    assert len(rows)==50 and all(r['position']==name for r in rows)
    t=[float(r['hold_elapsed_s']) for r in rows]
    dt=[b-a for a,b in zip(t,t[1:])]
    assert 0<=t[0]<.25 and 9.75<=t[-1]<10 and 0<min(dt)<=max(dt)<.3
    item=dict(position=name,samples=len(t),first_utc=rows[0]['received_utc'],
              min_interval_ms=min(dt)*1000,max_interval_ms=max(dt)*1000)
    trace={'t':t}
    for k in axes:
        y=[float(row[k+'_deg']) for row in rows]
        trace[k]=y
        item[k+'_mean_deg']=mean(y)
        item[k+'_sd_deg']=stdev(y)
        item[k+'_delta_deg']=mean(y)-holds[0][k+'_mean_deg'] if i else 0.
    item['from_baseline_deg']=separation(item,holds[0]) if i else 0.
    holds.append(item)
    traces.append(trace)
save('hold_summary.csv',holds)
pairs=[dict(first=a['position'],second=b['position'],separation_deg=separation(a,b))
       for a,b in combinations(holds,2)]
save('pairwise_tilt.csv',pairs)
errors=[h['from_baseline_deg'] for h in holds[1:]]
print('Mean / median / max tilt difference in degrees',mean(errors),median(errors),max(errors))
print('Largest separation',max(pairs,key=lambda r:r['separation_deg']))
for k in axes:
    avg=[h[k+'_mean_deg'] for h in holds[1:]]
    pooled=sqrt(mean(h[k+'_sd_deg']**2 for h in holds[1:]))
    print(k,'SD of five means / pooled within-hold SD',stdev(avg),pooled)

ink,muted,grid='#112f42','#486275','#d8e4eb'
colors=['#0068a9','#b6490b']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
                     'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
                     **{'axes.spines.'+s:False for s in ('left','right','bottom','top')}})
fig,ax=plt.subplots(figsize=(11.8,6.4))
fig.subplots_adjust(left=.13,right=.78,bottom=.15,top=.715)
fig.text(.051,.937,'TVC    /    EXPERIMENT 004A                                     20 DEC 2026',fontsize=10,weight='bold',color=muted)
fig.text(.051,.855,'Roll changed more than pitch after reseating',fontsize=22,weight='bold')
fig.text(.051,.798,'Dots show the change in each 10-second mean from baseline. Bars span one standard deviation within each hold.',fontsize=11.2,color=muted)
ax.set(xlim=(-.31,.16),ylim=(.48,5.52),yticks=range(1,6),yticklabels=[h['position'] for h in holds[1:]][::-1],
       xticks=[-.30,-.20,-.10,0,.10])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:+.1f}°' if v else '0°'))
ax.tick_params(length=0,pad=10)
ax.grid(axis='x',color=grid)
ax.axvline(0,color=ink,lw=1.15)
for i,h in enumerate(holds[1:]):
    pos=5-i
    if i%2==1:ax.axhspan(pos-.49,pos+.49,color='#f2f6f8',zorder=-2)
    for j,k in enumerate(axes):
        ax.errorbar(h[k+'_delta_deg'],pos+.135-.27*j,xerr=h[k+'_sd_deg'],color=colors[j],
                    marker='o' if j==0 else 's',ms=8,capsize=4,elinewidth=2.1,capthick=1.7,
                    label=k.capitalize() if i==0 else None)
    ax.text(1.135,pos,f"{h['from_baseline_deg']:.3f}°",transform=ax.get_yaxis_transform(),
            ha='center',va='center',weight='bold',fontsize=13)
ax.text(1.135,1.035,'Total tilt change',transform=ax.transAxes,ha='center',fontsize=11,weight='bold')
ax.legend(loc='lower left',bbox_to_anchor=(0,1.0),borderaxespad=0,frameon=False,ncol=2)
ax.set_xlabel('Change from the original placement (°)',labelpad=9)
fig.savefig(plots/'reseat_comparison.png',dpi=165)
plt.close(fig)

fig,axs=plt.subplots(2,6,figsize=(13,5.9),sharex=True,sharey=True)
fig.subplots_adjust(left=.087,right=.978,top=.74,bottom=.147,wspace=.09,hspace=.19)
fig.text(.052,.884,'How the readings moved during each hold',weight='bold',fontsize=21)
fig.text(.052,.822,'Each panel shows 50 readings relative to the initial baseline mean. The dashed line marks that hold’s average.',color=muted)
for i,(h,trace) in enumerate(zip(holds,traces)):
    for j,k in enumerate(axes):
        a=axs[j,i]
        a.set(xlim=(0,10),xticks=[0,5,10],ylim=(-.36,.19),yticks=[-.3,-.2,-.1,0,.1])
        a.grid(axis='y',color=grid)
        a.tick_params(length=0,pad=5,labelsize=10)
        a.axhline(0,color='#91a7b5',lw=.9)
        a.plot(trace['t'],[v-holds[0][k+'_mean_deg'] for v in trace[k]],lw=1.4,color=colors[j])
        a.axhline(h[k+'_delta_deg'],color=ink,ls='--',lw=1.1)
        if j==0:a.set_title(h['position'],weight='bold',fontsize=11)
        if i==0:a.set_ylabel(k.capitalize()+' change (°)',color=colors[j],weight='bold')
fig.text(.53,.034,'Elapsed time in each hold (s)',ha='center',color=muted)
fig.savefig(plots/'hold_traces.png',dpi=155)
plt.close(fig)
