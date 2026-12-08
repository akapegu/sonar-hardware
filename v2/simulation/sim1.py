import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen import *
import numpy as np
# 1) chirp transient 20->55 kHz, 2 ms, 0.7 FS (2.08 Vp)
T=2e-3
src = f"Bdac dac 0 V = 2.08*sin(2*3.14159265*(20e3*time + 0.5*(55e3-20e3)/{T}*time*time))"
out = run(netlist(extra=src), f"""tran 50n {T+0.5e-3} 0 50n
wrdata chirp.txt v(spkp)-v(spkn) (v(aout)-v(spkp))/47 v(aout) v(bout) i(Vusb)
quit""")
d=np.loadtxt('chirp.txt'); t=d[:,0]; vd=d[:,1]; i=d[:,3]; va=d[:,5]; vb=d[:,7]; iu=d[:,9]
m=(t>0.3e-3)&(t<T)   # after coupling settles
print("chirp: peak diff V = %.2f Vp, peak op-amp current = %.1f mA, aout range %.2f..%.2f V, USB current avg %.1f mA"%(
  np.max(np.abs(vd[m])), 1e3*np.max(np.abs(i[m])), va[m].min(), va[m].max(), -1e3*iu[m].mean()))
