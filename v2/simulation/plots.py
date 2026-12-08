import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen import *
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(15,4.2))
for riso,c in [(0,'#c0392b'),(47,'#1f6feb')]:
    run(netlist(riso=riso, ro=40, extra="Vdac dac 0 PULSE(0 0.02 1u 1n 1n 10u 30u)", rf=0.001, cf=1e-15), "tran 0.5n 4u 0 0.5n\nwrdata step.txt v(aout)\nquit")
    d=np.loadtxt('step.txt'); t=d[:,0]; v=d[:,1]; v=(v-v[0])*1e3
    ax[0].plot((t-1e-6)*1e6, v, c, label=f"{riso} Ω")
    run(netlist(riso=riso, ro=40, extra="Vdac dac 0 DC 0 AC 1", rf=0.001, cf=1e-15), "ac dec 50 1k 100Meg\nwrdata ac.txt vdb(spkp,spkn)\nquit")
    a=np.loadtxt('ac.txt'); ax[1].semilogx(a[:,0], a[:,1], c, label=f"{riso} Ω")
ax[0].set(title="Step response (amp A output)", xlabel="µs", ylabel="mV", xlim=(-0.2,3)); ax[0].legend(title="Isolation resistor")
ax[1].set(title="Frequency response to speaker", xlabel="Hz", ylabel="dB", ylim=(-30,30)); ax[1].axvspan(20e3,55e3,color='#2ecc71',alpha=.15,label="chirp band"); ax[1].legend()
d=np.loadtxt('chirp.txt'); t=d[:,0]; m=(t>0.3e-3)&(t<2e-3)
ax[2].plot(t[m]*1e3, d[m,1], '#1f6feb', lw=.4); ax[2].set(title="20→55 kHz chirp across speaker (47 Ω)", xlabel="ms", ylabel="V (differential)")
for a in ax: a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('driver_sim.png', dpi=130)
