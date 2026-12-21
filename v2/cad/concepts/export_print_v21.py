"""Print pack for the v2.1 frame: the four STLs turned to their print orientation and set on the bed,
plus a picture of each part on the bed with the faces that need support in red.

Run after parts_v21.py:  export_print_v21.py   ->  print_v21/*.stl, print_v21/print_bed.png
"""
import json
import os

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "parts_v21"), os.path.join(HERE, "print_v21")


def rx(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), (1, 0, 0))


def ry(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), (0, 1, 0))


def rz(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), (0, 0, 1))


META = json.load(open(os.path.join(SRC, "meta.json")))
TOE = META["toe"]                               # arms toed in
# part -> (rotation taking its print "up" to +Z, how it lies, numbered file name); the arms are first turned back by
# their toe-in, so their flat faces lie flat on the bed
PARTS = {
    "front": (rx(90), "front face down", "1_front"),
    "temple_left": (ry(-90) @ rz(-TOE), "head side down", "2_temple_left"),
    "housing_lid": (ry(-90) @ rz(-TOE), "open side down", "3_housing_lid"),
    "temple_right": (ry(90) @ rz(TOE), "head side down", "4_temple_right"),
}
SUPPORT_DEG, LIFT = 45.0, 1.0        # faces past 45 deg from vertical, above the first layers (bed-edge rounding prints fine)
FLAT = 0.98                          # near-flat ceilings: the slicer bridges them, no support


def orient(tm, R):
    tm = tm.copy()
    tm.apply_transform(R)
    lo, hi = tm.bounds
    tm.apply_translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    return tm


def overhangs(tm):
    """0 = fine, 1 = bridge (flat ceiling, no support), 2 = needs support."""
    down = -tm.face_normals[:, 2]
    over = (down > np.cos(np.radians(SUPPORT_DEG)) + 1e-3) & (tm.triangles_center[:, 2] > LIFT)
    return np.where(over, np.where(down > FLAT, 1, 2), 0)


def render(ax, tm, sup, title, below=False):
    eye = np.array([-1.0, -1.6, -1.3 if below else 1.1])
    lo, hi = tm.bounds
    bed = trimesh.creation.box(extents=(hi[0] - lo[0] + 12, hi[1] - lo[1] + 12, 0.6))
    bed.apply_translation((0, 0, -0.3))
    meshes = [(tm, sup, (0.62, 0.64, 0.68))] if below else \
        [(bed, np.zeros(len(bed.faces), int), (0.80, 0.80, 0.78)), (tm, sup, (0.62, 0.64, 0.68))]
    render_scene(ax, meshes, eye, 640, 420)
    ax.set_title(title, fontsize=10)


def render_scene(ax, meshes, eye, W, H):
    fwd = -np.array(eye) / np.linalg.norm(eye)
    right = np.cross(fwd, (0, 0, 1.0)); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    allv = np.vstack([m[0].vertices for m in meshes])
    P = np.c_[np.einsum("ij,j->i", allv, right), np.einsum("ij,j->i", allv, up)]
    span = max(np.ptp(P[:, 0]) / W, np.ptp(P[:, 1]) / H) * 1.08
    cx, cy = (P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2
    img = np.ones((H, W, 3)); zb = np.full((H, W), np.inf)
    light = -fwd * 0.8 + up * 0.5 + right * 0.3; light /= np.linalg.norm(light)
    for m, red, col in meshes:
        V = m.vertices
        X = (np.einsum("ij,j->i", V, right) - cx) / span + W / 2; Y = H / 2 - (np.einsum("ij,j->i", V, up) - cy) / span; Z = np.einsum("ij,j->i", V, fwd)
        n = m.face_normals; vis = (np.einsum("ij,j->i", n, fwd)) < 0
        sh = 0.3 + 0.7 * np.clip(np.einsum("ij,j->i", n, light), 0, 1)
        for i in np.where(vis)[0]:
            f = m.faces[i]; xs, ys, zs = X[f], Y[f], Z[f]
            x0, x1 = max(int(xs.min()), 0), min(int(xs.max()) + 1, W - 1)
            y0, y1 = max(int(ys.min()), 0), min(int(ys.max()) + 1, H - 1)
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(d) < 1e-12:
                continue
            l1 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
            l2 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
            l3 = 1 - l1 - l2
            ok = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
            z = l1 * zs[0] + l2 * zs[1] + l3 * zs[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            sel = ok & (z < sub)
            sub[sel] = z[sel]
            c = np.array(((col), (1.0, 0.8, 0.1), (0.95, 0.12, 0.08))[red[i]])
            img[y0:y1 + 1, x0:x1 + 1][sel] = c * sh[i]
    ax.imshow(np.clip(img, 0, 1)); ax.set_axis_off()


def main():
    os.makedirs(OUT, exist_ok=True)
    fig, axs = plt.subplots(2, 4, figsize=(19, 8))
    info = {}
    for k, (nm, (R, how, fname)) in enumerate(PARTS.items()):
        ax, ax2 = axs.ravel()[2 * k], axs.ravel()[2 * k + 1]
        tm = orient(trimesh.load(os.path.join(SRC, f"{nm}.stl")), R)
        assert tm.is_watertight, nm
        tm.export(os.path.join(OUT, f"{fname}.stl"))
        if nm == "front":
            # Cut the exact printed pockets out of the front, retaining the
            # neighbouring curved rim and cable exit for a cheap test print.
            from check_fit import solid
            from parts_v21 import box, to_tm
            front = solid(os.path.join(SRC, "front.stl"))
            od = os.path.join(OUT, "fit_tests")
            os.makedirs(od, exist_ok=True)
            for kind, xa, xb in (("mic", 23, 62), ("speaker", -62, -23)):
                clip = front ^ box(xa, xb, -1, 30, -25, -9)
                test = orient(to_tm(clip), R)
                path = os.path.join(od, kind + "_pod.stl")
                test.export(path)
                solid(path)
                print(kind, "test piece", round(test.volume / 1000, 2), "cm³")
        sup = overhangs(tm)
        size = tm.extents
        info[fname] = dict(lies=how, size_mm=[round(float(v), 1) for v in size], height_mm=round(float(size[2]), 1),
                           cm3=round(float(tm.volume) / 1000, 2), support_mm2=round(float(tm.area_faces[sup == 2].sum())),
                           bridge_mm2=round(float(tm.area_faces[sup == 1].sum())))
        render(ax, tm, sup, f"{fname}.stl: {how}\n{size[0]:.0f} × {size[1]:.0f} mm on the bed, {size[2]:.1f} mm tall")
        render(ax2, tm, sup, "same part seen from under the bed", below=True)
    fig.suptitle("Each part as it sits on the print bed (files are already turned this way).  Red marks steep overhangs. Check yellow bridges in the slicer.", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "print_bed.png"), dpi=110)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
