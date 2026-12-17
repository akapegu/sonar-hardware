"""v2.1 concept: the reference frame's shape remapped to our 50-22 size, plus our soft lip, pods and housing.

Run:  ../../local/venv-cad/bin/python concept_v21.py /path/to/reference-frame.stl
Front view (x across, z up) and top view (x across, y = depth toward the ears) in one PNG.
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from manifold3d import CrossSection, OpType, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import front_concepts as F  # noqa: E402

R = JoinType.Round
LENS_W, LENS_H, DBL, END = 50.0, 41.0, 22.0, 4.5      # our fit: 2*50 + 22 + 2*~3.5-4.5 -> ~129-131 mm


def project(mesh, axes):
    v = mesh.vertices[:, list(axes)]
    tris = []
    for f in mesh.faces:
        p = v[f]
        a = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(a) > 1e-6:
            tris.append(CrossSection([(p if a > 0 else p[::-1]).tolist()]))
    return CrossSection.batch_boolean(tris, OpType.Add).offset(0.01, R).offset(-0.01, R)


def rings(cs):
    out = []
    for r in cs.to_polygons():
        r = np.asarray(r)
        a = 0.5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])
        out.append((a, r))
    return out


def remap_x(x, inner, outer_lens, edge):
    """Piecewise-linear in |x|: bridge [0, inner] -> [0, DBL/2], lens -> LENS_W, end piece -> END."""
    s, ax = np.sign(x), np.abs(x)
    t = DBL / 2
    y = np.where(ax <= inner, ax * t / inner,
        np.where(ax <= outer_lens, t + (ax - inner) * LENS_W / (outer_lens - inner),
                 t + LENS_W + (ax - outer_lens) * END / (edge - outer_lens)))
    return s * y


def densify(r, step=0.5):
    out = []
    for p, q in zip(r, np.roll(r, -1, axis=0)):
        n = max(1, int(np.linalg.norm(q - p) / step))
        out += [p + (q - p) * k / n for k in range(n)]
    return np.asarray(out)


def outline(stl, lip_drop=5.5, lip_rim=3.0, lens_h=None, raise_bottom=0.0):
    """Front outline at our size with the soft lip: (frame CrossSection, [lens CrossSections], mesh, remap args).
    raise_bottom: the lower half (z < 0) is squashed so the lens bottom rises by this much; the top half is untouched."""
    mesh = trimesh.load(stl, force="mesh")
    cy = mesh.bounds.mean(0)[1]
    front = project(mesh, (1, 2)).translate((-cy, 0))
    rr = rings(front)
    holes = [r for a, r in rr if a < -100]
    lo = min(h[:, 1].min() for h in holes); hi = max(h[:, 1].max() for h in holes)
    zc, hs = (lo + hi) / 2, (lens_h or LENS_H) / (hi - lo)
    inner = min(np.abs(h[:, 0]).min() for h in holes)
    outer_lens = max(np.abs(h[:, 0]).max() for h in holes)
    edge = np.abs(np.vstack([r for _, r in rr])[:, 0]).max()

    def T(r):
        r = densify(r)
        z = (r[:, 1] - zc) * hs
        z = np.where(z < 0, z * (1 - raise_bottom / ((lens_h or LENS_H) / 2)), z)
        return np.c_[remap_x(r[:, 0], inner, outer_lens, edge), z]

    outline = None
    lens_cs = []
    for a, r in rr:
        c = CrossSection([T(r if a > 0 else r[::-1]).tolist()])
        if a > 0:
            outline = c if outline is None else outline + c
        elif a < -100:
            lens_cs.append(c)
    solid = outline
    for h in lens_cs:
        solid = solid + h
        for t in np.linspace(0.1, 1.0, 10):                       # soft lip: lower rim swept down
            solid = solid + h.translate((0, -lip_drop * t)).offset(lip_rim, R, 2, 48)
    solid = solid.offset(6, R, 2, 48).offset(-6, R, 2, 48)
    for h in lens_cs:
        solid = solid - h

    return solid, lens_cs, mesh, (cy, inner, outer_lens, edge)


def main(stl):
    solid, lens_cs, mesh, (cy, inner, outer_lens, edge) = outline(stl)
    top = project(mesh, (1, 0)).translate((-cy, 0))               # x across, depth
    top_rings = []
    for a, r in rings(top):
        if abs(a) < 5:
            continue
        r = densify(r)
        top_rings.append(np.c_[remap_x(r[:, 0], inner, outer_lens, edge), -(r[:, 1] - r[:, 1].max())])

    fig, axs = plt.subplots(2, 1, figsize=(11, 9.5), dpi=150, gridspec_kw=dict(height_ratios=[1.25, 1]))
    fig.patch.set_facecolor(F.BG)
    for ax in axs:
        ax.set_facecolor(F.PANEL); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    a = axs[0]
    a.add_patch(FancyBboxPatch((61, -6), 15, 27, boxstyle="round,pad=0,rounding_size=7", fc=F.HOUSING, ec="none", zorder=0))
    F.draw(a, solid, F.FRAME, 1)
    for cx in (-37, 37):
        a.add_patch(FancyBboxPatch((cx - 13, -27.5), 26, 6.5, boxstyle="round,pad=0,rounding_size=3",
                                   fc="none", ec="#c9562c", lw=1.4, ls=(0, (4, 3)), zorder=3))
    b = solid.bounds()
    a.set_xlim(-80, 82); a.set_ylim(-34, 28)
    a.set_title("Front · reference shape at 50-22 (%.0f mm wide) with the soft lip; pods dashed, housing grey"
                % (b[2] - b[0]), fontsize=12)
    t = axs[1]
    for r in top_rings:
        t.fill(r[:, 0], r[:, 1], color=F.FRAME, zorder=1)
    dmax = max(r[:, 1].max() for r in top_rings)
    t.add_patch(FancyBboxPatch((-79, dmax - 2), 23, 75, boxstyle="round,pad=0,rounding_size=9", fc=F.HOUSING, ec="none", zorder=0))
    t.plot([62, 63.5], [dmax - 2, dmax + 70], color=F.FRAME, lw=4, solid_capstyle="round")
    for cx in (-37, 37):
        t.add_patch(FancyBboxPatch((cx - 13, -4.5), 26, 16.5, boxstyle="round,pad=0,rounding_size=3",
                                   fc="none", ec="#c9562c", lw=1.4, ls=(0, (4, 3)), zorder=3))
    t.set_xlim(-80, 82); t.set_ylim(dmax + 76, -10)
    t.set_title("Top (front of the glasses at the top) · gentle wrap kept; pods dashed; housing on your left temple",
                fontsize=12)
    fig.tight_layout()
    out = os.path.join(HERE, "concept_v21.png")
    fig.savefig(out, facecolor=F.BG)
    print(out, "width %.1f height %.1f" % (b[2] - b[0], b[3] - b[1]))


if __name__ == "__main__":
    main(sys.argv[1])
