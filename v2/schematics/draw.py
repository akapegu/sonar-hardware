"""Draws the v2 schematics (from v2/README.md section 4) as SVG and one HTML page.

No dependencies: python3 v2/schematics/draw.py  ->  v2/schematics/*.svg + index.html
These are reference drawings for entering the design into EasyEDA, not a netlist.
Dashed grey = DNP (footprint only, not fitted).
"""
import os, html
HERE = os.path.dirname(os.path.abspath(__file__))

class S:
    def __init__(s, w, h):
        s.w, s.h, s.e = w, h, []
    # primitives
    def _st(s, dnp): return ' class="dnp"' if dnp else ''
    def wire(s, *p, dnp=False):
        s.e.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in p)}"{s._st(dnp)}/>')
    def dot(s, x, y): s.e.append(f'<circle cx="{x}" cy="{y}" r="3" class="dot"/>')
    def text(s, x, y, t, a="middle", size=12, cls=""):
        c = f' class="{cls}"' if cls else ''
        s.e.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{size}"{c}>{html.escape(t)}</text>')
    def rect(s, x, y, w, h, dnp=False, cls="box"):
        s.e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}{" dnp" if dnp else ""}"/>')
    # parts: (x, y) is the start terminal, L the total length
    def res(s, x, y, o, name, val, L=60, dnp=False):
        b = 36; ld = (L - b) / 2; pts = []
        for i in range(7):
            t = ld + b * i / 6; off = 0 if i in (0, 6) else (6 if i % 2 else -6)
            pts.append((x + t, y + off) if o == "h" else (x + off, y + t))
        if o == "h":
            s.wire((x, y), (x + ld, y), dnp=dnp); s.wire(*pts, dnp=dnp); s.wire((x + L - ld, y), (x + L, y), dnp=dnp)
            s.text(x + L / 2, y - 11, name, size=11, cls="ref"); s.text(x + L / 2, y + 20, val, size=11)
        else:
            s.wire((x, y), (x, y + ld), dnp=dnp); s.wire(*pts, dnp=dnp); s.wire((x, y + L - ld), (x, y + L), dnp=dnp)
            s.text(x + 12, y + L / 2 - 2, name, a="start", size=11, cls="ref"); s.text(x + 12, y + L / 2 + 12, val, a="start", size=11)
        return (x + L, y) if o == "h" else (x, y + L)
    def cap(s, x, y, o, name, val, L=40, dnp=False):
        g = 6; ld = (L - g) / 2
        if o == "h":
            s.wire((x, y), (x + ld, y), dnp=dnp); s.wire((x + ld, y - 10), (x + ld, y + 10), dnp=dnp)
            s.wire((x + ld + g, y - 10), (x + ld + g, y + 10), dnp=dnp); s.wire((x + ld + g, y), (x + L, y), dnp=dnp)
            s.text(x + L / 2, y - 15, name, size=11, cls="ref"); s.text(x + L / 2, y + 24, val, size=11)
            return (x + L, y)
        s.wire((x, y), (x, y + ld), dnp=dnp); s.wire((x - 10, y + ld), (x + 10, y + ld), dnp=dnp)
        s.wire((x - 10, y + ld + g), (x + 10, y + ld + g), dnp=dnp); s.wire((x, y + ld + g), (x, y + L), dnp=dnp)
        s.text(x + 14, y + L / 2 - 2, name, a="start", size=11, cls="ref"); s.text(x + 14, y + L / 2 + 12, val, a="start", size=11)
        return (x, y + L)
    def gnd(s, x, y, dnp=False):
        s.wire((x, y), (x, y + 8), dnp=dnp)
        for i, w in enumerate((8, 5, 2)):
            s.wire((x - w, y + 8 + 3 * i), (x + w, y + 8 + 3 * i), dnp=dnp)
    def rail(s, x, y, name, dnp=False):
        s.wire((x, y), (x, y - 10), dnp=dnp); s.wire((x - 8, y - 10), (x + 8, y - 10), dnp=dnp)
        s.text(x, y - 15, name, size=11, cls="net")
    def net(s, x, y, name, side="r"):
        """Net label. side = which way the label sits from the wire end (r, l)."""
        if side == "r":
            s.wire((x, y), (x + 8, y)); s.text(x + 11, y + 4, name, a="start", size=11, cls="net")
        else:
            s.wire((x, y), (x - 8, y)); s.text(x - 11, y + 4, name, a="end", size=11, cls="net")
    def opamp(s, x, y, name, sub="", below=False):
        """Triangle, left edge x, centre y. Returns (minus, plus, out)."""
        s.e.append(f'<polygon points="{x},{y-35} {x},{y+35} {x+70},{y}" class="box"/>')
        s.text(x + 9, y - 11, "−", size=14); s.text(x + 9, y + 20, "+", size=14)
        if below:
            s.text(x + 30, y + 50, name, size=11, cls="ref")
            if sub: s.text(x + 30, y + 64, sub, size=10, cls="sub")
        else:
            s.text(x + 30, y - 40, name, size=11, cls="ref")
            if sub: s.text(x + 30, y + 50, sub, size=10, cls="sub")
        return (x, y - 15), (x, y + 15), (x + 70, y)
    def ic(s, x, y, w, left, right, name, part, pitch=28):
        n = max(len(left), len(right)); h = pitch * (n + 1)
        s.rect(x, y, w, h); s.text(x + w / 2, y - 22, name, size=12, cls="ref"); s.text(x + w / 2, y - 8, part, size=11, cls="sub")
        pins = {}
        for i, (num, nm) in enumerate(left):
            py = y + pitch * (i + 1); s.wire((x - 20, py), (x, py))
            s.text(x - 4, py - 4, str(num), a="end", size=9, cls="sub"); s.text(x + 5, py + 4, nm, a="start", size=11)
            pins[nm] = (x - 20, py)
        for i, (num, nm) in enumerate(right):
            py = y + pitch * (i + 1); s.wire((x + w, py), (x + w + 20, py))
            s.text(x + w + 4, py - 4, str(num), a="start", size=9, cls="sub"); s.text(x + w - 5, py + 4, nm, a="end", size=11)
            pins[nm] = (x + w + 20, py)
        return pins
    def block(s, x, y, w, h, lines, dnp=False, cls="box"):
        s.rect(x, y, w, h, dnp=dnp, cls=cls)
        for i, t in enumerate(lines):
            s.text(x + w / 2, y + h / 2 + (i - (len(lines) - 1) / 2) * 15 + 4, t, size=12 if i == 0 else 11,
                   cls="ref" if i == 0 else "sub")
    def svg(s, label, dx=0):
        return (f'<svg viewBox="0 0 {s.w + dx} {s.h}" role="img" aria-label="{html.escape(label)}" '
                f'xmlns="http://www.w3.org/2000/svg"><g transform="translate({dx},0)">' + "".join(s.e) + "</g></svg>")

figs = []

# ---------------------------------------------------------------- 1. system
s = S(1000, 330)
s.block(20, 130, 110, 50, ["Laptop", "USB host"])
s.wire((130, 155), (200, 155)); s.text(165, 148, "USB", size=11)
s.rect(180, 40, 470, 250, cls="group"); s.text(195, 60, "MAIN BOARD (left temple)", a="start", size=11, cls="sub")
s.block(200, 120, 120, 70, ["Teensy 4.0", "in 2×14 socket"])
s.block(370, 80, 110, 50, ["U1 PCM5102A", "DAC, 192 kHz"])
s.block(520, 80, 110, 50, ["U2 OPA4350", "2 bridge drivers"])
s.wire((320, 140), (345, 140), (345, 105), (370, 105)); s.text(345, 75, "I2S2: pins 2/3/4", size=10, cls="sub")
s.wire((480, 105), (520, 105)); s.text(500, 145, "DAC_L/R", size=10, cls="sub")
s.block(560, 160, 70, 34, ["J2", "4-pin"]); s.wire((575, 130), (575, 160))
s.block(560, 225, 70, 34, ["J1", "6-pin"])
s.wire((320, 175), (345, 175), (345, 242), (560, 242)); s.text(450, 235, "PDM clk pin 21, data pins 8 + 6", size=10, cls="sub")
s.wire((630, 177), (760, 177)); s.text(695, 170, "4-pin cable ~30 cm", size=10, cls="sub")
s.wire((630, 242), (760, 242)); s.text(695, 235, "6-pin cable ~15 cm", size=10, cls="sub")
s.block(760, 155, 210, 44, ["SPEAKER BOARD (right rim)", "SP1, SP2 UA-C0503-3T"])
s.block(760, 220, 210, 44, ["MIC BOARD (left rim)", "M1, M2 SPH0641LU4H-1"])
s.text(415, 312, "Power: USB 5 V → Teensy VIN → +5V (driver); Teensy 3.3 V → +3V3 (DAC, mics)", size=11, cls="sub")
figs.append(("1. System", "Three boards: the main board carries the Teensy, DAC and speaker driver; cables run to the speaker board and mic board.", s.svg("System block diagram")))

# ---------------------------------------------------------------- 2. DAC
s = S(1120, 740)
left = [(1, "CPVDD"), (2, "CAPP"), (3, "CPGND"), (4, "CAPM"), (5, "VNEG"), (6, "OUTL"), (7, "OUTR"), (8, "AVDD"), (9, "AGND"), (10, "DEMP")]
right = [(20, "DVDD"), (19, "DGND"), (18, "LDOO"), (17, "XSMT"), (16, "FMT"), (15, "LRCK"), (14, "DIN"), (13, "BCK"), (12, "SCK"), (11, "FLT")]
p = s.ic(470, 50, 170, left, right, "U1", "PCM5102APWR, TSSOP-20 (LCSC C107671)")
for nm, lab in (("CPVDD", "+3V3_A"), ("CAPP", "CAPP"), ("CAPM", "CAPM"), ("VNEG", "VNEG"), ("OUTL", "OUTL"), ("OUTR", "OUTR"), ("AVDD", "+3V3_A")):
    x, y = p[nm]; s.wire((x, y), (x - 40, y)); s.net(x - 40, y, lab, "l")
for nm in ("CPGND", "AGND", "DEMP"):
    x, y = p[nm]; s.wire((x, y), (x - 25, y)); s.gnd(x - 25, y)
for nm, note in (("DGND", ""), ("FMT", "I2S format"), ("SCK", "PLL from BCK"), ("FLT", "normal filter")):
    x, y = p[nm]; s.wire((x, y), (x + 25, y)); s.gnd(x + 25, y)
    if note: s.text(x + 40, y + 4, note, a="start", size=10, cls="sub")
s.text(p["DEMP"][0] - 45, p["DEMP"][1] + 4, "de-emphasis off", a="end", size=10, cls="sub")
for nm, lab in (("DVDD", "+3V3"), ("LDOO", "LDOO"), ("LRCK", "I2S_LRCK  ← Teensy pin 3"), ("DIN", "I2S_DIN  ← Teensy pin 2"), ("BCK", "I2S_BCK  ← Teensy pin 4")):
    x, y = p[nm]; s.wire((x, y), (x + 40, y)); s.net(x + 40, y, lab, "r")
x, y = p["XSMT"]; e = s.res(x, y, "h", "R3", "10 kΩ", L=60); s.net(e[0], e[1], "+3V3  (un-muted)", "r")
# bottom: output filters
s.text(30, 405, "Output filter (TI's example)", a="start", size=12, cls="ref")
for i, (o, r, c, d) in enumerate((("OUTL", "R1", "C5", "DAC_L"), ("OUTR", "R2", "C6", "DAC_R"))):
    y = 450 + i * 110; s.net(80, y, o, "l"); e = s.res(80, y, "h", r, "470 Ω", L=70)
    s.wire(e, (190, y)); s.dot(190, y); s.wire((190, y), (210, y)); s.net(210, y, d + "  → driver", "r")
    s.cap(190, y, "v", c, "2.2 nF", L=40); s.gnd(190, y + 40)
# bottom: decoupling
s.text(380, 405, "Decoupling, each pair within 2 mm of its pin", a="start", size=12, cls="ref")
caps = [("+3V3_A", "C1", "10 µF", "pin 1"), ("+3V3_A", "C2", "0.1 µF", "pin 1"), ("+3V3_A", "C7", "10 µF", "pin 8"), ("+3V3_A", "C8", "0.1 µF", "pin 8"),
        ("+3V3", "C11", "10 µF", "pin 20"), ("+3V3", "C12", "0.1 µF", "pin 20"), ("LDOO", "C9", "1 µF", "pin 18"), ("LDOO", "C10", "0.1 µF", "pin 18"), ("VNEG", "C4", "2.2 µF", "pin 5")]
for i, (n, r, v, pin) in enumerate(caps):
    x = 400 + i * 78; s.rail(x, 455, n); s.wire((x, 455), (x, 465)); s.cap(x, 465, "v", r, v, L=40); s.gnd(x, 505)
    s.text(x, 545, pin, size=10, cls="sub")
s.text(380, 590, "Charge-pump flying cap:", a="start", size=11)
s.net(560, 586, "CAPP", "l"); e = s.cap(560, 586, "h", "C3", "2.2 µF", L=50); s.net(e[0], e[1], "CAPM", "r")
s.text(380, 645, "Analog supply:", a="start", size=11)
s.net(560, 660, "+3V3", "l"); s.wire((560, 660), (600, 660)); s.dot(580, 660)
s.rect(600, 652, 40, 16, cls="box"); s.text(620, 645, "FB1  600 Ω @ 100 MHz", size=11, cls="ref")
s.wire((640, 660), (680, 660)); s.dot(660, 660); s.net(680, 660, "+3V3_A", "r")
s.wire((580, 660), (580, 700), (590, 700), dnp=True); s.res(590, 700, "h", "R_FB1 (DNP)", "0 Ω bypass", L=60, dnp=True)
s.wire((650, 700), (660, 700), (660, 660), dnp=True)
figs.append(("2. Main board: DAC", "PCM5102A in hardware mode: SCK grounded so it makes its own clock from BCK, I2S format, un-muted. Outputs go through TI's 470 Ω / 2.2 nF filter to the driver.", s.svg("DAC schematic")))

# ---------------------------------------------------------------- 3. driver
s = S(1080, 700)
s.net(40, 230, "DAC_L", "l"); e = s.res(40, 230, "h", "R18", "0 Ω (fit)", L=60)
e = s.cap(e[0], 230, "h", "C16", "1 µF X7R", L=50); s.wire(e, (200, 230)); s.dot(200, 230)
s.res(200, 230, "v", "R6", "100 kΩ", L=60); s.net(200, 290, "VMID", "l")
mi, pl, out = s.opamp(260, 215, "U2A buffer", "pins 3(+) 2(−) 1(out)")
s.wire((200, 230), pl)
s.wire(out, (350, 215)); s.dot(350, 215); s.wire((350, 215), (350, 160), (240, 160), (240, 200), mi)
s.text(350, 150, "A out", size=10, cls="net")
s.wire((350, 215), (620, 215)); e = s.res(620, 215, "h", "R9", "47 Ω", L=60); s.wire(e, (700, 215))
e = s.res(700, 215, "h", "R9B", "0 Ω (fit)*", L=60); s.wire(e, (840, 215)); s.dot(840, 215)
s.wire((350, 215), (350, 370)); e = s.res(350, 370, "h", "R7", "10 kΩ", L=60); s.wire(e, (480, 370)); s.dot(440, 370)
mi, pl, out = s.opamp(480, 385, "U2B inverter", "pins 5(+) 6(−) 7(out)", below=True)
s.wire(pl, (465, 400), (465, 450)); s.net(465, 450, "VMID", "l")
s.wire((440, 370), (440, 310), (470, 310)); e = s.res(470, 310, "h", "R8", "10 kΩ", L=60); s.wire(e, (580, 310), (580, 385))
s.wire((440, 310), (440, 255), (470, 255), dnp=True); e = s.cap(470, 255, "h", "C18 (DNP)", "10–22 pF", L=60, dnp=True); s.wire(e, (580, 255), (580, 310), dnp=True)
s.wire(out, (620, 385)); s.dot(580, 385); s.text(590, 405, "B out", a="start", size=10, cls="net")
e = s.res(620, 385, "h", "R10", "47 Ω", L=60); s.wire(e, (700, 385))
e = s.res(700, 385, "h", "R10B", "0 Ω (fit)*", L=60); s.wire(e, (840, 385)); s.dot(840, 385)
s.text(845, 205, "SPK1+", a="start", size=11, cls="net"); s.text(845, 405, "SPK1−", a="start", size=11, cls="net")
# zobel DNP
s.wire((800, 215), (800, 240), dnp=True); s.res(800, 240, "v", "R16", "10 Ω DNP", L=50, dnp=True)
s.cap(800, 295, "v", "C20", "10 nF DNP", L=40, dnp=True); s.wire((800, 290), (800, 295), dnp=True); s.wire((800, 335), (800, 385), dnp=True)
s.dot(800, 215); s.dot(800, 385)
# connector + speaker
s.wire((840, 215), (940, 215)); s.wire((840, 385), (940, 385))
s.text(890, 208, "J2-1", size=10, cls="sub"); s.text(890, 378, "J2-2", size=10, cls="sub")
s.rect(925, 170, 140, 270, cls="group"); s.text(995, 188, "speaker board", size=10, cls="sub")
s.wire((940, 215), (995, 215), (995, 280)); s.cap(995, 280, "v", "SP1", "UA-C0503-3T", L=40)
s.text(1009, 334, "≈ 9 nF piezo", a="start", size=10, cls="sub")
s.wire((995, 320), (995, 385), (940, 385)); s.text(985, 276, "(+)", a="end", size=10); s.text(985, 334, "(−)", a="end", size=10)
s.text(40, 480, "* R9B/R10B: 0 Ω fitted. Fit 47–56 Ω for more isolation, or 470 nF ≥ 25 V when adding the bias (figure 5).", a="start", size=11)
s.text(40, 498, "Channel R → speaker 2 is identical: R19, C17, R11 (100 kΩ), U2C buffer pins 10/9/8, R12/R13 + C19, U2D inverter pins 12/13/14,", a="start", size=11)
s.text(40, 514, "R14/R14B → SPK2+ (J2-3), R15/R15B → SPK2− (J2-4), Zobel R17 + C21.", a="start", size=11)
# supply inset
s.rect(30, 530, 560, 160, cls="group"); s.text(45, 550, "Supply and midpoint", a="start", size=11, cls="sub")
s.rail(90, 585, "+5V"); s.wire((90, 585), (90, 600), (210, 600)); s.dot(90, 600); s.text(90, 625, "U2 pin 4", size=11, cls="ref")
s.wire((90, 600), (90, 610))
for x, r, v in ((150, "C13", "10 µF"), (210, "C14", "0.1 µF")):
    s.dot(x, 600) if x != 210 else None; s.cap(x, 600, "v", r, v, L=40); s.gnd(x, 640)
s.text(90, 670, "U2 pin 11 → GND", a="start", size=11)
s.rail(380, 585, "+5V"); s.res(380, 585, "v", "R4", "10 kΩ", L=40); s.dot(380, 625)
s.res(380, 625, "v", "R5", "10 kΩ", L=40); s.gnd(380, 665)
s.wire((380, 625), (470, 625), (470, 630)); s.cap(470, 630, "v", "C15", "10 µF", L=34); s.gnd(470, 664)
s.wire((380, 625), (330, 625)); s.net(330, 625, "VMID (2.5 V)", "l")
figs.append(("3. Main board: speaker driver (channel L)", "Bridge driver: U2A buffers the DAC signal, U2B inverts it, so the speaker sees twice the swing with 0 V DC across it. The 47 Ω resistors keep the op-amps stable into the 9 nF speaker (simulated, section 9).", s.svg("Bridge driver schematic", dx=30)))

# ---------------------------------------------------------------- 4. Teensy + connectors
s = S(1080, 520)
p = s.ic(420, 50, 150, [("G", "GND"), (2, "2"), (3, "3"), (4, "4"), (6, "6"), (8, "8")],
         [("Vin", "VIN"), ("G", "GND "), ("3V3", "3.3V"), (21, "21")], "Teensy 4.0", "2 × 14 female headers, rows 0.6\" apart (only used pins shown)", pitch=40)
x, y = p["GND"]; s.wire((x, y), (x - 25, y)); s.gnd(x - 25, y)
for nm, lab in (("2", "I2S_DIN"), ("3", "I2S_LRCK"), ("4", "I2S_BCK")):
    x, y = p[nm]; s.wire((x, y), (x - 60, y)); s.net(x - 60, y, lab + "  → U1", "l")
for nm, lab in (("8", "PDM_DATA1  (mic 1)"), ("6", "PDM_DATA2  (mic 2)")):
    x, y = p[nm]; s.wire((x, y), (x - 60, y)); s.net(x - 60, y, lab, "l")
x, y = p["VIN"]; s.wire((x, y), (x + 40, y)); s.net(x + 40, y, "+5V  (USB; keep VUSB–VIN pad joined)", "r")
x, y = p["GND "]; s.wire((x, y), (x + 25, y)); s.gnd(x + 25, y)
x, y = p["3.3V"]; s.wire((x, y), (x + 40, y)); s.net(x + 40, y, "+3V3", "r")
x, y = p["21"]; e = s.res(x, y, "h", "R20", "33 Ω, at the pin", L=70); s.net(e[0], e[1], "PDM_CLK", "r")
s.text(495, 345, "pin 21 = SAI1 BCLK, 8 = RX_DATA0, 6 = RX_DATA1 (as v1)", size=10, cls="sub")
# connectors
for jx, name, part, pins in ((120, "J1 (mics)", "SM06B-SRSS-TB", ["+3V3", "GND", "PDM_CLK", "GND", "PDM_DATA1", "PDM_DATA2"]),
                             (720, "J2 (speakers)", "SM04B-SRSS-TB", ["SPK1+", "SPK1−", "SPK2+", "SPK2−"])):
    s.rect(jx, 390, 34 * len(pins) + 20, 30); s.text(jx + (34 * len(pins) + 20) / 2, 380, f"{name}  {part}", size=11, cls="ref")
    for i, n in enumerate(pins):
        px = jx + 27 + 34 * i; s.text(px, 410, str(i + 1), size=10, cls="sub"); s.wire((px, 420), (px, 435))
        if n == "GND": s.gnd(px, 435)
        else: s.e.append(f'<text x="{px}" y="442" font-size="10" class="net" transform="rotate(60 {px} 442)">{html.escape(n)}</text>')
figs.append(("4. Main board: Teensy socket and connectors", "The Teensy plugs into two 14-pin female headers. The mic clock has 33 Ω at the pin (series termination, checked by simulation); the mic data lines go straight to the pins (the mic is the driver, so a resistor here would do nothing).", s.svg("Teensy and connectors")))

# ---------------------------------------------------------------- 5. bias (DNP)
s = S(1080, 420)
s.text(30, 30, "Everything in this figure is DNP: footprints only, fitted later if output is too low.", a="start", size=12, cls="ref")
s.rail(60, 110, "+5V", dnp=True); s.wire((60, 110), (60, 120), (90, 120), dnp=True)
s.block(90, 90, 210, 60, ["Boost 5 V → 10 V", "TPS61040 / TLV61046A + L, D, divider"], dnp=True)
s.wire((300, 120), (330, 120), dnp=True); e = s.res(330, 120, "h", "R_F", "10 kΩ", L=60, dnp=True); s.wire(e, (430, 120), dnp=True); s.dot(430, 120)
s.cap(430, 120, "v", "C_F", "1 µF", L=40, dnp=True); s.gnd(430, 160, dnp=True)
s.wire((430, 120), (470, 120), dnp=True); s.net(470, 120, "VBIAS (10 V, test pad)", "r")
s.net(80, 250, "A out", "l"); e = s.res(80, 250, "h", "R9", "47 Ω", L=60)
e = s.cap(e[0] + 10, 250, "h", "R9B spot", "470 nF ≥25 V", L=60, dnp=True); s.wire((140, 250), (150, 250)); s.wire(e, (330, 250))
s.net(80, 340, "B out", "l"); e = s.res(80, 340, "h", "R10", "47 Ω", L=60)
e = s.cap(e[0] + 10, 340, "h", "R10B spot", "470 nF ≥25 V", L=60, dnp=True); s.wire((140, 340), (150, 340)); s.wire(e, (330, 340))
s.rail(380, 205, "VBIAS", dnp=True); s.res(380, 205, "v", "RB1", "1 MΩ", L=45, dnp=True); s.dot(380, 250)
s.res(380, 340, "v", "RB2", "1 MΩ", L=50, dnp=True); s.gnd(380, 390, dnp=True); s.dot(380, 340)
s.wire((330, 250), (620, 250), (620, 275)); s.cap(620, 275, "v", "SP1", "", L=40); s.wire((620, 315), (620, 340), (330, 340))
s.text(610, 285, "(+)", a="end", size=10); s.text(610, 318, "(−)", a="end", size=10)
s.text(700, 250, "With bias fitted: SPK+ sits at 10 V, SPK− at 0 V, the chirp rides on top.", a="start", size=11)
s.text(700, 268, "Polarity now matters: (+) is the smaller pad.", a="start", size=11)
s.text(700, 286, "2 × 470 nF in series = 235 nF vs 9 nF: speaker keeps ~96 % of the signal.", a="start", size=11)
s.text(700, 304, "Same for speaker 2: R14B/R15B spots, RB3/RB4.", a="start", size=11)
figs.append(("5. Main board: speaker bias option (not fitted)", "How the 10 V bias would be added without a new board: a boost converter, blocking caps in the R9B/R10B spots and 1 MΩ bias resistors.", s.svg("Bias option")))

# ---------------------------------------------------------------- 6. mic board
s = S(1120, 360)
pins = ["+3V3", "GND", "CLK", "GND", "DATA1", "DATA2"]
s.rect(40, 60, 70, 34 * 6 + 10); s.text(75, 50, "J1  SM06B-SRSS-TB", size=11, cls="ref")
for i, n in enumerate(pins):
    y = 82 + 34 * i; s.text(52, y + 4, str(i + 1), a="start", size=10, cls="sub"); s.text(100, y + 4, n, a="end", size=10); s.wire((110, y), (140, y))
    if n == "GND": s.gnd(140, y)
    elif n == "CLK": s.net(140, y, "CLK", "r")
    else: s.net(140, y, {"+3V3": "VDD", "DATA1": "DATA M1", "DATA2": "DATA M2"}[n], "r")
for k, (mx, m, c, d) in enumerate(((420, "M1", "C1", "DATA M1"), (870, "M2", "C2", "DATA M2"))):
    p = s.ic(mx, 70, 110, [(4, "CLOCK"), (5, "VDD")], [(1, "DATA"), (3, "GND"), (2, "SELECT")], m, "SPH0641LU4H-1", pitch=34)
    x, y = p["VDD"]; s.wire((x, y), (x - 110, y)); s.dot(x - 100, y); s.net(x - 110, y, "VDD", "l")
    s.cap(x - 100, y, "v", c, "0.1 µF C0G 1206", L=40); s.gnd(x - 100, y + 40)
    x, y = p["CLOCK"]; s.wire((x, y), (x - 110, y)); s.net(x - 110, y, "CLK", "l")
    x, y = p["SELECT"]; s.wire((x, y), (x + 15, y)); s.gnd(x + 15, y)
    x, y = p["DATA"]; s.wire((x, y), (x + 20, y)); s.net(x + 20, y, d, "r")
    x, y = p["GND"]; s.wire((x, y), (x + 15, y)); s.gnd(x + 15, y)
s.text(40, 320, "Both SELECT pins to GND: each mic drives its own data wire (as v1). C1/C2 within 1 mm of each mic, C0G only (no X7R near the mic).", a="start", size=11)
s.text(40, 338, "Sound hole (0.5 mm) through the board under each mic port. Mics 15 mm apart. Board 22 × 7 mm, 0.8 mm, made 2 to a panel.", a="start", size=11)
figs.append(("6. Mic board", "Two bottom-port PDM mics sharing clock and power, each with its own data line back to the Teensy.", s.svg("Mic board")))

# ---------------------------------------------------------------- 7. speaker board
s = S(1080, 300)
s.rect(40, 60, 70, 34 * 4 + 10); s.text(75, 50, "J1  SM04B-SRSS-TB", size=11, cls="ref")
for i, n in enumerate(["SPK1+", "SPK1−", "SPK2+", "SPK2−"]):
    y = 82 + 34 * i; s.text(52, y + 4, str(i + 1), a="start", size=10, cls="sub"); s.text(100, y + 4, n, a="end", size=10); s.wire((110, y), (140, y))
for k, (sx, nm, ya, yb) in enumerate(((330, "SP1", 82, 116), (600, "SP2", 150, 184))):
    s.wire((140, ya), (sx, ya)); s.cap(sx, ya, "v", nm, "UA-C0503-3T", L=34); s.wire((sx, yb), (140, yb))
    s.text(sx - 8, ya + 13, "(+)", a="end", size=10); s.text(sx - 8, yb - 4, "(−)", a="end", size=10)
s.text(40, 240, "(+) = smaller arc pad (1.5 mm), (−) = bigger arc pad (2.0 mm); the lid's orientation mark sits over (−). Silkscreen the mark.", a="start", size=11)
s.text(40, 258, "Vent hole > 1.2 mm (use 1.5 mm) inside each speaker's 2.4 mm back opening; glue bead seal after delivery. Outline Ø4.85 mm.", a="start", size=11)
s.text(40, 276, "ENIG, low-temp paste (≤ 200 °C). Speakers 15 mm apart, SP1 on the right (connector at top). Board 22 × 7 mm, 0.8 mm, made 2 to a panel.", a="start", size=11)
figs.append(("7. Speaker board", "Two piezo MEMS speakers, each wired straight to two pins of J1. No other parts.", s.svg("Speaker board")))

# ---------------------------------------------------------------- page
css = """
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:24px auto;max-width:1160px;color:#1d1d1f;background:#fff;padding:0 16px}
h1{font-size:22px;margin:0 0 4px} p.lead{color:#555;margin:0 0 20px}
figure{margin:0 0 28px;border:1px solid #e3e3e6;border-radius:8px;padding:14px 14px 8px}
figcaption{font-size:14px;color:#444;margin-top:6px} figcaption b{color:#1d1d1f}
svg{width:100%;height:auto;display:block}
svg polyline{fill:none;stroke:#1d1d1f;stroke-width:1.6;stroke-linejoin:round}
svg .dnp{stroke:#9a9aa0 !important;stroke-dasharray:5 4}
svg rect.box,svg polygon.box{fill:#fafafa;stroke:#1d1d1f;stroke-width:1.6}
svg rect.group{fill:none;stroke:#b8b8be;stroke-width:1.2;stroke-dasharray:3 3;rx:8}
svg rect.dnp{fill:#fafafa}
svg .dot{fill:#1d1d1f} svg text{fill:#1d1d1f;font-family:inherit}
svg text.ref{font-weight:600} svg text.sub{fill:#666} svg text.net{fill:#0a5bd3;font-weight:600}
.key{font-size:13px;color:#555;margin-bottom:18px} .key span{color:#0a5bd3;font-weight:600}
"""
body = "".join(f'<figure><svg-wrap>{svg}</svg-wrap><figcaption><b>{html.escape(t)}.</b> {html.escape(c)}</figcaption></figure>' for t, c, svg in figs)
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Sonar rig v2 schematics</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{css}</style></head><body>
<h1>Sonar rig v2: schematics</h1>
<p class="lead">Drawn from v2/README.md section 4 (reviewed 2026-12-08). Reference drawings for entering the design into EasyEDA.</p>
<p class="key"><span>Blue</span> = net name (same name = connected). Dashed grey = DNP (footprint only, not fitted). Pin numbers in small grey.</p>
{body}</body></html>"""
open(os.path.join(HERE, "index.html"), "w").write(page.replace("<svg-wrap>", "").replace("</svg-wrap>", ""))
for i, (t, c, svg) in enumerate(figs, 1):
    open(os.path.join(HERE, f"fig{i}.svg"), "w").write(
        svg.replace('<svg ', '<svg style="background:#fff" ', 1).replace("</svg>", f"<style>{css}</style></svg>"))
print("wrote", len(figs), "figures")
