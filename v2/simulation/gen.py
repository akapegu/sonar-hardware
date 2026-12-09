import subprocess, numpy as np, sys
def opamp(name, inp, inn, out, vcc="vcc", ro=40):
    # behavioural OPA4350-like: GBW 38 MHz, SR 22 V/us, Aol 120 dB, 2nd pole 80 MHz, RRO with 50 mV headroom, Ro open-loop
    return f"""
B{name}1 0 {name}n1 I = 0.022*tanh(0.2388*(V({inp})-V({inn}))/0.022)
R{name}1 {name}n1 vmidref 4.19e6
C{name}1 {name}n1 vmidref 1n
B{name}2 {name}n2 0 V = min(max(V({name}n1), 0.05), V({vcc})-0.05)
R{name}2 {name}n2 {name}n3 1k
C{name}2 {name}n3 0 1.99p
B{name}3 {name}n4 0 V = V({name}n3)
R{name}o {name}n4 {out} {ro}
"""
def netlist(riso=47, ro=40, cspk=9e-9, analysis="tran", amp=2.08, extra="", rf=470, cf=2.2e-9):
    n = f"""* bridge driver
Vusb vusb 0 DC 5
Rusb vusb vcc 0.3
Cdec1 vcc 0 10u
Cdec2 vcc 0 0.1u
Vmidref vmidref 0 DC 2.5
* Vmid divider
Rd1 vcc vmid 10k
Rd2 vmid 0 10k
Cmid vmid 0 10u
* DAC output (ideal) + datasheet RC filter
{extra}
Rf dac dacf {rf}
Cf dacf 0 {cf}
Cin dacf ap 1u
Rb ap vmid 100k
* amp A buffer
{opamp('A','ap','aout','aout',ro=ro)}
* amp B inverter
Ri aout bn 10k
Rfb bn bout 10k
{opamp('B','vmid','bn','bout',ro=ro)}
Riso1 aout spkp {riso if riso>0 else 0.001}
Riso2 bout spkn {riso if riso>0 else 0.001}
Cspk spkp spkn {cspk}
Respk spkp spkn 1G
* starting guess for the DC solve: everything sits at mid-rail. Without it ngspice 47
* fails gmin/source stepping and the transient starts from a wrong state (VMID 1.78 V).
* rshunt: 1 TOhm from every node to ground (negligible); needed for the AC runs' DC solve.
.option rshunt=1e12
.nodeset v(vmid)=2.5 v(ap)=2.5 v(aout)=2.5 v(bout)=2.5 v(bn)=2.5 v(an1)=2.5 v(bn1)=2.5 v(an3)=2.5 v(bn3)=2.5
"""
    return n
def run(net, ctl):
    open('c.cir','w').write(net + "\n.control\n" + ctl + "\n.endc\n.end\n")
    r = subprocess.run(['ngspice','-b','c.cir'],capture_output=True,text=True)
    return r.stdout + r.stderr
