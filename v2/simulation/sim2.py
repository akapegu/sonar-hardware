import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen import *
import numpy as np
rows=[]
for ro in [20,40,80]:
  for riso in [0,10,22,47,100]:
    # small fast step injected directly at A(+) through the coupling network: 20 mV step at t=1us
    src="Vdac dac 0 PULSE(0 0.02 1u 1n 1n 10u 30u)"
    run(netlist(riso=riso, ro=ro, extra=src, rf=0.001, cf=1e-15), """tran 0.5n 6u 0 0.5n
wrdata step.txt v(aout) v(spkp)-v(spkn)
quit""")
    d=np.loadtxt('step.txt'); t=d[:,0]; va=d[:,1]; vd=d[:,3]
    m=t>1e-6; va=va[m]-va[m][0]; vd=vd[m]; t2=t[m]
    final=va[-200:].mean()
    ov = (va.max()-final)/abs(final)*100 if final!=0 else 0
    # ringing: count zero crossings of (va-final) after peak in first 3us
    e=va-final; zc=np.sum(np.diff(np.sign(e[t2<4e-6]))!=0)
    # AC: closed-loop dac -> diff
    out=run(netlist(riso=riso, ro=ro, extra="Vdac dac 0 DC 0 AC 1", rf=0.001, cf=1e-15), """ac dec 50 1k 100Meg
wrdata ac.txt vdb(spkp,spkn)
quit""")
    a=np.loadtxt('ac.txt'); f=a[:,0]; g=a[:,1]
    ref=np.interp(30e3,f,g); peak=g.max()-ref; fpk=f[np.argmax(g)]
    g55=np.interp(55e3,f,g)-ref
    rows.append((ro,riso,ov,zc,peak,fpk,g55))
    print(f"Ro={ro:3d} Riso={riso:3d}: step overshoot {ov:6.1f}%  ringing crossings {zc:3d} | AC peaking {peak:5.1f} dB @ {fpk/1e6:6.2f} MHz | 55k vs 30k {g55:+.2f} dB")
