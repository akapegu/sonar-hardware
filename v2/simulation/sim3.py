"""Extra checks for the PCB order (ngspice): speaker tolerance, power-up, bias network, mic clock line.

  python3 v2/simulation/sim3.py      -> prints the tables used in README section 9, writes sim3.png
"""
import os
import re

import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen import netlist, run  # noqa: E402

T = 2e-3
CHIRP = f"Bdac dac 0 V = 2.08*sin(2*3.14159265*(22e3*time + 0.5*(55e3-22e3)/{T}*time*time))"
res = {}

# ---------------------------------------------------------------- A. speaker capacitance 7 / 9 / 11 nF
print("A. Speaker capacitance spread (chirp 22-55 kHz at 0.7 FS; step 20 mV)")
rowsA = []
for c in (7e-9, 9e-9, 11e-9):
    run(netlist(cspk=c, extra=CHIRP), f"""tran 50n {T + 0.5e-3} 0 50n
wrdata a.txt v(spkp)-v(spkn) (v(aout)-v(spkp))/47 v(aout)
quit""")
    d = np.loadtxt("a.txt"); t = d[:, 0]; m = (t > 0.3e-3) & (t < T)
    vp, ip, lo, hi = np.max(np.abs(d[m, 1])), 1e3 * np.max(np.abs(d[m, 3])), d[m, 5].min(), d[m, 5].max()
    ovs = []
    for ro in (20, 80):
        run(netlist(riso=47, ro=ro, cspk=c, extra="Vdac dac 0 PULSE(0 0.02 1u 1n 1n 10u 30u)", rf=0.001, cf=1e-15),
            """tran 0.5n 6u 0 0.5n
wrdata s.txt v(aout)
quit""")
        s = np.loadtxt("s.txt"); ts = s[:, 0]; va = s[ts > 1e-6, 1]; va = va - va[0]
        fin = va[-200:].mean(); ovs.append((va.max() - fin) / abs(fin) * 100)
    rowsA.append((c, vp, ip, lo, hi, max(ovs)))
    print(f"  {c * 1e9:4.0f} nF: {vp:.2f} Vp across speaker, {ip:.1f} mA peak, op-amp out {lo:.2f}..{hi:.2f} V, "
          f"step overshoot <= {max(ovs):.1f} %")
res["A"] = rowsA

# ---------------------------------------------------------------- B. power-up (USB 0 -> 5 V in 1 ms, DAC silent)
print("B. Power-up: USB 0 -> 5 V in 1 ms, DAC output 0 V")
net = netlist(extra="Vdac dac 0 DC 0")
net = net.replace("Vusb vusb 0 DC 5", "Vusb vusb 0 PWL(0 0 1m 5)")
net = re.sub(r"^\.nodeset.*$", "", net, flags=re.M)
run(net, """tran 20u 1.5 0 20u uic
wrdata p.txt v(spkp)-v(spkn) v(vmid) v(ap) v(aout) v(bout)
quit""")
p = np.loadtxt("p.txt"); tp = p[:, 0]; vsp = p[:, 1]
k = np.argmax(np.abs(vsp))
settle = tp[np.where(np.abs(vsp) > 0.05)[0][-1]] if np.any(np.abs(vsp) > 0.05) else 0
res["B"] = (vsp[k], tp[k], settle)
print(f"  peak {vsp[k]:+.2f} V across the speaker at t = {tp[k] * 1e3:.0f} ms (a slow sub-audio step), "
      f"below 50 mV after {settle * 1e3:.0f} ms; VMID final {p[-1, 3]:.2f} V")

# ---------------------------------------------------------------- C. bias network (if fitted later)
print("C. Bias option: 470 nF DC blocks in R9B/R10B, 1 M to VBIAS = 10 V and to GND")


def bridge_ac(bias):
    for f in ("c.txt",):
        if os.path.exists(f):
            os.remove(f)
    blk = "Cblk1 x1 spkp 470n\nCblk2 x2 spkn 470n\nRbias1 spkp vbias 1Meg\nRbias2 spkn 0 1Meg\nVbias vbias 0 DC 10" if bias else \
        "Rx1 x1 spkp 0.001\nRx2 x2 spkn 0.001"
    n = netlist(extra="Vdac dac 0 DC 0 AC 1")
    n = n.replace("Riso1 aout spkp", "Riso1 aout x1").replace("Riso2 bout spkn", "Riso2 bout x2")
    n += blk + "\n"
    run(n, """ac dec 40 10 1Meg
wrdata c.txt vdb(spkp,spkn)
quit""")
    a = np.loadtxt("c.txt")
    return a[:, 0], a[:, 1]


f0, g0 = bridge_ac(False)
f1, g1 = bridge_ac(True)
diffs = {fr: np.interp(fr, f1, g1) - np.interp(fr, f0, g0) for fr in (22e3, 40e3, 55e3)}
low = f1 < 1e3
fhp = f1[low][np.argmin(np.abs(g1[low] - (np.interp(1e3, f1, g1) - 3)))]
res["C"] = (diffs, fhp)
print("  signal change with bias fitted: " + ", ".join(f"{fr / 1e3:.0f} kHz {d:+.2f} dB" for fr, d in diffs.items())
      + ("; low-frequency -3 dB point below 10 Hz (sweep start)" if fhp <= f1[0] * 1.01 else f"; low-frequency corner ~{fhp:.1f} Hz"))
n = netlist(extra="Vdac dac 0 DC 0")
n = n.replace("Riso1 aout spkp", "Riso1 aout x1").replace("Riso2 bout spkn", "Riso2 bout x2")
if os.path.exists("cb.txt"):
    os.remove("cb.txt")
n += "Cblk1 x1 spkp 470n\nCblk2 x2 spkn 470n\nRbias1 spkp vbias 1Meg\nRbias2 spkn 0 1Meg\nVbias vbias 0 PWL(0 0 1m 10)\n"
run(n, """tran 1m 3 0 1m
wrdata cb.txt v(spkp)-v(spkn) v(spkp)
quit""")
cb = np.loadtxt("cb.txt")
t90 = cb[np.where(cb[:, 1] > 9.0)[0][0], 0] if np.any(cb[:, 1] > 9.0) else float("nan")
res["C2"] = (cb[-1, 1], t90)
print(f"  DC across speaker settles to {cb[-1, 1]:.2f} V (90 % after {t90:.2f} s); max on either pad {cb[:, 3].max():.1f} V")

# ---------------------------------------------------------------- D. mic clock line
print("D. Mic clock 3.2 MHz: Teensy pin -> R20 -> 75 mm board trace -> 152 mm JST cable -> 2 mics")


def clock(rs, rdrv, zc, cl, tr=1e-9):
    per = 312.5e-9
    n = f"""* PDM clock line
Vs src 0 PULSE(0 3.3 5n {tr} {tr} {per / 2 - tr} {per})
Rdrv src pin {rdrv}
Cpin pin 0 4p
R20 pin a {rs if rs > 0 else 0.001}
T1 a 0 b 0 Z0=90 TD=0.49n
Cj1 b 0 1.5p
T2 b 0 c 0 Z0={zc} TD=0.72n
Cl c 0 {cl}
.control
tran 10p 1.3u 0 10p
wrdata d.txt v(c)
quit
.endc
.end
"""
    open("d.cir", "w").write(n)
    import subprocess
    subprocess.run(["ngspice", "-b", "d.cir"], capture_output=True, text=True, check=True)
    d = np.loadtxt("d.txt"); t, v = d[:, 0], d[:, 1]
    m = t > 0.6e-6
    t, v = t[m], v[m]
    # one rising edge
    i50 = np.where((v[:-1] < 1.65) & (v[1:] >= 1.65))[0][0]
    w = (t > t[i50] - 30e-9) & (t < t[i50] + 120e-9)
    tw, vw = t[w], v[w]
    t10 = tw[np.where(vw >= 0.33)[0][0]]; t90 = tw[np.where(vw >= 2.97)[0][0]]
    # The minimum AFTER a rising edge misses negative excursions at the falling edge.
    # Check both half-cycles. Report full-waveform extremes separately from recrossings.
    down = (t > t[i50] + per * 0.4) & (t < t[i50] + per * 0.9)
    td, vd = t[down], v[down]
    fall = td[np.flatnonzero(vd <= 0.33)[0]] - td[np.flatnonzero(vd <= 2.97)[0]]
    recross = any(np.any(np.diff((vw > level).astype(int)) < 0) or
                  np.any(np.diff((vd > level).astype(int)) > 0) for level in (0.99, 2.31))
    # duty cycle at VDD/2 over several periods
    up = t[np.where((v[:-1] < 1.65) & (v[1:] >= 1.65))[0]]; dn = t[np.where((v[:-1] > 1.65) & (v[1:] <= 1.65))[0]]
    dn = dn[dn > up[0]]
    duty = np.mean((dn[:len(up) - 1] - up[:len(up) - 1]) / np.diff(up)) * 100
    return (t90 - t10) * 1e9, fall * 1e9, v.min(), v.max(), duty, (tw, vw, td, vd), recross


rowsD = []
for rs in (0, 22, 33, 47):
    corners = [clock(rs, rd, z, c) for rd in (25, 50) for z in (100, 150) for c in (8e-12, 20e-12)]
    rise, fall, vmin, vmax, duty, _, recross = zip(*corners)
    ok = (min(vmin) >= -0.3 and max(vmax) <= 3.6 and max(rise + fall) <= 3 and
          min(duty) >= 48 and max(duty) <= 52 and not any(recross))
    rowsD.append((rs, min(rise), max(rise), min(fall), max(fall), min(vmin), max(vmax), ok))
    print(f"  R20 = {rs:2d} R: rise {min(rise):.2f}-{max(rise):.2f} ns, fall {min(fall):.2f}-{max(fall):.2f} ns, "
          f"range {min(vmin):+.2f} to {max(vmax):.2f} V, threshold re-crossing: {'YES' if any(recross) else 'no'}, "
          f"duty {min(duty):.1f}-{max(duty):.1f} %, Knowles interface limits: {'PASS' if ok else 'REVIEW'}")
res["D"] = rowsD

# ---------------------------------------------------------------- plot
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
ax[0].plot(tp * 1e3, vsp, color="#2a6fdb", lw=1.6)
ax[0].set(title="Power-up: voltage across speaker", xlabel="time (ms)", ylabel="V(SPK+) - V(SPK-)  (V)")
ax[0].grid(alpha=0.3)
ax[1].semilogx(f0, g0, label="no bias (as built)", color="#2a6fdb", lw=1.6)
ax[1].semilogx(f1, g1, label="bias fitted (470 nF + 1 M)", color="#e07b00", lw=1.6, ls="--")
ax[1].axvspan(22e3, 55e3, color="0.9")
ax[1].set(title="DAC to speaker, with and without bias", xlabel="Hz", ylabel="dB", ylim=(-40, 10))
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
for rs, col in ((0, "#999999"), (33, "#2a6fdb"), (47, "#e07b00")):
    r = clock(rs, 25, 150, 8e-12)
    tw, vw, td, vd = r[5]
    ax[2].plot((tw - tw[0]) * 1e9 - 30, vw, label=f"R20 = {rs} R", color=col, lw=1.5)
    ax[2].plot((td - tw[0]) * 1e9 - 30 - 156.25, vd, color=col, lw=1.2, ls="--")
for limit in (-0.3, 3.6):
    ax[2].axhline(limit, color="k", lw=0.8, ls=":")
ax[2].set(title="Mic clock · rise and fall (25 Ω, 150 Ω cable, 8 pF)", xlim=(-5, 30), xlabel="ns from rising edge or half-cycle later", ylabel="V")
ax[2].legend(fontsize=8); ax[2].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("sim3.png", dpi=120)
for f in ("a.txt", "s.txt", "p.txt", "c.txt", "cb.txt", "d.txt", "d.cir"):
    if os.path.exists(f):
        os.remove(f)
print("wrote sim3.png")
