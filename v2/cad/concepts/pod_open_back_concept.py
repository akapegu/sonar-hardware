"""Concept sketch (2D, to scale, pod-local mm): the pods now (rev B) vs an open-back pod whose J1 + plug sit at the
back edge, outside the pod. Output: pod_open_back_concept.png. Not CAD: the numbers come from parts_v21.py."""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
BG, FR, CAV = "#F3F1EC", "#55585f", "white"
GRN, CRM, WIRE, CLIP, RED = "#2e8b4e", "#ede6cf", "#e07a2e", "#2f72d9", "#c0392b"

# pod-local numbers (parts_v21.py rev B): y toward the face, z up from the outside bottom (ZB = 0)
YF, YBK = -6.175, 6.175          # pod front / back now
FRAME_BACK = YF + 5.5            # the frame's own back face (T = 5.5)
BRD0, BRD1 = -5.2, 1.775         # board front / back edge (7 mm, 0.8 mm front wall)
J0 = -3.675                      # J1 header front (pin tails)
PLUG1 = 3.275                    # plug end, 1.5 mm past the board edge
COVER0 = 4.675                   # cover's inner face now
ZTOP = 5.98                      # pod top (lens bottom)
NEW_BACK = 2.1                   # proposed pod back: 0.3 mm behind the board edge
JH = 2.95                        # J1 + plug height


def box(ax, x0, x1, y0, y1, fc, ec="none", lw=0.8, z=2, **k):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, zorder=z, **k))


def frame_body(ax, back, groove=False):
    box(ax, YF, back, 0, ZTOP, FR, z=1)                       # the pod
    if groove:                                                # open groove along the pod's top-back edge
        box(ax, back - 1.3, back + 0.01, ZTOP - 1.3, ZTOP + 0.01, CAV, z=3)
    box(ax, YF, FRAME_BACK, ZTOP, 9.5, FR, z=1)               # the lower rim running up to the lens
    ax.plot([YF, FRAME_BACK], [9.5, 9.5], color=BG, lw=3, zorder=3)
    ax.axvline(FRAME_BACK, color="#999", lw=0.8, ls=":", zorder=0)


def note(ax, txt, xy, to, **k):
    ax.annotate(txt, xy=xy, xytext=to, color=RED, fontsize=8.5, zorder=9,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.8), **k)


def setup(ax, title, xl=(-7.5, 7.5), yl=(-1.6, 10.2)):
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal")
    ax.set_title(title, fontsize=10.5); ax.tick_params(labelsize=7); ax.grid(alpha=0.25)
    ax.set_xlabel("mm  (front of the glasses on the left, face on the right)", fontsize=7.5)


def mic_now(ax):
    setup(ax, "Mic pod NOW (rev B), cut through J1")
    frame_body(ax, YBK)
    box(ax, BRD0 - 0.15, COVER0, 1.0, 1.0 + 0.8 + 0.25 + JH + 0.3, CAV)          # board slot + J1 + bay
    box(ax, COVER0, YBK, 0, ZTOP, "#d66e28", z=2)                               # cover
    box(ax, BRD0, BRD1, 1.0, 1.8, GRN, z=4)
    box(ax, J0, PLUG1, 1.8, 1.8 + JH, CRM, "#888", z=5)
    ax.plot([PLUG1, 4.2, 4.2], [3.2, 3.2, 5.4], color=WIRE, lw=2.2, zorder=6)
    note(ax, "pod sticks out 6.9 mm\nbehind the frame", (YBK, 4.6), (2.0, 8.0))
    note(ax, "cover + its strip\nacross the bay", (5.4, 1.0), (1.0, -1.2))


def mic_new(ax):
    setup(ax, "Mic pod PROPOSED: open back, plug outside")
    frame_body(ax, NEW_BACK, True)
    box(ax, BRD0 - 0.15, NEW_BACK + 0.01, 1.0, 1.0 + 0.8 + 0.25 + JH + 0.3, CAV)
    box(ax, BRD0, BRD1, 1.0, 1.8, GRN, z=4)
    box(ax, J0, PLUG1, 1.8, 1.8 + JH, CRM, "#888", z=5)
    ax.plot([PLUG1, PLUG1 + 0.5, PLUG1 + 0.5, NEW_BACK - 0.65], [3.2, 3.2, ZTOP - 0.65, ZTOP - 0.65], color=WIRE, lw=2.2, zorder=6)
    note(ax, "pod sticks out 2.8 mm\n(4.1 mm less)", (NEW_BACK, 3.6), (2.6, 9.0))
    note(ax, "plug pokes out 1.2 mm\n(visible)", (PLUG1, 2.4), (3.2, -1.2))
    note(ax, "wire goes up and is pressed\ninto an open groove", (NEW_BACK - 0.6, ZTOP - 0.5), (2.6, 7.0))


def spk_now(ax):
    setup(ax, "Speaker pod NOW (rev B), cut through J1\n(dashed: a speaker, 7.5 mm to the side)")
    frame_body(ax, YBK)
    b = 3.85
    box(ax, BRD0 - 0.15, COVER0, 0.8, b + 0.8 + 0.5, CAV)
    box(ax, COVER0, YBK, 0, ZTOP, "#2f72d9", z=2)
    box(ax, BRD0, BRD1, b, b + 0.8, GRN, z=4)
    box(ax, J0, PLUG1, b - JH, b, CRM, "#888", z=5)
    ax.add_patch(Rectangle((-1.725 - 2.43, b - 1.48), 4.86, 1.48, fc="none", ec=GRN, ls="--", lw=1.2, zorder=6))
    ax.plot([PLUG1, 4.2, 4.2], [2.4, 2.4, 5.4], color=WIRE, lw=2.2, zorder=6)
    note(ax, "speaker face 2.37 mm\nabove the outside", (-1.725, b - 1.48), (-6.8, -1.3))
    note(ax, "0.8 mm wall under J1", (0.5, 0.4), (1.2, -1.3))


def spk_new(ax):
    setup(ax, "Speaker pod PROPOSED: open back + window under J1\n(dashed: a speaker, 7.5 mm to the side)")
    frame_body(ax, NEW_BACK, True)
    b = 3.05
    box(ax, BRD0 - 0.15, NEW_BACK + 0.01, 1.47, b + 0.8 + 0.5, CAV)
    box(ax, J0 - 0.3, NEW_BACK + 0.01, -0.01, b, CAV)                           # window: J1 sits in the open
    box(ax, BRD0, BRD1, b, b + 0.8, GRN, z=4)
    box(ax, J0, PLUG1, b - JH, b, CRM, "#888", z=5)
    ax.add_patch(Rectangle((-1.725 - 2.43, b - 1.48), 4.86, 1.48, fc="none", ec=GRN, ls="--", lw=1.2, zorder=6))
    ax.plot([PLUG1, PLUG1 + 0.5, PLUG1 + 0.5, NEW_BACK - 0.65], [1.6, 1.6, ZTOP - 0.65, ZTOP - 0.65], color=WIRE, lw=2.2, zorder=6)
    note(ax, "speaker face 1.57 mm up\n(0.8 mm closer)", (-1.725, b - 1.48), (-6.8, -1.3))
    note(ax, "J1 visible from below", (-1.0, 0.05), (0.6, -1.3))


def back_view(ax, kind):
    """Proposed pod seen from the wearer's side (x across, z up): open back, end clips, plug in the middle."""
    ax.set_xlim(-17, 17); ax.set_ylim(-1.6, 13.5); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.tick_params(labelsize=7); ax.set_xlabel("mm  (nose on the left, outer corner on the right)", fontsize=7.5)
    ax.set_title(f"{kind.capitalize()} pod PROPOSED, from the wearer's side", fontsize=10.5)
    ax.add_patch(FancyBboxPatch((-14.8, 0), 29.6, ZTOP, boxstyle="round,pad=0,rounding_size=1.2", fc=FR, ec="none", zorder=1))
    ax.add_patch(Polygon([(-17, ZTOP), (17, ZTOP), (17, 9.5), (-17, 9.5)], fc="#8a8d93", ec="none", zorder=0))
    ax.text(-8, 7.6, "lens", ha="center", color="white", fontsize=9, zorder=2)
    zb, jz0 = (1.0, 1.8) if kind == "mic" else (3.05, 3.05 - JH)
    box(ax, -11.3, 11.3, zb, zb + 0.8 + 0.25, CAV, z=2)                          # board slot, open to the back
    box(ax, -11.15, 11.15, zb, zb + 0.8, GRN, z=4)
    jw = 4.5 if kind == "mic" else 3.5
    if kind == "mic":
        box(ax, -jw - 0.3, jw + 0.3, zb + 0.8, zb + 0.8 + JH + 0.3, CAV, z=2)
    else:
        box(ax, -jw - 0.3, jw + 0.3, -0.01, zb, CAV, z=2)
    box(ax, -jw, jw, jz0 if kind == "speaker" else zb + 0.8, (jz0 if kind == "speaker" else zb + 0.8) + JH, CRM, "#888", z=5)
    for s in (-1, 1):                                                           # end clips over the bare board ends
        box(ax, s * 9.6 if s > 0 else -13.9, 13.9 if s > 0 else -9.6, zb - 0.3, zb + 1.9, CLIP, "#1d4ed8", z=6)
        ax.add_patch(Circle((s * 12.9, zb + 0.8), 0.75, fc="#ddd", ec="#333", lw=0.8, zorder=7))
    zw = (jz0 + JH / 2) if kind == "speaker" else zb + 0.8 + JH / 2
    ax.plot([0, 0, 12.0, 14.6, 16.4], [zw, ZTOP - 0.6, ZTOP - 0.6, ZTOP - 0.6, 9.4], color=WIRE, lw=2.2, zorder=8)
    note(ax, "small clip + 1 × M1.2 at each bare board end\n(holds the board; the middle stays open)", (12.9, zb + 1.9), (-2.0, -1.4))
    note(ax, "wire: pressed into an open groove along the\npod's top, then up the corner channel", (6.0, ZTOP - 0.6), (-16.5, 11.2))


fig, axs = plt.subplots(2, 3, figsize=(20, 10.5), dpi=130, gridspec_kw=dict(width_ratios=[1, 1, 1.45]))
fig.patch.set_facecolor(BG)
mic_now(axs[0, 0]); mic_new(axs[0, 1]); back_view(axs[0, 2], "mic")
spk_now(axs[1, 0]); spk_new(axs[1, 1]); back_view(axs[1, 2], "speaker")
fig.suptitle("Pods: now vs open back (to scale, mm). Proposed: J1 + plug sit at the board's back edge, outside the pod; "
             "no cover across the back, so nothing sits between the plug and the cable groove", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(os.path.join(HERE, "pod_open_back_concept.png"), facecolor=BG)
print("ok")
