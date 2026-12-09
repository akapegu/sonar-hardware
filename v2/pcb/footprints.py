"""Custom footprints for the two parts that are not in KiCad's or JLC's libraries.

Writes v2/pcb/sonar.pretty/{USound_UA-C0503-3T,Knowles_SPH0641LU4H-1}.kicad_mod

Speaker (USound UA-C0503-3T datasheet, Figure 10, host-PCB land pattern):
  two arc pads between R1.50 and R2.22 mm around the speaker centre.
  (+) pad: straight radial sides, 1.50 mm wide at R2.22 and 1.00 mm at R1.50 (= +-19.7 deg).
  (-) pad: 2.00 mm overall width with fully rounded ends (end radius 0.36 mm).
  Back opening D2.40 mm; a through hole > 1.2 mm must sit fully inside it -> 1.5 mm NPTH.
  Outline on the host PCB D4.85 +-0.05 mm. The lid's orientation mark sits over the (-) pad.
  KiCad +Y points down, so the (+) pad (top of the drawing) is at -Y.

Mic (Knowles SPH0641LU4H-1 datasheet, section 9 example land pattern), port at origin:
  4 pads 0.725 (x) x 0.522 (y) mm; column centres x = +-0.8375 (1.675 pitch, 0.475 from centre line
  to the inner pad edge); row pitch 0.822; pad 2's top edge is 1.513 above the port centre.
  Pin 3 (GND) = ring D1.025 / D1.625 around the port; stencil = 4 ring segments with 0.2 mm gaps
  (section 10). Pins: 1 DATA, 2 SELECT, 3 GND, 4 CLOCK, 5 VDD (pad 1 top-left, 5 top-right).
  Sound hole: 0.5 mm NPTH at the port centre (package port is D0.325; ring ID 1.025).
  Body 3.50 x 2.65 mm.
"""
import math, os
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "sonar.pretty")
os.makedirs(LIB, exist_ok=True)

def f(v): return f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"
def pts(poly): return " ".join(f"(xy {f(x)} {f(y)})" for x, y in poly)
def arc_pts(r, a0, a1, n=24):
    return [(r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), -r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def circle_poly(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def custom_pad(num, poly, layers='"F.Cu" "F.Paste" "F.Mask"'):
    # anchor: small circle at the polygon's centroid; the polygon is relative to the anchor
    cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
    rel = [(x - cx, y - cy) for x, y in poly]
    return (f'  (pad "{num}" smd custom (at {f(cx)} {f(cy)}) (size 0.2 0.2) (layers {layers})\n'
            f'    (options (clearance outline) (anchor circle))\n'
            f'    (primitives (gr_poly (pts {pts(rel)}) (width 0) (fill yes))))\n')
def header(name, descr, tags):
    return (f'(footprint "{name}" (version 20240108) (generator "sonar_footprints")\n'
            f'  (layer "F.Cu")\n  (descr "{descr}")\n  (tags "{tags}")\n  (attr smd)\n')
def text(kind, val, y, layer):
    return (f'  (fp_text {kind} "{val}" (at 0 {f(y)}) (layer "{layer}")\n'
            f'    (effects (font (size 0.6 0.6) (thickness 0.1))))\n')
def circle(cx, cy, r, layer, w=0.1):
    return f'  (fp_circle (center {f(cx)} {f(cy)}) (end {f(cx + r)} {f(cy)}) (stroke (width {w}) (type solid)) (layer "{layer}") (fill none))\n'
def line(a, b, layer, w=0.12):
    return f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'
def npth(d, x=0, y=0):
    return f'  (pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size {f(d)} {f(d)}) (drill {f(d)}) (layers "*.Cu" "*.Mask"))\n'

# ---------------- speaker
R1, R2 = 1.50, 2.22
half_p = math.degrees(math.asin(0.75 / R2))          # (+): 1.50 mm chord at R2.22
plus = arc_pts(R2, -half_p, half_p) + arc_pts(R1, half_p, -half_p)
rm, rc = (R1 + R2) / 2, (R2 - R1) / 2                 # (-): centreline radius, end radius
half_m = math.degrees(math.asin((2.00 / 2 - rc) / rm))
# (-) pad centred at 180 deg (bottom, +Y): outer arc, rounded end, inner arc, rounded end
minus = [(x, -y) for x, y in arc_pts(R2, -half_m, half_m)]
def endcap(a_deg, t0_deg):
    # semicircle of radius rc around the end centre, bulging away from the pad (angle t from +Y, +X side positive)
    c = (rm * math.sin(math.radians(a_deg)), rm * math.cos(math.radians(a_deg)))
    return [(c[0] + rc * math.sin(math.radians(t0_deg) + math.pi * i / 12),
             c[1] + rc * math.cos(math.radians(t0_deg) + math.pi * i / 12)) for i in range(1, 12)]
minus += endcap(half_m, half_m)                 # right end: outer -> inner, via the right
minus += [(x, -y) for x, y in arc_pts(R1, half_m, -half_m)]
minus += endcap(-half_m, 180 - half_m)          # left end: inner -> outer, via the left
s = header("USound_UA-C0503-3T", "USound Conamara UA-C0503-3T 5 mm MEMS speaker, land pattern per datasheet Fig. 10; 1.5 mm vent hole inside the 2.4 mm back opening", "MEMS speaker USound piezo")
s += text("reference", "REF**", -3.2, "F.SilkS") + text("value", "UA-C0503-3T", 3.2, "F.Fab")
s += custom_pad("1", plus) + custom_pad("2", minus)
s += npth(1.5)
s += circle(0, 0, 2.425, "F.CrtYd", 0.05) + circle(0, 0, 2.5, "F.Fab", 0.1) + circle(0, 0, 1.2, "F.Fab", 0.05)
s += circle(0, 0, 2.6, "F.SilkS", 0.12)
s += f'  (fp_circle (center 0 3.05) (end 0.18 3.05) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (fill solid))\n'  # mark over (-)
s += f'  (fp_text user "+" (at 0 -1.86) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
s += f'  (fp_text user "-" (at 0 1.86) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
s += ")\n"
open(os.path.join(LIB, "USound_UA-C0503-3T.kicad_mod"), "w").write(s)

# ---------------- mic
px, pw, ph, pitch = 0.8375, 0.725, 0.522, 0.822
y2 = -(1.513 - ph / 2); y1 = y2 - pitch
def rect_pad(num, x, y):
    return f'  (pad "{num}" smd rect (at {f(x)} {f(y)}) (size {f(pw)} {f(ph)}) (layers "F.Cu" "F.Paste" "F.Mask"))\n'
s = header("Knowles_SPH0641LU4H-1", "Knowles SPH0641LU4H-1 bottom-port PDM MEMS mic, land pattern per datasheet sec. 9; origin = acoustic port; 0.5 mm sound hole", "MEMS microphone PDM Knowles")
body_cy = (y1 - ph / 2 + 0.8125) / 2
s += text("reference", "REF**", body_cy - 2.3, "F.SilkS") + text("value", "SPH0641LU4H-1", body_cy + 2.3, "F.Fab")
s += rect_pad("1", -px, y1) + rect_pad("2", -px, y2) + rect_pad("5", px, y1) + rect_pad("4", px, y2)
ring = circle_poly(0, 0, 1.625 / 2) + list(reversed(circle_poly(0, 0, 1.025 / 2)))
# ring copper + mask (no paste on the pad itself)
s += (f'  (pad "3" smd custom (at 0 -0.66) (size 0.2 0.2) (layers "F.Cu" "F.Mask")\n'
      f'    (options (clearance outline) (anchor circle))\n'
      f'    (primitives (gr_poly (pts {pts([(x, y + 0.66) for x, y in circle_poly(0, 0, 1.625/2)])}) (width 0) (fill yes))\n'
      f'                (gr_circle (center 0 0.66) (end {f(1.025/2)} 0.66) (width 0) (fill yes))))\n')
# the gr_circle above would fill the hole; KiCad has no subtractive primitive, so draw the ring as
# a closed outline polygon instead (outer CCW + slit + inner CW):
s = s.rsplit("  (pad \"3\"", 1)[0]
outer = circle_poly(0, 0, 1.625 / 2, 64); inner = circle_poly(0, 0, 1.025 / 2, 64)
ring_poly = outer + [outer[0], inner[0]] + list(reversed(inner)) + [inner[0]]
s += (f'  (pad "3" smd custom (at 0.66 0) (size 0.2 0.2) (layers "F.Cu" "F.Mask")\n'
      f'    (options (clearance outline) (anchor circle))\n'
      f'    (primitives (gr_poly (pts {pts([(x - 0.66, y) for x, y in ring_poly])}) (width 0) (fill yes))))\n')
# stencil: 4 ring segments, 0.2 mm gaps, placed on the gaps at 45/135/225/315 deg as in section 10
rm_ = (1.625 + 1.025) / 4; gap_deg = math.degrees(0.2 / rm_)
for k in range(4):
    a0 = 45 + 90 * k + gap_deg / 2; a1 = 45 + 90 * (k + 1) - gap_deg / 2
    seg = arc_pts(1.625 / 2, a0, a1, 12) + arc_pts(1.025 / 2, a1, a0, 12)
    s += f'  (fp_poly (pts {pts(seg)}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Paste"))\n'
s += npth(0.5)
bw, bh = 2.65 / 2, 3.50 / 2
x0, x1, ya, yb = -bw, bw, body_cy - bh, body_cy + bh
for a, b in (((x0, ya), (x1, ya)), ((x1, ya), (x1, yb)), ((x1, yb), (x0, yb)), ((x0, yb), (x0, ya))):
    s += line(a, b, "F.Fab", 0.1)
c = 0.25
for a, b in (((x0 - c, ya - c), (x1 + c, ya - c)), ((x1 + c, ya - c), (x1 + c, yb + c)), ((x1 + c, yb + c), (x0 - c, yb + c)), ((x0 - c, yb + c), (x0 - c, ya - c))):
    s += line(a, b, "F.CrtYd", 0.05)
# silk: corner ticks + pin-1 dot (top-left)
for (x, y, dx, dy) in ((x0 - 0.15, ya - 0.15, 1, 1), (x1 + 0.15, ya - 0.15, -1, 1), (x1 + 0.15, yb + 0.15, -1, -1), (x0 - 0.15, yb + 0.15, 1, -1)):
    s += line((x, y), (x + 0.5 * dx, y), "F.SilkS") + line((x, y), (x, y + 0.5 * dy), "F.SilkS")
s += f'  (fp_circle (center {f(x0 - 0.35)} {f(y1)}) (end {f(x0 - 0.25)} {f(y1)}) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (fill solid))\n'
s += ")\n"
open(os.path.join(LIB, "Knowles_SPH0641LU4H-1.kicad_mod"), "w").write(s)
print("pad (+) half-angle %.2f deg, (-) half-angle %.2f deg; mic rows y1=%.3f y2=%.3f, body centre y=%.3f" % (half_p, half_m, y1, y2, body_cy))
