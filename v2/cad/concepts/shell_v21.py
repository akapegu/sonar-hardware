"""v2.1 outer shell only (no compartments yet): reference front shape at 50-22 with wrap, soft-lip pods,
plain right temple, left temple with the rounded electronics housing.

Run:  ../../local/venv-cad/bin/python shell_v21.py /path/to/reference-frame.stl
Writes shell_v21/{front,temple_left,temple_right,assembly}.stl, assembly.glb and shell_v21_views.png.
Axes (mm) as in glasses_v2.py: X across (+X = wearer's LEFT), Y toward the ears (front face at Y = 0), Z up,
lens centres at Z = 0.
"""
import os
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from manifold3d import Manifold, CrossSection, JoinType, Mesh, triangulate

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import concept_v21 as C  # noqa: E402

R = JoinType.Round
T = 5.5                  # front thickness
EDGE_R = 1.6             # rounding of the front's front/back edges
TEMPLE_LEN = 149.0
POD = dict(x0=24.0, x1=50.0, y0=-4.5, y1=12.5, z0=-28.0, z1=-20.6, r=3.6)   # +X pod; mirrored for -X
SLIM = "--slim" in sys.argv          # no connector at the pods: wires soldered to the board, pod ~10 mm deep
if SLIM:
    # lens height scaled like the width (50/52.3 of the reference) so the front keeps the reference proportions
    LENS_H = 36.0
    RAISE = 2.5      # lens bottom raised 2.5 mm (lower half squashed): the pods move up, frame 42.8 mm tall
    POD = dict(x0=24.5, x1=49.5, y0=0.0, y1=8.6, z1=-LENS_H / 2 + RAISE - 0.1, r=2.6)
    POD["z0"] = POD["z1"] - 5.5
    LIP = dict(lip_drop=3.3, lip_rim=3.0, lens_h=LENS_H, raise_bottom=RAISE)   # lower rim just hides the 5.5 mm pod
else:
    LIP = dict()
H_THICK = 22.7           # housing thickness (X), set by the 8.5 mm Teensy sockets
H_LEN, H_H = 76.0, 26.0  # housing length (Y) and height (Z)
H_THIN = 10.0            # front part: main board + low parts + JST plugs (2.9 mm) + walls
H_THICK_FROM = 36.0      # Teensy (36 mm of the 66 mm board, USB end at the back) starts here, from the housing front


def wrap(x):
    """Front-face set-back (Y) along the width, from the reference frame: flat to |x| 30, ~8.5 mm at the ends."""
    t = np.clip((np.abs(x) - 30.0) / 34.0, 0, None)
    return 8.5 * t ** 2.8


def prism(cs, y0, y1):
    return cs.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def rounded_prism(cs, thick, r, n=6):
    """Extrude with both faces' edges rounded (stack of thin offset slabs)."""
    parts = [prism(cs, r, thick - r)]
    for i in range(n):
        d = (i + 0.5) * r / n                      # distance from the face
        inset = r - np.sqrt(max(r * r - (r - d) ** 2, 0.0))
        c = cs.offset(-inset, R, 2, 32)
        a, b = i * r / n, (i + 1) * r / n
        parts += [prism(c, a, b), prism(c, thick - b, thick - a)]
    return Manifold.batch_boolean(parts, __import__("manifold3d").OpType.Add)


def _resample(p, step=0.35):
    q = np.vstack([p, p[:1]]); seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]; n = max(12, int(s[-1] / step))
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]


def smooth_rounded_prism(cs, thick, r, n=10, back_zone=None, back_r=0.4):
    """Like rounded_prism, but the edge rounding is a true quarter-circle loft (no steps). The sharp convex corners
    (hinge ends) are rounded first, only there, so the inset never folds over.
    back_zone: where cable channels are cut into the back face the back rounding shrinks to back_r, so the ridges
    beside a channel keep their width instead of being rounded to a knife edge."""
    def folds(c):                                                        # vertices where an r inset folds over
        out = []
        for p in c.to_polygons():
            p = _resample(np.asarray(p, float))
            t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
            q = p + np.c_[-t[:, 1], t[:, 0]] * r
            out += list(p[np.sum((np.roll(p, -1, 0) - p) * (np.roll(q, -1, 0) - q), 1) <= 0])
        return out
    bad = folds(cs)
    if bad:                                                              # round just those corners (r + 0.1)
        zone = CrossSection.batch_boolean([CrossSection.circle(2.4, 32).translate(tuple(v)) for v in bad],
                                          __import__("manifold3d").OpType.Add)
        cs = (cs - zone) + (cs.offset(-r - 0.1, R, 2, 48).offset(r + 0.1, R, 2, 48) ^ zone)
    loops = [_resample(np.asarray(p, float)) for p in cs.to_polygons()]
    segs = np.vstack([np.c_[p, np.roll(p, -1, 0)] for p in loops])       # all boundary segments (ax, az, bx, bz)
    L = 2 * (n + 1)
    verts, tris, rings, base = [], [], [], 0
    for p in loops:
        t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nrm = np.c_[-t[:, 1], t[:, 0]]                                   # toward the material
        # wall thickness along the normal (2D ray cast); thin walls (the 2.8 mm top rim) get a smaller inset
        d = segs[None, :, 2:] - segs[None, :, :2]
        w = segs[None, :, :2] - p[:, None, :]
        den = nrm[:, None, 0] * d[..., 1] - nrm[:, None, 1] * d[..., 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            tt = (w[..., 0] * d[..., 1] - w[..., 1] * d[..., 0]) / den
            ss = (w[..., 0] * nrm[:, None, 1] - w[..., 1] * nrm[:, None, 0]) / den
        tt = np.where((np.abs(den) > 1e-12) & (tt > 1e-3) & (ss >= 0) & (ss <= 1), tt, np.inf)
        rx = np.minimum(r, 0.45 * tt.min(1))
        k = 7                                                            # smooth along the loop, never above the limit
        rx = np.minimum(rx, np.convolve(np.r_[rx[-k:], rx, rx[:k]], np.ones(2 * k + 1) / (2 * k + 1), "valid"))
        N = len(p)
        rb = rx
        if back_zone is not None:
            from matplotlib.path import Path as _P
            vs, cd = [], []
            for q in back_zone.to_polygons():
                q = np.asarray(q); vs += list(q) + [q[0]]; cd += [_P.MOVETO] + [_P.LINETO] * (len(q) - 1) + [_P.CLOSEPOLY]
            inside = _P(vs, cd).contains_points(p) if vs else np.zeros(N, bool)
            rb = np.where(inside, np.minimum(rx, back_r), rx)
            rb = np.minimum(rx, np.convolve(np.r_[rb[-k:], rb, rb[:k]], np.ones(2 * k + 1) / (2 * k + 1), "valid"))
        # front face (y = 0) prints on the bed: a 45 deg chamfer up to where the round gets steeper than 45 deg,
        # so no overhang exceeds 45 deg; the back face (top when printing) keeps the full quarter round
        ts = np.arctan2(rx, r)
        prof = [(np.zeros(N), rx * (1 - np.sin(ts)) + r * (1 - np.cos(ts)))]
        for u in np.linspace(0, 1, n + 1)[1:]:
            a = ts + (np.pi / 2 - ts) * u
            prof.append((r * (1 - np.cos(a)), rx * (1 - np.sin(a))))
        for a in np.linspace(np.pi / 2, 0, n + 1):
            prof.append((thick - r * (1 - np.cos(a)) + 0 * rb, rb * (1 - np.sin(a))))
        for y, ins in prof:
            q = p + nrm * ins[:, None]
            verts.append(np.c_[q[:, 0], y, q[:, 1]])
        i = np.arange(N); i1 = (i + 1) % N
        for j in range(L - 1):
            a_, b_, c_, d_ = base + j * N + i, base + j * N + i1, base + (j + 1) * N + i1, base + (j + 1) * N + i
            tris += [np.c_[a_, d_, b_], np.c_[b_, d_, c_]]
        rings.append((base, N, p, nrm, [prof[0][1], prof[-1][1]]))
        base += N * L

    def cap(j, flip):
        polys = [p + nrm * ins[0 if j == 0 else 1][:, None] for _, _, p, nrm, ins in rings]
        idx = np.concatenate([b0 + j * N + np.arange(N) for b0, N, _, _, _ in rings])[triangulate(polys)]
        return idx[:, ::-1] if flip else idx
    tris = np.vstack(tris + [cap(0, False), cap(L - 1, True)])
    return Manifold(Mesh(vert_properties=np.vstack(verts).astype(np.float32), tri_verts=tris.astype(np.uint32)))


def rbox(x0, x1, y0, y1, z0, z1, r):
    r = min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3, (z1 - z0) / 2 - 1e-3)
    s = Manifold.sphere(r, 40)
    return Manifold.batch_hull([s.translate((x, y, z)) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)
                                for z in (z0 + r, z1 - r)])


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


FADE = 14.0              # mm over which a pod grows out of the rim at each end


def rim_bottom(cs, x):
    """Lowest Z of the front outline at X = x (the lower rim's bottom edge)."""
    return (cs ^ CrossSection.square((0.4, 200)).translate((x - 0.2, -100))).bounds()[1]


def rim_top(cs, x):
    """Top of the lower rim at X = x (the lens opening's bottom edge)."""
    st = cs ^ CrossSection.square((0.4, 200)).translate((x - 0.2, -100))
    lo = min((np.asarray(q) for q in st.to_polygons()), key=lambda q: q[:, 1].min())
    return float(lo[:, 1].max())


def pod_section(x, k, zb, top=None):
    """Pod cross-section (Y-Z) at X = x: k = 0 sits inside the rim (bottom edge zb), k = 1 is the full pod.
    top: the full pod's top (default POD z1); the pods pass the lens bottom so the top runs on from the rim."""
    p = POD
    y0, y1 = 0.8 + (p["y0"] - 0.8) * k, T - 0.8 + (p["y1"] - T + 0.8) * k
    xc = (p["x0"] + p["x1"]) / 2
    u = (abs(x) - xc) / ((p["x1"] - p["x0"]) / 2 + FADE)
    zfull = p["z0"] - p.get("curve", 0.5 if SLIM else 1.2) * max(0.0, 1 - u * u)   # gently curved bottom, deepest mid-pod
    z0 = zb + 0.6 + (zfull - zb - 0.6) * k
    z1 = zb + 2.6 + ((p["z1"] if top is None else top) - zb - 2.6) * k
    r = min(p["r"] * (0.35 + 0.65 * k), (y1 - y0) / 2 - 0.05, (z1 - z0) / 2 - 0.05)
    c = CrossSection.square((y1 - y0 - 2 * r, z1 - z0 - 2 * r)).translate((y0 + r, z0 + r)).offset(r, R, 2, 64)
    return c.extrude(0.05).transform([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, 0]])


def pod_loft(side, cs):
    p = POD
    xs = np.arange(p["x0"] - FADE, p["x1"] + FADE + 0.01, 0.5)

    def k(x):
        d = max(p["x0"] - x, x - p["x1"], 0.0) / FADE
        return 0.5 * (1 + np.cos(np.pi * min(d, 1.0)))
    edge = max(-cs.bounds()[0], cs.bounds()[2])
    xs = [x for x in xs if k(x) > 0.03 and x < edge - 3.0]      # past the rim's end there is nothing to blend into
    plates = [pod_section(side * x, k(x), rim_bottom(cs, side * x), float(np.clip(rim_top(cs, side * x) - 0.02, p["z1"], p["z1"] + 1.0)))
              for x in xs]
    return Manifold.batch_boolean([Manifold.batch_hull([a, b]) for a, b in zip(plates, plates[1:])],
                                  __import__("manifold3d").OpType.Add)


def front_part(cs, lenses):
    f = smooth_rounded_prism(cs, T, EDGE_R)
    hole = None
    for l in lenses:
        h = prism(l, -30, 40)
        hole = h if hole is None else hole + h
    for side in (1, -1):                            # pods: lofted out of the lower rim, fading in at both ends
        f = f + (pod_loft(side, cs) - hole)
    f = f.refine_to_length(1.5)
    return f.warp_batch(lambda v: np.c_[v[:, 0], v[:, 1] + wrap(v[:, 0]), v[:, 2]])


def temple(side, x_mid, y0, zh, housing=False):
    key = np.array([(0, 0.0), (40, -0.5), (95, -1.5), (110, -4.0), (124, -11.0), (TEMPLE_LEN - 12, -21.0)])
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(key, axis=0), axis=1))]
    ss = np.linspace(0, s_[-1], 28)
    pts = list(zip(np.interp(ss, s_, key[:, 0]), np.interp(ss, s_, key[:, 1])))
    hs = list(np.interp(ss, s_, [8.5, 7.5, 6.5, 6.0, 5.5, 5.0]))
    blobs = [rbox(x_mid - 2, x_mid + 2, y0 + dy - 1, y0 + dy + 1, zh + dz - h / 2, zh + dz + h / 2, 1.9)
             for (dy, dz), h in zip(pts, hs)]
    t = Manifold.batch_boolean([Manifold.batch_hull([a, b]) for a, b in zip(blobs, blobs[1:])],
                               __import__("manifold3d").OpType.Add)
    if housing:
        xi = x_mid - 2 if side > 0 else x_mid + 2           # inner face at the temple's inner face
        xo = xi + side * H_THICK
        xa, xb = min(xi, xo), max(xi, xo)
        xc = min(xi, xi + side * 15), max(xi, xi + side * 15)
        zc = zh - 6.5                                         # housing top stays level with the brow
        # flat sides, small edge rounds: thin over the front of the board, full thickness only over the Teensy
        xs = min(xi, xi + side * H_THIN), max(xi, xi + side * H_THIN)
        zlo, zhi = zc - H_H / 2, zc + H_H / 2
        thin = rbox(xs[0], xs[1], y0, y0 + H_THICK_FROM - 4, zlo, zhi, 2.5)
        step = Manifold.batch_hull([                          # short straight slope up to full thickness
            rbox(xs[0], xs[1], y0 + H_THICK_FROM - 10, y0 + H_THICK_FROM - 4, zlo, zhi, 2.5),
            rbox(xa, xb, y0 + H_THICK_FROM, y0 + H_LEN, zlo, zhi, 2.5)])
        peb = thin + step
        t = t + peb
    return t


def to_trimesh(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


def render(parts, out=None):
    views = [("Front", (0, 2), (0, 1, 0), False), ("Three-quarter", None, None, True),
             ("Top", (0, 1), (0, 0, -1), False), ("Left side (housing)", (1, 2), (-1, 0, 0), False)]
    fig, axs = plt.subplots(2, 2, figsize=(15, 10), dpi=140)
    fig.patch.set_facecolor("#F3F1EC")
    light = np.array([0.35, -0.6, 0.72]); light /= np.linalg.norm(light)
    for ax, (title, axes, look, iso) in zip(axs.flat, views):
        polys, cols, depths = [], [], []
        for m, base in parts:
            v, f = m.vertices, m.faces
            if iso:
                az, el = np.radians(-35), np.radians(22)
                Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
                Rx = np.array([[1, 0, 0], [0, np.cos(el), -np.sin(el)], [0, np.sin(el), np.cos(el)]])
                v = v @ Rz.T @ Rx.T
                lk, ax2 = np.array([0, 1, 0.0]), (0, 2)
            else:
                lk, ax2 = np.asarray(look, float), axes
            tri = v[f]
            n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            vis = (n @ -lk) > 0
            sh = 0.35 + 0.65 * np.clip(n[vis] @ light, 0, 1)
            polys.append(tri[vis][:, :, list(ax2)])
            cols.append(np.c_[np.outer(sh, base), np.ones(vis.sum())])
            depths.append(tri[vis].mean(1) @ lk)
        P, Cc, D = np.concatenate(polys), np.concatenate(cols), np.concatenate(depths)
        o = np.argsort(-D)
        ax.add_collection(PolyCollection(P[o], facecolors=np.clip(Cc[o], 0, 1), edgecolors=np.clip(Cc[o], 0, 1), linewidths=0.3))
        ax.set_aspect("equal"); ax.autoscale_view(); ax.set_title(title, fontsize=13)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("#FFFFFF")
        if title == "Top":
            ax.invert_yaxis()
        if title.startswith("Left"):
            ax.invert_xaxis()
        for s in ax.spines.values():
            s.set_visible(False)
    fig.tight_layout()
    return fig, axs


def dim(ax, p0, p1, text, off=(0, 0), color="#2f5fd0"):
    """Dimension line between two points (view coordinates, mm), label in cm."""
    a = np.add(p0, off); b = np.add(p1, off)
    ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<->", color=color, lw=1.2, shrinkA=0, shrinkB=0))
    for p, q in ((p0, a), (p1, b)):
        if off != (0, 0):
            ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=0.6, ls=":")
    m = (a + b) / 2
    ax.text(m[0], m[1], text, color=color, fontsize=11, fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9))


def main(stl):
    cs, lenses, _, _ = C.outline(stl, **LIP)
    front = front_part(cs, lenses)
    b = cs.bounds()
    edge = max(-b[0], b[2])
    end = cs ^ CrossSection.square((10, 100)).translate((edge - 1.0, -50))
    eb = end.bounds()
    zh = (eb[1] + eb[3]) / 2
    y0 = float(wrap(edge)) + T - 0.5
    tl = temple(1, edge - 2.5, y0, zh, housing=True)
    tr = temple(-1, -(edge - 2.5), y0, zh)
    od = os.path.join(HERE, "shell_v21_slim" if SLIM else "shell_v21"); os.makedirs(od, exist_ok=True)
    meshes = {"front": to_trimesh(front), "temple_left": to_trimesh(tl), "temple_right": to_trimesh(tr)}
    for k, m in meshes.items():
        m.export(os.path.join(od, k + ".stl"))
    asm = trimesh.util.concatenate(list(meshes.values()))
    asm.export(os.path.join(od, "assembly.stl"))
    scene = trimesh.Scene()
    for k, m in meshes.items():
        m = m.copy()
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=[40, 40, 44, 255] if k == "front" else [62, 62, 68, 255], roughnessFactor=0.6))
        scene.add_geometry(m, node_name=k)
    scene.export(os.path.join(od, "assembly.glb"))
    dark, mid = np.array([0.22, 0.22, 0.24]), np.array([0.30, 0.30, 0.33])
    fig, axs = render([(meshes["front"], dark), (meshes["temple_left"], mid), (meshes["temple_right"], mid)], None)
    fb, tb, ab_ = meshes["front"].bounds, meshes["temple_left"].bounds, asm.bounds
    cm = lambda v: "%.1f cm" % (v / 10)
    fr, top, side = axs[0, 0], axs[1, 0], axs[1, 1]
    dim(fr, (fb[0][0], fb[1][2]), (fb[1][0], fb[1][2]), "width " + cm(fb[1][0] - fb[0][0]), off=(0, 6))
    dim(fr, (fb[0][0], fb[0][2]), (fb[0][0], fb[1][2]), cm(fb[1][2] - fb[0][2]), off=(-7, 0))
    p = POD
    dim(fr, (-p["x1"], p["z0"]), (-p["x0"], p["z0"]), "pod " + cm(p["x1"] - p["x0"]), off=(0, -5))
    hx0 = edge - 4.5; hx1 = hx0 + H_THICK
    dim(top, (hx0, y0 + H_LEN), (hx1, y0 + H_LEN), cm(H_THICK), off=(0, 6))
    dim(top, (hx0, y0 + 8), (hx0 + H_THIN, y0 + 8), cm(H_THIN), off=(0, 0))
    dim(top, (hx1, y0 + H_THICK_FROM), (hx1, y0 + H_LEN), "Teensy part " + cm(H_LEN - H_THICK_FROM), off=(7, 0))
    dim(side, (y0, zh - 6.5 - H_H / 2), (y0 + H_LEN, zh - 6.5 - H_H / 2), "housing " + cm(H_LEN), off=(0, -6))
    note = dict(color="#c0392b", fontsize=10, fontweight="bold", ha="left", va="center")
    top.annotate("main board + cable plugs\n(near the frame)", xy=(hx0 + 5, y0 + 14), xytext=(hx1 + 6, y0 + 10),
                 arrowprops=dict(arrowstyle="->", color="#c0392b"), **note)
    top.annotate("Teensy", xy=(hx0 + 14, y0 + 56), xytext=(hx1 + 6, y0 + 30),
                 arrowprops=dict(arrowstyle="->", color="#c0392b"), **note)
    top.annotate("USB out the back\n(cable goes behind the ear)", xy=(hx0 + 14, y0 + H_LEN), xytext=(hx1 + 6, y0 + H_LEN + 14),
                 arrowprops=dict(arrowstyle="->", color="#c0392b"), **note)
    top.set_xlim(top.get_xlim()[0], hx1 + 75)
    dim(top, (fb[0][0], ab_[0][1]), (fb[0][0], ab_[1][1]), cm(ab_[1][1] - ab_[0][1]), off=(-8, 0))
    dim(top, (-p["x1"], p["y0"] + float(wrap(37))), (-p["x1"], p["y1"] + float(wrap(37))),
        "pod " + "%.2f cm" % ((p["y1"] - p["y0"]) / 10), off=(-14, 0))
    dim(side, (y0, zh - 6.5 - H_H / 2), (y0, zh - 6.5 + H_H / 2), cm(H_H), off=(-6, 0))
    dim(side, (ab_[0][1], tb[1][2]), (tb[1][1], tb[1][2]), "front to temple tip " + cm(tb[1][1] - ab_[0][1]), off=(0, 6))
    fig.savefig(os.path.join(HERE, "shell_v21_slim_views.png" if SLIM else "shell_v21_views.png"), facecolor="#F3F1EC")
    ab = asm.bounds
    print("front width %.1f, hinge z %.1f, assembly extents %s" % (b[2] - b[0], zh, np.round(ab[1] - ab[0], 1)))
    for k, m in meshes.items():
        print(k, "watertight", m.is_watertight, "faces", len(m.faces))


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
