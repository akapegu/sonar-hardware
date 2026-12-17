"""Dimensioned views of the reference Wayfarer-style STLs (as supplied, unscaled), sizes in cm.
Usage: ref_dims.py <folder with ray-ban-frame.stl, ray-ban-frame-side-left.stl>
The STLs lie flat: STL X = depth, Y = across/length, Z = height."""
import os, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import concept_v21 as C

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE = "#2f5fd0"


def shade(ax, m, axes, look, base=(0.17, 0.17, 0.19)):
    v, f = m.vertices, m.faces
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    lk = np.asarray(look, float)
    light = -lk + np.array([0.3, 0.3, 0.5]); light /= np.linalg.norm(light)
    sh = 0.35 + 0.65 * np.abs(n @ light)
    col = np.clip(np.c_[np.outer(sh, base), np.ones(len(sh))], 0, 1)
    o = np.argsort(-(tri.mean(1) @ lk))
    P = tri[o][:, :, list(axes)]
    ax.add_collection(PolyCollection(P, facecolors=col[o], edgecolors=col[o], linewidths=0.3))
    ax.set_aspect("equal"); ax.autoscale_view()
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("white")
    for s in ax.spines.values():
        s.set_visible(False)


def dim(ax, p0, p1, text, off=(0, 0)):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    a, b = p0 + off, p1 + off
    ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.2, shrinkA=0, shrinkB=0))
    if off != (0, 0):
        for p, q in ((p0, a), (p1, b)):
            ax.plot([p[0], q[0]], [p[1], q[1]], color=BLUE, lw=0.6, ls=":")
    m = (a + b) / 2
    ax.text(m[0], m[1], text, color=BLUE, fontsize=11, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9))


cm = lambda v: "%.1f cm" % (v / 10)
cm2 = lambda v: "%.2f cm" % (v / 10)


def main(folder):
    fr = trimesh.load(os.path.join(folder, "ray-ban-frame.stl"))
    tl = trimesh.load(os.path.join(folder, "ray-ban-frame-side-left.stl"))
    fb, tb = fr.bounds, tl.bounds

    # lens openings / bridge from the front projection (STL Y across, Z up)
    rr = C.rings(C.project(fr, (1, 2)))
    holes = sorted([r for a, r in rr if a < -100], key=lambda r: r[:, 0].mean())
    h0, h1 = holes[0], holes[1]
    lens_w = h0[:, 0].max() - h0[:, 0].min(); lens_h = h0[:, 1].max() - h0[:, 1].min()

    fig = plt.figure(figsize=(15, 10.5), dpi=140); fig.patch.set_facecolor("#F3F1EC")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], width_ratios=[1.35, 1])
    a1 = fig.add_subplot(gs[0, :]); a2 = fig.add_subplot(gs[1, 0]); a3 = fig.add_subplot(gs[1, 1])

    shade(a1, fr, (1, 2), (1, 0, 0)); a1.set_title("Front (ray-ban-frame.stl)", fontsize=13)
    dim(a1, (fb[0][1], fb[1][2]), (fb[1][1], fb[1][2]), "width " + cm(fb[1][1] - fb[0][1]), off=(0, 5))
    dim(a1, (fb[1][1], fb[0][2]), (fb[1][1], fb[1][2]), "height " + cm(fb[1][2] - fb[0][2]), off=(9, 0))
    zl = h0[:, 1].min()
    dim(a1, (h0[:, 0].min(), zl), (h0[:, 0].max(), zl), "lens " + cm(lens_w), off=(0, -5))
    xl = h0[:, 0].min()
    dim(a1, (xl, h0[:, 1].min()), (xl, h0[:, 1].max()), "lens " + cm(lens_h), off=(-9, 0))
    zb = (h0[:, 1].min() + h0[:, 1].max()) / 2 + 4
    # bridge = narrowest gap between the two openings
    gap_l = h0[:, 0].max(); gap_r = h1[:, 0].min()
    dim(a1, (gap_l, zb), (gap_r, zb), "bridge\n" + cm(gap_r - gap_l))
    a1.set_xlim(fb[0][1] - 18, fb[1][1] + 18); a1.set_ylim(fb[0][2] - 10, fb[1][2] + 10)

    shade(a2, fr, (1, 0), (0, 0, -1)); a2.set_title("Top of the front (wrap depth)", fontsize=13)
    dim(a2, (fb[1][1], fb[0][0]), (fb[1][1], fb[1][0]), "depth " + cm2(fb[1][0] - fb[0][0]), off=(14, 0))
    a2.set_xlim(fb[0][1] - 6, fb[1][1] + 30); a2.set_ylim(fb[0][0] - 8, fb[1][0] + 8)

    shade(a3, tl, (1, 2), (1, 0, 0)); a3.set_title("Temple (each, side view)", fontsize=13)
    dim(a3, (tb[0][1], tb[1][2]), (tb[1][1], tb[1][2]), "length " + cm(tb[1][1] - tb[0][1]), off=(0, 5))
    dim(a3, (tb[1][1], tb[0][2]), (tb[1][1], tb[1][2]), "drop " + cm(tb[1][2] - tb[0][2]), off=(8, 0))
    a3.text(0.5, 0.04, "arm 0.2-0.3 cm thick, 0.5-1.2 cm tall; bows outward %s" % cm(tb[1][0] - tb[0][0]), transform=a3.transAxes,
            ha="center", color=BLUE, fontsize=11, fontweight="bold")
    a3.set_xlim(tb[0][1] - 8, tb[1][1] + 22); a3.set_ylim(tb[0][2] - 10, tb[1][2] + 12)

    fig.suptitle("Reference model as supplied (not yet scaled to 50-22; our version is 13.1 cm wide)",
                 fontsize=12, color="#555")
    fig.tight_layout()
    out = os.path.join(HERE, "ref_dims.png"); fig.savefig(out, facecolor="#F3F1EC")
    print("lens %.1f x %.1f, bridge %.1f, front %.1f x %.1f x %.1f, temple %.1f x %.1f x %.1f" % (
        lens_w, lens_h, gap_r - gap_l, *(fb[1] - fb[0])[[1, 2, 0]], *(tb[1] - tb[0])[[1, 2, 0]]))


if __name__ == "__main__":
    main(sys.argv[1])
