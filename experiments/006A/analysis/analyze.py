"""Rebuild Experiment 006 from raw device counts. Run from any directory."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
out=root/'data/processed'
plots=root/'plots'
for path in [plots,out]: path.mkdir(parents=True,exist_ok=True)
file,=(root/'data/raw').glob('TVC_006_*.csv')
df=pd.read_csv(file)
assert len(df)==6499 and (df['sample'].diff().iloc[1:]==1).all()
us=df.device_us.to_numpy()
assert np.all(np.diff(us)==10000) and np.array_equal(np.diff(us),df.dt_us.to_numpy()[1:])
t=df.elapsed_s.to_numpy()
assert np.allclose(t,(us-us[0])/1e6,atol=1e-9,rtol=0)
counts=df.phase.value_counts(sort=False)
assert counts.to_dict()==dict(zero=500,settle=499,still=3000,tilt=500,hold=500,**{'return':500},rest=1000)
still=(df.phase=='still').to_numpy()
last5=(t>=59.99)
assert last5.sum()==500
# Recalculate all physical inputs independently using the 500 calibration rows.
raw=df[['ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw']].to_numpy()/np.array([16384]*3+[131]*3)
ax,ay,az,bx,by,bz=raw[:500].mean(axis=0)
L=np.linalg.norm([ax,ay,az])
yz=np.hypot(ay,az)
sp,cp,sr,cr=-ax/L,yz/L,ay/yz,az/yz
R=np.array([[cp,sp*sr,sp*cr],[0,cr,-sr],[-sp,cp*sr,cp*cr]])
x,y,z=R @ raw[500:,:3].T
gr,gp,_=R @ (raw[500:,3:]-[bx,by,bz]).T
g=np.linalg.norm(raw[500:,:3],axis=1)
acc=np.degrees(np.stack([np.arctan2(-x,np.hypot(y,z)),np.arctan2(y,z)],axis=1))
use=(g>=.7)&(g<=1.3)
alphas=np.array([.90,.95,.98,.99])
keys=['090','095','098','099']
state=np.zeros((4,2))
replay=[]
for i,dt in enumerate(df.dt_us.to_numpy()[500:]/1e6):
    weight=alphas[:,None] if use[i] else 1.0
    state=weight*(state+dt*np.array([gp[i],gr[i]]))+(1-weight)*acc[i]
    replay.append(state.flatten())
cols=[axis+'_'+k for k in keys for axis in ('pitch','roll')]
err=np.abs(df[cols].to_numpy()[500:]-np.array(replay))
assert np.isfinite(err).all() and err.max()<5.1e-8
assert np.array_equal(df.gravity_used.to_numpy()[500:],use)
print('Max absolute replay error in degrees',err.max())
print('Gyro-only samples',t[500:][~use])
# Compare the stationary-period spread and the same final window as the logger.
records=[]
for k,a in zip(keys,alphas):
    for axis in ['pitch','roll']:
        col=df[axis+'_'+k].to_numpy()
        b=col[still]
        trend=np.polyval(np.polyfit(t[still],b,1),t[still])
        records.append(dict(alpha=a,axis=axis,still_n=len(b),still_mean_deg=b.mean(),
            still_sd_deg=b.std(ddof=1),linear_detrended_sd_deg=(b-trend).std(ddof=1),
            first_5s_still_mean_deg=b[:500].mean(),last_5s_still_mean_deg=b[-500:].mean(),
            final_5s_mean_deg=col[last5].mean(),return_shift_deg=col[last5].mean()-b.mean(),
            min_deg=np.nanmin(col),max_deg=np.nanmax(col)))
metrics=pd.DataFrame(records)
print(metrics.round(6).to_string(index=False))
metrics.to_csv(out/'filter_metrics.csv',index=False,float_format='%.8f')
audit=[]
for axis in ['pitch','roll']:
    y=df[[axis+'_'+k for k in keys]].to_numpy()
    diff=np.ptp(y,axis=1)
    m=np.nanargmax(diff)
    audit.append(dict(axis=axis,max_spread_deg=diff[m],at_s=t[m],logger_phase=df.phase.iloc[m],
        accel_only_shift_deg=df['acc_'+axis+'_deg'].to_numpy()[last5].mean()-df['acc_'+axis+'_deg'].to_numpy()[still].mean(),
        **{axis+'_'+k:v for k,v in zip(keys,y[m])}))
pd.DataFrame(audit).to_csv(out/'disagreement.csv',index=False,float_format='%.8f')
df.groupby('phase',sort=False).agg(n=('sample','size'),first_s=('elapsed_s','min'),last_s=('elapsed_s','max'),
    min_g=('accel_g','min'),max_g=('accel_g','max'),gravity_updates=('gravity_used','sum')).to_csv(out/'phases.csv')

ink,muted,grid='#102d40','#405f74','#dce5eb'
colors=['#0969b2','#bf520d','#04765e','#7944aa']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,'axes.titlecolor':ink,
 'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':muted,
 **{'axes.spines.'+s:False for s in ['left','right','bottom','top']}})
def lineplot(ax,axis,span,ylims):
    for i,(k,a,color) in enumerate(zip(keys,alphas,colors)):
        ax.plot(t,df[axis+'_'+k],color=color,label=f'α = {a:.2f}',lw=1.45 if i!=2 else 1.9)
    ax.set(xlim=span,ylim=ylims,ylabel=axis.capitalize()+' (°)')
    ax.grid(axis='y',lw=.8,color=grid)
    ax.tick_params(length=0,pad=7)
    ax.axhline(0,color='#8096a4',lw=.85,zorder=0)
    ax.set_axisbelow(True)
def heading(f,title,caption):
    f.text(.06,.949,'TVC    /    EXPERIMENT 006                                      20 DEC 2026',color=muted,fontsize=10,weight='bold')
    f.text(.06,.874,title,weight='bold',fontsize=21)
    f.text(.06,.824,caption,fontsize=11.7,color=muted)
def legend(f,ax):
    h,l=ax.get_legend_handles_labels()
    leg=f.legend(h,l,loc='center',bbox_to_anchor=(.49,.76),frameon=False,ncol=4,columnspacing=2.2)
    for ln in leg.get_lines(): ln.set_linewidth(3.5)
    f.text(.52,.038,'Elapsed time since recording began (s)',ha='center',color=muted)
fig,(a,b)=plt.subplots(2,1,figsize=(11.8,7.7),gridspec_kw={'height_ratios':[1,1.15]})
fig.subplots_adjust(left=.106,right=.946,bottom=.123,top=.697,hspace=.52)
heading(fig,'The filters diverged most during the return','All four estimates use the same measurements. The lower panel expands the shaded interval.')
lineplot(a,'roll',(38,62),(-60,8));legend(fig,a)
a.set_yticks([-50,-25,0]);a.set_xticks(np.arange(38,63,2))
a.axvspan(55.9,56.65,color='#b7cedd',alpha=.42,zorder=0)
a.annotate('−52.2° at 54.41 s  (α = 0.98)',xy=(54.41,-52.1659),xytext=(48,-22),fontsize=11,
           arrowprops=dict(arrowstyle='->',color=muted,connectionstyle='arc3,rad=-0.15'))
b.set_title('Return to upright',loc='left',weight='bold',pad=12,fontsize=13)
lineplot(b,'roll',(55.9,56.65),(-27,6))
b.set_xticks([55.9,56,56.1,56.2,56.3,56.4,56.5,56.6]);b.set_yticks([-25,-20,-15,-10,-5,0,5])
i=np.nanargmax(np.ptp(df[['roll_'+k for k in keys]].to_numpy(),axis=1))
for k,c in zip(keys,colors):b.plot(t[i],df['roll_'+k].iloc[i],'o',color=c,mec='white',ms=7)
b.annotate('6.98° spread at 56.19 s',xy=(56.19,-5.72),xytext=(56.31,-17),fontsize=11,weight='bold',
           arrowprops=dict(arrowstyle='->',color=muted))
fig.savefig(plots/'filter_return.png',dpi=165);plt.close(fig)
fig,(a,b)=plt.subplots(2,1,figsize=(11.8,7.7),sharex=True)
fig.subplots_adjust(left=.106,right=.946,bottom=.123,top=.697,hspace=.27)
heading(fig,'Higher α reduced short-term variation','The upward shift in roll appears in all four traces during the 30 seconds labeled stationary.')
for ax,key in zip([a,b],['pitch','roll']):
    arr=df.loc[still,[key+'_'+k for k in keys]].to_numpy()
    margin=.04
    lineplot(ax,key,(9.99,39.98),(arr.min()-margin,arr.max()+margin))
legend(fig,a)
b.set_xticks([10,15,20,25,30,35,39.98],['10','15','20','25','30','35','40'])
fig.savefig(plots/'filter_stationary.png',dpi=165);plt.close(fig)
