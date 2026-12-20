"""Reproduce the six stationary measurements in TVC 003."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
out,plots = root/'data/processed',root/'plots'
for folder in [out,plots]:
    folder.mkdir(exist_ok=True,parents=True)
source, = (root/'data/raw').glob('TVC_003_*.csv')
d = pd.read_csv(source)
positions = ['Flat before','Arrow left','Arrow right','Arrow away','Arrow toward you','Flat after']
assert len(d)==6000 and d.notna().all().all() and d.experiment.eq('TVC_003').all()
assert d.hold.tolist()==np.repeat(np.arange(1,7),1000).tolist()
assert (d.dt_us==10000).all() and d.gravity_used.eq(1).all()
assert np.isfinite(d.select_dtypes('number')).all().all()

def vector(pitch,roll):
    p,r=np.deg2rad([pitch,roll])
    return np.array([-np.sin(p),np.cos(p)*np.sin(r),np.cos(p)*np.cos(r)])

def angle(a,b):
    # Equivalent to the logger's arccos of the unit-vector dot product.
    return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b)))

records=[]
vectors=[]
for h,f in d.groupby('hold'):
    assert f.position.eq(positions[h-1]).all()
    assert np.diff(f['sample']).tolist()==[1]*999
    assert (np.diff(f.device_us)==10000).all()
    np.testing.assert_allclose(f.hold_elapsed_s,np.arange(1000)*.01)
    p,r=f.pitch_deg.mean(),f.roll_deg.mean()
    g=f[['ax_raw','ay_raw','az_raw']].mean().to_numpy()
    g=g/np.linalg.norm(g)
    v=vector(p,r)
    vectors.append(v)
    if h==1:
        p0,r0,g0=p,r,g
    tilt=angle(v,vectors[0])
    ref=5 if 2<=h<=5 else 0
    error=tilt-ref
    records.append(dict(hold=h,position=f.position.iloc[0],samples=len(f),sample_rate_hz=1e6/np.diff(f.device_us).mean(),
        pitch_deg=p,roll_deg=r,pitch_sd_deg=f.pitch_deg.std(),roll_sd_deg=f.roll_deg.std(),
        pitch_change_deg=p-p0,roll_change_deg=r-r0,tilt_deg=tilt,nominal_deg=ref,
        difference_deg=error,abs_difference_deg=abs(error),difference_pct=100*error/ref if ref else np.nan,
        accel_vector_tilt_deg=angle(g,g0),accel_mean_g=f.accel_g.mean()))
tab=pd.DataFrame(records)
w=tab.iloc[1:5]
err=w.difference_deg
summary=dict(mean_tilt_deg=w.tilt_deg.mean(),mean_signed_difference_deg=err.mean(),
    mean_absolute_difference_deg=err.abs().mean(),mean_absolute_pct=w.difference_pct.abs().mean(),
    rms_difference_deg=np.sqrt(np.mean(err**2)),max_abs_difference_deg=err.abs().max(),
    flat_return_deg=tab.tilt_deg.iloc[-1],left_right_half_span_deg=angle(vectors[1],vectors[2])/2,
    away_toward_half_span_deg=angle(vectors[3],vectors[4])/2)
tab.to_csv(out/'holds.csv',index=False,float_format='%.8f')
pd.DataFrame([summary]).to_csv(out/'summary.csv',index=False,float_format='%.8f')
print(summary)
print(tab[['position','pitch_change_deg','roll_change_deg','tilt_deg','difference_pct','accel_vector_tilt_deg']])
ink,muted,grid,teal,blue,orange='#142e43','#496478','#dae5eb','#007668','#205ca5','#b84913'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
    'axes.titlecolor':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,
    **{'axes.spines.'+s:False for s in ['left','right','top','bottom']}})
def style(ax):
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6)
def header(f,title):
    f.text(.064,.932,'TVC    /    EXPERIMENT 003                                      20 DEC 2026',weight='bold',fontsize=10,color=muted)
    f.text(.064,.842,title,weight='bold',fontsize=21)
fig,(a,b)=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[1.1,1]})
fig.subplots_adjust(left=.146,right=.964,bottom=.202,top=.69,wspace=.30)
header(fig,'The four wedge positions averaged 5.07° of tilt')
labels=['Left','Right','Away','Toward you']
style(a)
a.set_title('Tilt from the first flat reading',loc='left',weight='bold',pad=16)
a.set(xlim=(4.78,5.46),ylim=(-.45,3.65),yticks=range(4),yticklabels=labels[::-1],
      xticks=[4.8,4.9,5,5.1,5.2,5.3,5.4],xlabel='Measured tilt (°)')
a.grid(axis='x',color=grid,lw=.8)
a.axvline(5,color=muted,ls='--',lw=1.5)
for i,t in enumerate(w.tilt_deg):
    y=3-i
    c=teal if i else orange
    a.plot([5,t],[y,y],lw=3,color=c)
    a.scatter(t,y,s=76,color=c,zorder=5)
    a.text(t+(.022 if t>=5 else -.022),y,f'{t:.3f}°',va='center',ha='left' if t>=5 else 'right',weight='bold',color=c)
style(b)
b.set_title('Change on each IMU axis',loc='left',weight='bold',pad=16)
b.set_aspect('equal')
b.set(xlim=(-7.3,7.3),ylim=(-6.7,6.7),xticks=[-5,0,5],yticks=[-5,0,5],xlabel='Pitch change (°)',ylabel='Roll change (°)')
b.axhline(0,color=grid);b.axvline(0,color=grid)
b.add_patch(plt.Circle((0,0),5,fill=False,ls='--',lw=1.3,color=muted))
for i,(_,row) in enumerate(w.iterrows()):
    x,y=row.pitch_change_deg,row.roll_change_deg
    c=teal if i else orange
    b.plot([0,x],[0,y],color=c,lw=1.6)
    b.scatter(x,y,s=64,color=c,zorder=4)
    dx,dy=[(0,1.05),(0,1.05),(0,-1.05),(0,1.05)][i]
    b.text(x+dx,y+dy,labels[i],fontsize=10,va='center',ha='center',color=c,weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=1))
b.scatter([0],[0],s=22,color=ink,zorder=6)
fig.text(.064,.043,'Dashed guides show the nominal 5° tilt. Each point averages 1,000 samples. The final flat reading shifted by 0.393°.',color=muted,fontsize=10.8)
fig.savefig(plots/'wedge_tilt.png',dpi=170);plt.close(fig)
fig,axes=plt.subplots(2,3,figsize=(12,6.3),sharex=True,sharey=True)
fig.subplots_adjust(left=.092,right=.972,top=.694,bottom=.14,wspace=.13,hspace=.44)
header(fig,'Readings stayed close to each hold’s average')
fig.text(.064,.773,'Each trace shows deviation from its own 10 s mean. All panels use the same scale.',color=muted)
for ax,(h,f) in zip(axes.flat,d.groupby('hold')):
    style(ax)
    ax.set_title(f'{h}   {positions[h-1]}',loc='left',fontsize=11,weight='bold',pad=7)
    for axis,c in [('Pitch',blue),('Roll',orange)]:
        x=f[axis.lower()+'_deg']
        ax.plot(f.hold_elapsed_s,x-x.mean(),lw=.85,c=c,label=axis)
    ax.grid(axis='y',color=grid)
    ax.set(xlim=(0,10),ylim=(-.15,.15),yticks=[-.1,0,.1],xticks=[0,2,4,6,8,10])
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.97,.821),frameon=False,ncol=2)
fig.text(.52,.035,'Time in hold (s)',ha='center',color=muted)
fig.text(.017,.42,'Deviation (°)',rotation=90,va='center',color=muted)
fig.savefig(plots/'wedge_holds.png',dpi=160);plt.close(fig)
