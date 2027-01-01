#!/usr/bin/env python3
"""Movement events in a cued sonar capture (tools/sonar_capture.py --cues ...).

For each of the four paths: average the echo profile over 50 ms, take its change over 0.3 s
(3-30 cm extra path, relative to the direct peak), and list the peak that follows each cue.
Drift-free, unlike the change-vs-start view.

Usage:  python v2/tools/sonar_events.py captures/sonar_<time>.npz     -> ..._events.png
"""
import sys, numpy as np
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import sonar_capture as sc
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fn=sys.argv[1]; d=np.load(fn); tags=d['tags']; words=d['words']; cues=list(zip(d['cue_t'],d['cue_w']))
mask=tags[:,4]; spp=512; on=np.where(mask>0)[0]; s0=(on[0]+40)*spp; s1=(on[-1]-10)*spp; n_fr=(s1-s0)//1000
t0=s0/200000; x=[sc.pdm_to_200k(words[m::2]) for m in range(2)]
fig,ax=plt.subplots(4,1,figsize=(14,12),sharex=True)
k=0
for m in (1,0):
  for b in (1,2):
    y=sc.matched(x[m],sc.chirp_ref(*sc.BANDS[b]))
    fr=y[s0:s0+n_fr*1000].reshape(n_fr,1000); dpk=int(np.argmax(np.abs(fr).mean(0)))
    P=np.stack([y[s0+dpk+i+1000*np.arange(n_fr-1)] for i in range(-20,280)],1)
    Ps=uniform_filter1d(P.real,10,axis=0)+1j*uniform_filter1d(P.imag,10,axis=0)
    L=60; D=np.full(len(Ps),1e-9); D[L:]=np.sqrt((np.abs(Ps[L:,30:200]-Ps[:-L,30:200])**2).mean(1))
    ref=np.abs(P[:,20]).mean(); e=uniform_filter1d(20*np.log10(D/ref+1e-9),20); t=t0+np.arange(len(Ps))/200
    ok=t>t0+0.5; pk,_=find_peaks(np.where(ok,e,-99),prominence=3,distance=100)
    still=np.median(e[(t>t0+0.5)&(t<cues[0][0])])
    lags=[]
    for tc,w in cues:
        c=[t[i]-tc for i in pk if 0.5<=t[i]-tc<=2.0]
        lags.append(f"{min(c):.1f}" if c else "-")
    nm=f"spk{b}->mic{m+1}"
    print(f"{nm}: still {still:.1f} dB; peak after each cue (s): {' '.join(lags)}; peak heights above still: " + ' '.join(f"{e[i]-still:.0f}" for i in pk if any(0.5<=t[i]-tc<=2.0 for tc,_ in cues)))
    ax[k].plot(t[ok],e[ok]); ax[k].plot(t[pk],e[pk],"kx"); ax[k].set_ylim(still-10, e[ok].max()+5)
    for tc,w in cues: ax[k].axvline(tc,color='r' if w=='open' else 'c',ls='--'); ax[k].text(tc,ax[k].get_ylim()[1],w,fontsize=8,va='top')
    ax[k].set_title(f'{nm}: movement (change over 0.3 s), dB vs direct'); ax[k].grid(alpha=.3); k+=1
ax[-1].set_xlabel('recording time (s)'); fig.tight_layout(); out=fn.replace('.npz','_events.png'); fig.savefig(out,dpi=75); print('saved',out)
