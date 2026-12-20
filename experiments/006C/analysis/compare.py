"""Rebuild Experiments 006A, 006B and 006C from raw device counts. Run from any directory."""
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
assert len(files)==3
records,checks,positions=[],[],[]
streams={}
for run,file in zip(['006A','006B','006C'],files):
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
print(metrics[metrics.run=='006C'].round(5).to_string(index=False))
print(pd.DataFrame(checks).to_string(index=False))


# Show roll relative to the initial still mean to remove each run's startup offset.
ink,muted,grid='#142f43','#466579','#dbe6ec'
fig,(full,detail)=plt.subplots(2,1,figsize=(11,6.4),sharex=True)
fig.subplots_adjust(left=.10,right=.965,top=.78,bottom=.12,hspace=.55)
fig.text(.10,.93,'Roll after a hand tilt and during the no-motion test',fontsize=20,weight='bold',color=ink)
fig.text(.10,.873,'Each trace is relative to its own 30 s baseline. The lower chart uses a finer scale.    •    α = 0.98',fontsize=11,color=muted)
for a,name,title,clr,lim,ticks in [
    (full,'006B','006B     Hand tilt and return','#2260a4',(-11.7,1.6),[-10,-8,-6,-4,-2,0]),
    (detail,'006C','006C     No intentional motion','#007564',(-.137,.137),[-.10,-.05,0,.05,.10])]:
    df=streams[name]
    row=metrics.query("run == @name and axis == 'roll' and alpha == 0.98").iloc[0]
    shift=row.return_shift_deg
    a.axvspan(9.99,39.99,color='#eff4f7')
    a.axvspan(59.99,65,color='#ffefd3')
    a.plot(df.elapsed_s,df.roll_098-row.still_mean_deg,color=clr,lw=1 if name=='006B' else .55)
    a.plot([59.99,65],[shift,shift],color='#a94b00',lw=2.4)
    a.set(xlim=(9.99,65),ylim=lim,yticks=ticks,xticks=[10,20,30,40,50,60,65],ylabel='Roll change (°)')
    a.set_title(title,loc='left',color=ink,weight='bold',fontsize=12,pad=10)
    a.set_title(f'Final 5 s mean   {shift:+.3f}°',loc='right',color='#a94b00',weight='bold',fontsize=12,pad=10)
    a.spines[:].set_visible(False)
    a.tick_params(length=0,pad=7,colors=muted)
    a.grid(axis='y',lw=.65,color=grid)
    a.axhline(0,color=muted,ls='--',lw=.9)
    a.set_axisbelow(True)
detail.set_xlabel('Time since recording began (s)',color=muted,labelpad=8)
fig.savefig(plots/'no_motion_control.png',dpi=165)
plt.close(fig)
