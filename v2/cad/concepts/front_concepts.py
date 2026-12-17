"""Front-view concept sheet for the Wayfarer-style redesign (clean-front variants, pods hidden behind the rim).

Run with the CAD venv:  ../../local/venv-cad/bin/python front_concepts.py
Shapes are built with manifold3d CrossSection (same library as glasses_v2.py) and drawn with matplotlib.
Axes in mm: x across the face (viewer's view from the front), z up, lens centres at x = +-36, z = 0.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, FancyBboxPatch
from manifold3d import CrossSection, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
XC = 36.0            # lens centre (50 lens + 22 bridge)
FRAME, HOUSING, BG, PANEL = "#1f1f22", "#4a4a50", "#F3F1EC", "#FFFFFF"
R = JoinType.Round


def rounded(cs, r):
    return cs.offset(-r, R, 2, 48).offset(r, R, 2, 48)


def closed(cs, r):
    return cs.offset(r, R, 2, 48).offset(-r, R, 2, 48)


def lens(pts, r_round, side):
    s = 1 if side > 0 else -1
    p = [(XC * s + u * s, z) for u, z in pts]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))
    if area < 0:
        p = p[::-1]          # counter-clockwise
    return rounded(CrossSection([p]), r_round)


def frame(v):
    L, Rl = lens(v["lens"], v["r_lens"], -1), lens(v["lens"], v["r_lens"], 1)
    lenses = L + Rl
    rim = lenses.offset(v["rim"], R, 2, 48)
    low = lenses.translate((0, -v["drop"])).offset(v["rim"], R, 2, 48)       # thicker lower rim, tapering up the sides
    xs = np.linspace(-v["half_w"], v["half_w"], 61)
    top = [(x, v["brow_top"] + v["wing"] * (abs(x) / v["half_w"]) ** 4) for x in xs]
    bottom = [(v["half_w"] - 0.6, 1), (v["half_w"] - 8, 12), (10, 12), (6, 14), (3, 16.3), (0, 16.8), (-3, 16.3), (-6, 14), (-10, 12),
              (-v["half_w"] + 8, 12), (-v["half_w"] + 0.6, 1)]
    ring = top + bottom
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]))
    brow = CrossSection([ring if area > 0 else ring[::-1]])
    u = rim + low + brow
    if "lip" in v:                       # soft lip: the lower rim swells (lens outline shifted down/out, lower part only)
        dx, drop, extra = v["lip"]
        for side, ls in ((-1, L), (1, Rl)):          # sweep the rim down (and out): no cut, so no kink
            for t in np.linspace(0.1, 1.0, 10):
                u = u + ls.translate((dx * side * t, -drop * t)).offset(v["rim"] + extra * t, R, 2, 48)
    # outer sides: convex outline from the brow end down to the lower rim (no notch under the brow)
    side = CrossSection.square((100, 114)).translate((48, -100))   # below z = 14: the brow top keeps its curve
    hull = (u ^ side).hull()
    u = u + hull + hull.mirror((1, 0))
    u = closed(rounded(u, v["r_out"]), 6.0)
    return u - lenses


def draw(ax, cs, color, z=1):
    verts, codes = [], []
    for ring in cs.to_polygons():
        ring = np.asarray(ring)
        verts += list(ring) + [ring[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor=color, edgecolor="none", zorder=z))


WAYFARER = [(-24, 20), (24.5, 20.5), (25.5, 17), (19.5, -13), (8, -21), (-12, -20.5), (-21.5, -14), (-25, 2)]
ROUNDER = [(-24, 19.5), (24, 20), (25, 15), (21, -12), (8, -20.5), (-12, -20.5), (-22, -13), (-25, 3)]
FLATBOT = [(-24, 20), (24.5, 20.5), (25.5, 16), (21.5, -14), (14, -19.5), (-14, -19.5), (-22.5, -14), (-25, 2)]

VARIANTS = [
    dict(name="B1 · Classic", note="Closest to a stock Wayfarer. Lower rim 6.5 mm,\npods tucked behind it, a little peeks below.",
         lens=WAYFARER, r_lens=6, rim=4.5, drop=2.0, brow_top=27, wing=2.5, half_w=66, r_out=2.5, pod=(-27.5, -18.5)),
    dict(name="B2 · Heavy rim", note="Even 6 mm rim all round, softer lens corners.\nBolder look; hides the pods fully.",
         lens=WAYFARER, r_lens=9, rim=6.0, drop=1.5, brow_top=28, wing=2.0, half_w=67, r_out=3.5, pod=(-27.5, -19.0)),
    dict(name="B3 · Rounder", note="Softer, rounder trapezoid with a flatter brow\n(newer Wayfarer feel). Lower rim 7 mm.",
         lens=ROUNDER, r_lens=11, rim=4.8, drop=2.5, brow_top=26, wing=0.8, half_w=65, r_out=4.0, pod=(-27.5, -19.0)),
    dict(name="B4 · Low bar", note="Flatter lens bottom and an 8 mm lower bar, so the\npods sit inside the rim height: least depth behind.",
         lens=FLATBOT, r_lens=7, rim=4.5, drop=3.5, brow_top=27, wing=2.0, half_w=66, r_out=3.0, pod=(-27.5, -19.5)),
]


def ellipse(cx, cz, rx, rz):
    return CrossSection.circle(1.0, 64).scale((rx, rz)).translate((cx, cz))


def circle(cx, cz, r):
    return CrossSection.circle(r, 48).translate((cx, cz))


def both(fn):
    """The same lip under both lenses (mirrored)."""
    return [fn(1), fn(-1)]


A_VARIANTS = [
    dict(name="A1 · Centred lip", note="Lower rim swells to about 10 mm under each lens;\nthe pod sits inside the swell, in front.",
         lens=WAYFARER, r_lens=6, rim=4.5, drop=0, brow_top=27, wing=2.5, half_w=66, r_out=2.5,
         lip=(0, 5.5, 0), pod=(-29.0, -22.5), pod_dx=0),
    dict(name="A2 · Corner sweep", note="The swell leans to the outer corner, where the\ncable runs up: pod and cable path read as one shape.",
         lens=WAYFARER, r_lens=6, rim=4.5, drop=0, brow_top=27, wing=2.5, half_w=66, r_out=2.5,
         lip=(3.5, 5.0, 0.5), lip_from=2, pod=(-28.5, -22.0), pod_dx=3),
    dict(name="A3 · Full lower band", note="A deeper, even band under each lens (about 11 mm),\nlike a heavy-bottom frame. Most room for the pods.",
         lens=WAYFARER, r_lens=6, rim=4.5, drop=0, brow_top=27, wing=2.5, half_w=66, r_out=2.5,
         lip=(0, 6.5, 0), lip_from=-2, pod=(-30.0, -23.0), pod_dx=0),
    dict(name="A4 · Long slim lip", note="Rounder lenses and a gentle, low swell (about 8 mm).\nLeast bump, closest to a normal frame.",
         lens=ROUNDER, r_lens=10, rim=4.8, drop=0, brow_top=26, wing=1.0, half_w=65, r_out=3.5,
         lip=(0, 3.5, 0), pod=(-28.0, -22.0), pod_dx=0),
]


def sheet(variants, title, fname):
    fig, axes = plt.subplots(2, 2, figsize=(16, 9.6), dpi=150)
    fig.patch.set_facecolor(BG)
    for ax, v in zip(axes.flat, variants):
        ax.set_facecolor(PANEL)
        ax.set_aspect("equal")
        ax.set_xlim(-84, 84)
        ax.set_ylim(-45, 41)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        ax.add_patch(FancyBboxPatch((63, 0), 15, 27, boxstyle="round,pad=0,rounding_size=7", fc=HOUSING, ec="none", zorder=0))
        draw(ax, frame(v), FRAME)
        z0, z1 = v["pod"]
        for cx in (-38 - v.get("pod_dx", 0), 38 + v.get("pod_dx", 0)):
            ax.add_patch(FancyBboxPatch((cx - 13, z0), 26, z1 - z0, boxstyle="round,pad=0,rounding_size=3",
                                        fc="none", ec="#c9562c", lw=1.4, ls=(0, (4, 3)), zorder=3))
        ax.text(-82, 39, v["name"], fontsize=17, fontweight="bold", color="#1d1d1f", va="top")
        ax.text(-82, -34, v["note"], fontsize=11.5, color="#4a4741", va="top", linespacing=1.4)
    fig.suptitle(title, fontsize=13, color="#4a4741", y=0.985)
    fig.tight_layout(rect=(0.01, 0.01, 0.99, 0.96), w_pad=2.5, h_pad=2.5)
    out = os.path.join(HERE, fname)
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print(out)


def main():
    sheet(A_VARIANTS, "Soft-lip Wayfarer variants · 50-22-150 · front view (dashed orange = pod inside the lip, "
          "grey block = temple housing)", "front_A_variants.png")
    sheet(VARIANTS, "Clean-front Wayfarer variants · 50-22-150 · front view (dashed orange = pods hidden behind the rim, "
          "grey block = temple housing)", "front_B_variants.png")


if __name__ == "__main__":
    main()
