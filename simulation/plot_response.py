"""Optional comparison plot. Install matplotlib, then run python plot_response.py."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from leveling import PRESETS, simulate, BAND, START, RISE

ink,muted='#122d41','#526a7d'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':muted,
                     'xtick.color':muted,'ytick.color':muted})
fig,ax=plt.subplots(figsize=(10,5.1))
fig.subplots_adjust(left=.085,right=.81,bottom=.16,top=.73)
fig.text(.083,.916,'LEVELING LAB     /     V6.1                                    SIMULATION    •    100 Hz',size=10,color=muted,weight='bold')
fig.text(.083,.804,'How the platform responds to a 5° frame tilt',size=21,weight='bold')
ax.axhspan(-BAND,BAND,color='#ddf4ec')
ax.axvspan(START,START+RISE,color='#eef2f7',zorder=-1)
ax.set(xlim=(0,2.5),ylim=(-.45,5.42),ylabel='Platform pitch (°)',xlabel='Time (s)')
ax.spines[:].set_visible(False)
ax.grid(axis='y',color='#d4e0e9',lw=.7)
ax.tick_params(length=0,pad=6)
for mode,color in zip(PRESETS,['#99511c','#275bc4','#8a4b92','#007968']):
    rows=simulate(5,*PRESETS[mode])
    x,y=zip(*[(r[0],r[2]) for r in rows])
    ax.plot(x,y,color=color,lw=2.4,linestyle='--' if mode=='PD' else '-')
    pos={'Off':5,'P':1.91,'PD':1.40,'PID':0.02}[mode]
    if mode in ['P','PD']:
        ax.plot([2.4,2.51],[1.6667,pos],lw=1.2,color=color,clip_on=False)
    ax.text(2.55,pos,mode+'   '+format(abs(y[-1]),'.2f')+'°',color=color,va='center',weight='bold',size=11)
ax.text(.94,4.14,'The frame stays tilted after 0.5 s.',color=muted,size=11)
ax.text(1.41,.42,'Target band ±0.25°',color='#087367',size=10)
fig.savefig(Path(__file__).with_name('leveling_response.png'),dpi=155)
