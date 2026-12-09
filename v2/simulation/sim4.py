"""Mic clock line sweep (python3 v2/simulation/sim4.py): total source resistance (Teensy pad driver + R20) vs edge time and over/undershoot at the mics."""
import os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def clock(rtot, zc, cl, tr=1e-9):
    per = 312.5e-9
    open("k.cir", "w").write(f"""* clk
Vs src 0 PULSE(0 3.3 5n {tr} {tr} {per/2-tr} {per})
Rs src pin {rtot}
Cpin pin 0 4p
T1 pin 0 b 0 Z0=90 TD=0.49n
Cj b 0 1.5p
T2 b 0 c 0 Z0={zc} TD=0.72n
Cl c 0 {cl}
.control
tran 10p 1.3u 0 10p
wrdata k.txt v(c)
quit
.endc
.end
""")
    subprocess.run(["ngspice", "-b", "k.cir"], capture_output=True)
    d = np.loadtxt("k.txt"); t, v = d[:, 0], d[:, 1]; m = t > 0.6e-6; t, v = t[m], v[m]
    up = np.where((v[:-1] < 1.65) & (v[1:] >= 1.65))[0]
    i = up[0]; w = (t > t[i] - 30e-9) & (t < t[i] + 140e-9); tw, vw = t[w], v[w]
    t10 = tw[np.argmax(vw >= 0.33)]; t90 = tw[np.argmax(vw >= 2.97)]
    hi = vw[(tw > t[i]) & (tw < t[i] + 150e-9)]
    rec = np.any(np.diff((hi > 2.31).astype(int)) == -1)   # drops back below VIH(0.7 VDD) after crossing it
    return (t90 - t10) * 1e9, v.max(), v.min(), rec
print("Rtot  | rise 10-90% ns (min-max) | peak V max | lowest V | re-cross VIH")
for rtot in (25, 40, 55, 70, 90, 110, 150):
    rs = [clock(rtot, zc, cl) for zc in (100, 150) for cl in (8e-12, 12e-12, 20e-12)]
    r12 = [clock(rtot, zc, 12e-12) for zc in (100, 150)]
    print(f"{rtot:4d}  | {min(r[0] for r in rs):.1f}-{max(r[0] for r in rs):.1f} (12 pF: {max(r[0] for r in r12):.1f})"
          f" | {max(r[1] for r in rs):.2f} | {min(r[2] for r in rs):+.2f} | {'YES' if any(r[3] for r in rs) else 'no'}")
for f in ("k.cir", "k.txt"): os.remove(f)
