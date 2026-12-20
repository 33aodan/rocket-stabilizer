"""Rebuild Experiments 006A and 006B from raw device counts. Run from any directory."""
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

files=sorted((root/'data/raw').glob('TVC_006_*.csv'))
assert len(files)==2
records,checks,positions=[],[],[]
streams={}
for run,file in zip(['006A','006B'],files):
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

    for k,a in zip(keys,alphas):
        for axis in ['pitch','roll']:
            col=df[axis+'_'+k].to_numpy()
            b=col[still]
            trend=np.polyval(np.polyfit(t[still],b,1),t[still])
            records.append(dict(run=run,alpha=a,axis=axis,still_n=len(b),still_mean_deg=b.mean(),
                still_sd_deg=b.std(ddof=1),linear_detrended_sd_deg=(b-trend).std(ddof=1),
                first_5s_still_mean_deg=b[:500].mean(),last_5s_still_mean_deg=b[-500:].mean(),
                final_5s_mean_deg=col[last5].mean(),return_shift_deg=col[last5].mean()-b.mean(),
                min_deg=np.nanmin(col),max_deg=np.nanmax(col)))
    streams[run]=df
    for label,sub in [('calibration',raw[:500]),('still',raw[still]),('final_5s',raw[last5])]:
        mx,my,mz=sub[:,:3].mean(axis=0)
        positions.append(dict(run=run,window=label,ax_g=mx,ay_g=my,az_g=mz,
                              raw_roll_proxy_deg=np.degrees(np.arctan2(my,mz))))
    # The phase sum includes the tilt, scheduled hold and return. It is a
    # small-angle check in the calibrated frame, not a 3D attitude solution.
    motion=df.phase.isin(['tilt','hold','return'])
    motion_sum=(df.loc[motion,'gyro_roll_dps']*df.loc[motion,'dt_us']*1e-6).sum()
    roll_spread=df[['roll_'+k for k in keys]].max(axis=1)-df[['roll_'+k for k in keys]].min(axis=1)
    checks.append(dict(run=run,filename=file.name,packet_count=len(df),rate_hz=1e6/np.diff(us).mean(),
        hold_mean_roll_098=df.loc[df.phase=='hold','roll_098'].mean(),
        peak_negative_roll_098=df.roll_098.min(),at_s=t[df.roll_098.idxmin()],
        max_roll_spread_deg=roll_spread.max(),spread_time_s=t[roll_spread.idxmax()],
        accelerometer_roll_shift_deg=df.acc_roll_deg[last5].mean()-df.acc_roll_deg[still].mean(),
        gyro_motion_sum_deg=motion_sum,gyro_only_updates=int((~use).sum()),replay_error_deg=err.max()))
metrics=pd.DataFrame(records)
for name,tab in [('metrics',metrics),('checks',pd.DataFrame(checks)),('reference',pd.DataFrame(positions))]:
    tab.to_csv(out/(name+'.csv'),index=False,float_format='%.10f')
print(metrics[metrics.run=='006B'].round(5).to_string(index=False))
print(pd.DataFrame(checks).to_string(index=False))

ink,muted,grid='#142f43','#486276','#d7e4ec'
colors=['#0868af','#be4b05','#00705d','#7941ad']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,'axes.titlecolor':ink,
 'xtick.color':muted,'ytick.color':muted,'axes.labelcolor':muted,
 **{'axes.spines.'+s:False for s in ['left','right','bottom','top']}})
def heading(f,title,caption):
    f.text(.067,.941,'TVC   /   EXPERIMENT 006B                                    20 DEC 2026',color=muted,fontsize=10,weight='bold')
    f.text(.067,.855,title,weight='bold',fontsize=21)
    f.text(.067,.797,caption,fontsize=11.7,color=muted)
def style(ax):
    ax.grid(axis='y',color=grid,lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7)
df=streams['006B']
t=df.elapsed_s.to_numpy()
fig,(a,b)=plt.subplots(1,2,figsize=(12,6.25),gridspec_kw={'width_ratios':[1.55,1]})
fig.subplots_adjust(left=.083,right=.965,bottom=.16,top=.636,wspace=.28)
heading(fig,'All four filters show the same shift in roll','The four filters agree at the end. The original accelerometer readings also show a shift before filtering.')
a.set_title('006B   /   Roll relative to the chosen zero',loc='left',weight='bold',fontsize=12,pad=16)
for k,al,c in zip(keys,alphas,colors):
    a.plot(t,df['roll_'+k],color=c,lw=1.6,label=f'α {al:.2f}')
a.set(xlim=(35,65),ylim=(-11.6,1.5),yticks=[-10,-8,-6,-4,-2,0],xlabel='Time since recording began (s)',ylabel='Roll (°)')
a.axhline(0,color=muted,lw=.9,ls='--',zorder=0)
a.axvspan(59.99,65,color='#edf3f7',zorder=-1)
a.annotate('Final mean −2.60°\nwith α = 0.98',xy=(62,-2.60),xytext=(54.4,-6.6),fontsize=10.6,
           arrowprops=dict(arrowstyle='->',color=muted))
a.annotate('−10.50°',xy=(51.15,-10.5),xytext=(37.5,-9.8),fontsize=11,arrowprops=dict(arrowstyle='->',color=muted))
leg=a.legend(loc='upper left',bbox_to_anchor=(0,.87),frameon=False,ncol=1,fontsize=9,handlelength=1.5)
for v in leg.get_lines(): v.set_linewidth(3)
style(a)
b.set_title('Accelerometer roll before zeroing',loc='left',weight='bold',fontsize=12,pad=16)
for j,(name,c) in enumerate([('006A',muted),('006B',colors[2])]):
    ys=[u['raw_roll_proxy_deg'] for u in positions if u['run']==name][1:]
    b.plot([0,1],ys,color=c,marker='o',ms=8,lw=2.5)
    b.text(.02,ys[0]+.23,f'{name}   {ys[0]:.2f}°',color=c,ha='left',weight='bold')
    b.text(1.12,ys[1]+(.45 if j else -.40),f'{ys[1]:.2f}°',color=c,ha='right',weight='bold')
b.set(xlim=(-.14,1.14),ylim=(95.13,100.45),xticks=[0,1],xticklabels=['Still phase','Final 5 s'],yticks=range(96,101),ylabel='Sensor-frame roll (°)')
style(b)
fig.savefig(plots/'roll_comparison.png',dpi=170)
plt.close(fig)
fig,(a,b)=plt.subplots(1,2,figsize=(11.8,5.95))
fig.subplots_adjust(left=.10,right=.96,bottom=.15,top=.65,wspace=.21)
heading(fig,'Higher α reduced variation in the repeat test','Each point summarizes the same 3,000 stationary samples within a run. Lower values mean less variation.')
for ax,key in zip([a,b],['pitch','roll']):
    style(ax)
    ax.set_title(key.capitalize(),fontsize=14,loc='left',weight='bold')
    for name,c,symbol in [('006A',muted,'o'),('006B',colors[2],'s')]:
        y=metrics[(metrics.run==name)&(metrics.axis==key)].still_sd_deg.values
        ax.plot(range(4),y,marker=symbol,ms=7,color=c,lw=2.4,label=name)
        ax.text(3.15,y[-1],name,weight='bold',color=c,va='center',fontsize=10)
    ax.set(xlim=(-.18,3.85),ylim=(0,.145),yticks=[0,.03,.06,.09,.12],xticks=range(4),xticklabels=['0.90','0.95','0.98','0.99'])
a.set_ylabel('Stationary standard deviation (°)')
fig.text(.52,.043,'Filter coefficient α',ha='center',color=muted)
fig.savefig(plots/'stationary_spread.png',dpi=165)
plt.close(fig)
