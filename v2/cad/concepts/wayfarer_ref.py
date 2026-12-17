"""Compare a reference Wayfarer-style STL (front view) with our 50-22 frame, and mock the soft lip on it.

Run:  ../../local/venv-cad/bin/python wayfarer_ref.py /path/to/ray-ban-frame.stl
The reference STL is not copied into the repo; only this script and the PNG it writes live here.
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from manifold3d import CrossSection, OpType, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import front_concepts as F  # noqa: E402

R = JoinType.Round


def silhouette(mesh):
    """Front-view outline (Y across, Z up), centred, lens holes as separate rings."""
    v = mesh.vertices[:, [1, 2]]
    tris = []
    for f in mesh.faces:
        p = v[f]
        a = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(a) < 1e-6:
            continue
        tris.append(CrossSection([(p if a > 0 else p[::-1]).tolist()]))
    u = CrossSection.batch_boolean(tris, OpType.Add).offset(0.01, R).offset(-0.01, R)
    lo, hi = u.bounds()[:2], u.bounds()[2:]
    cx = (lo[0] + hi[0]) / 2
    holes_z = []
    u = u.translate((-cx, 0))
    return u


def lens_holes(u):
    holes = []
    for ring in u.to_polygons():
        ring = np.asarray(ring)
        a = 0.5 * np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1])
        if a < -100:                                   # the two lens openings (clockwise rings)
            holes.append(CrossSection([ring[::-1].tolist()]))
    return holes


def with_lip(u, holes, rim=2.6, drop=5.5, housing=True):
    solid = u
    for h in holes:
        solid = solid + h
    for h in holes:
        for t in np.linspace(0.1, 1.0, 10):
            solid = solid + h.translate((0, -drop * t)).offset(rim, R, 2, 48)
    solid = solid.offset(6, R, 2, 48).offset(-6, R, 2, 48)
    for h in holes:
        solid = solid - h
    return solid


def main(stl):
    mesh = trimesh.load(stl, force="mesh")
    u = silhouette(mesh)
    holes = lens_holes(u)
    zc = np.mean([h.bounds()[1] + h.bounds()[3] for h in holes]) / 2      # lens-centre height
    u = u.translate((0, -zc))
    holes = [h.translate((0, -zc)) for h in holes]
    lip = with_lip(u, holes)

    ours = F.frame(F.A_VARIANTS[0])        # our A1 at 50-22 (lens centres at z = 0)

    fig, axs = plt.subplots(1, 2, figsize=(16, 5.6), dpi=150)
    fig.patch.set_facecolor(F.BG)
    for ax in axs:
        ax.set_facecolor(F.PANEL); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_xlim(-80, 80); ax.set_ylim(-36, 30)
        for s in ax.spines.values():
            s.set_visible(False)
    a = axs[0]
    F.draw(a, u, "#9a9aa2", 1)
    for ring in ours.to_polygons():
        ring = np.asarray(ring); ring = np.vstack([ring, ring[:1]])
        a.plot(ring[:, 0], ring[:, 1], color="#c9562c", lw=1.3, zorder=3)
    a.set_title("Your model (grey) vs our current 50-22 size (orange outline)", fontsize=12)
    b = axs[1]
    F.draw(b, lip, F.FRAME, 1)
    for cx in (-35, 35):
        b.add_patch(matplotlib.patches.FancyBboxPatch((cx - 13, -24.5), 26, 6.5, boxstyle="round,pad=0,rounding_size=3",
                                                      fc="none", ec="#c9562c", lw=1.4, ls=(0, (4, 3)), zorder=3))
    b.set_title("Your model with the soft lip added (pods dashed)", fontsize=12)
    fig.tight_layout()
    out = os.path.join(HERE, "wayfarer_ref_compare.png")
    fig.savefig(out, facecolor=F.BG)
    print(out)
    w = u.bounds()
    print("model: width %.1f, height %.1f" % (w[2] - w[0], w[3] - w[1]))
    for h in holes:
        hb = h.bounds()
        print("lens opening: %.1f x %.1f, centre x %.1f" % (hb[2] - hb[0], hb[3] - hb[1], (hb[0] + hb[2]) / 2))


if __name__ == "__main__":
    main(sys.argv[1])
