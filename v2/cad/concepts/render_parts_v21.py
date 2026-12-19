"""Pictures of the v2.1 parts (run parts_v21.py first): exploded views, one panel per part, pod and housing sections."""
import os, sys, json, pickle
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from manifold3d import Manifold, Mesh
import parts_v21 as PV

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "parts_v21")
M = pickle.load(open(os.path.join(D, "meshes.pkl"), "rb"))
META = json.load(open(os.path.join(D, "meta.json")))
BG, BLUE, RED = "#F3F1EC", "#2f5fd0", "#c0392b"
D_EDGE, D_Y = META["edge"] - PV.EDGE0, META["y0"] - PV.Y00     # where the arm joints moved (rev B is narrower)
COL = dict(front=(0.22, 0.22, 0.25), cap_mic=(0.85, 0.45, 0.20), cap_speaker=(0.20, 0.55, 0.85),
           temple_left=(0.33, 0.33, 0.37), housing_lid=(0.55, 0.58, 0.62), temple_right=(0.33, 0.33, 0.37),
           board_mic=(0.15, 0.55, 0.30), board_speaker=(0.15, 0.55, 0.30), board_main=(0.12, 0.45, 0.25),
           plug_mic=(0.93, 0.90, 0.80), plug_speaker=(0.93, 0.90, 0.80))
NAME = dict(front="front.stl\nframe front", cap_mic="cap_mic.stl\nmic pod back cover", cap_speaker="cap_speaker.stl\nspeaker pod back cover",
            temple_left="temple_left.stl\nleft arm + housing base", housing_lid="housing_lid.stl\nhousing lid",
            temple_right="temple_right.stl\nright arm")
PRINT = dict(front="front face down", cap_mic="cheek side down", cap_speaker="cheek side down",
             temple_left="head side down", housing_lid="open side down", temple_right="head side down")


def rot(az, el):
    az, el = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(el), -np.sin(el)], [0, np.sin(el), np.cos(el)]])
    return Rx @ Rz


def draw(ax, items, Rm, light=(0.35, -0.6, 0.72)):
    """items: [(trimesh, rgb, offset)]. View: Rm rotates world, then look along +y, project to (x, z)."""
    L = np.array(light, float); L /= np.linalg.norm(L)
    P, C, Dp = [], [], []
    for m, base, off in items:
        v = (m.vertices + off) @ Rm.T
        tri = v[m.faces]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        vis = n[:, 1] < 0
        sh = 0.38 + 0.62 * np.clip(n[vis] @ L, 0, 1)
        P.append(tri[vis][:, :, [0, 2]]); C.append(np.c_[np.outer(sh, base), np.ones(vis.sum())]); Dp.append(tri[vis][:, :, 1].mean(1))
    P, C, Dp = np.concatenate(P), np.clip(np.concatenate(C), 0, 1), np.concatenate(Dp)
    o = np.argsort(-Dp)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors=C[o], linewidths=0.25))
    ax.set_aspect("equal"); ax.autoscale_view(); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_facecolor("white")


def proj(p, Rm):
    q = np.asarray(p) @ Rm.T
    return q[0], q[2]


def note(ax, Rm, p, text, dxy, color=RED, fs=10):
    x, y = proj(p, Rm)
    ax.annotate(text, xy=(x, y), xytext=(x + dxy[0], y + dxy[1]), color=color, fontsize=fs, fontweight="bold",
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=color, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92))


EXP = dict(front=(0, 0, 0), cap_mic=(0, 22, 0), cap_speaker=(0, 22, 0), board_mic=(0, 12, 0), board_speaker=(0, 12, 0),
           plug_mic=(0, 12, 0), plug_speaker=(0, 12, 0), temple_left=(0, 0, 0), housing_lid=(30, 0, 0), board_main=(14, 0, 0), temple_right=(-22, 0, 0))


def exploded():
    fig, axs = plt.subplots(1, 2, figsize=(18, 8.5), dpi=130); fig.patch.set_facecolor(BG)
    h = META["housing"]
    for ax, (az, el, title) in zip(axs, ((-35, 22, "Exploded, from above"), (-30, -28, "Exploded, from below: boards slide in from behind"))):
        Rm = rot(az, el)
        items = [(M[k], COL[k], np.array(EXP[k], float)) for k in EXP]
        draw(ax, items, Rm); ax.set_title(title, fontsize=14)
        c = lambda k: M[k].bounds.mean(0) + EXP[k]
        note(ax, Rm, c("front") + (0, 0, 22), "front.stl: frame front", (0, 14))
        note(ax, Rm, c("cap_mic"), "cap_mic.stl\n(back cover, 2 × M1.2)", (30, -16), color="#b45309")
        note(ax, Rm, c("cap_speaker"), "cap_speaker.stl\n(back cover, 2 × M1.2)", (-12, -26), color="#1d4ed8")
        note(ax, Rm, c("board_mic"), "mic board\n+ plug", (24, -4), color="#166534")
        note(ax, Rm, c("board_speaker"), "speaker board\n+ plug", (-24, -4), color="#166534")
        if el > 0:
            note(ax, Rm, c("housing_lid") + (0, 0, 13), "housing_lid.stl", (8, 14))
            note(ax, Rm, c("board_main") + (0, 0, 10), "main board + Teensy", (-6, 22), color="#166534")
            note(ax, Rm, M["temple_left"].bounds.mean(0) + (0, 40, 0), "temple_left.stl\n(arm + housing base)", (10, 16))
            note(ax, Rm, c("temple_right") + (0, 30, 0), "temple_right.stl", (-10, 14))
            note(ax, Rm, (64.7 + D_EDGE, 19.0 + D_Y, 9.0), "lug: 2 screws\nfrom the head side", (34, -14), color=BLUE)
            note(ax, Rm, (-67.8 - D_EDGE - 22, 19.0 + D_Y, 12.5), "fork slides over the lug:\n2 screws from outside", (-22, 12), color=BLUE)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "parts_v21_exploded.png"), facecolor=BG); plt.close(fig)


def sheet():
    keys = ["front", "cap_mic", "cap_speaker", "temple_left", "housing_lid", "temple_right"]
    views = dict(front=(200, 12), cap_mic=(-30, -40), cap_speaker=(-30, -40), temple_left=(-60, 18),
                 housing_lid=(-120, 20), temple_right=(60, 18))
    fig, axs = plt.subplots(2, 3, figsize=(18, 10), dpi=130); fig.patch.set_facecolor(BG)
    for ax, k in zip(axs.flat, keys):
        m = M[k]
        draw(ax, [(m, COL[k], -m.bounds.mean(0))], rot(*views[k]))
        e = m.extents / 10
        extra = " (seen from behind: cable channels)" if k == "front" else ""
        ax.set_title(f"{NAME[k]}{extra}\n{e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} cm · {m.volume / 1000:.1f} cm³ · print {PRINT[k]}", fontsize=11)
    fig.suptitle("v2.1 printed parts (PETG) · sizes are X across × Y front-to-back × Z height", fontsize=12, color="#555")
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "parts_v21_sheet.png"), facecolor=BG); plt.close(fig)


def to_mf(t):
    return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def section(ax, keys, T3x4, height, title, xl, yl):
    """Slice the meshes by a plane: T3x4 maps world -> frame where the plane is z = height; plot (x, y) of that frame."""
    for k in keys:
        cs = to_mf(M[k]).transform(T3x4).slice(height)
        polys = [np.asarray(p) for p in cs.to_polygons()]
        if polys:                                   # one compound path, so holes stay open (nonzero winding)
            path = MPath.make_compound_path(*[MPath(np.vstack([p, p[:1]]), closed=True) for p in polys])
            ax.add_patch(PathPatch(path, fc=COL[k], alpha=0.95, lw=0.5, ec="k"))
    ax.set_aspect("equal"); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_title(title, fontsize=12)
    ax.set_facecolor("white"); ax.tick_params(labelsize=8)
    ax.set_xlabel("mm"); ax.grid(alpha=0.25)


def sections():
    fig = plt.figure(figsize=(18, 11), dpi=130); fig.patch.set_facecolor(BG)
    gs = fig.add_gridspec(2, 3)
    # pods from below, zoomed: where the holes are
    sub = gs[0, :].subgridspec(1, 2)
    for j, (xc, kind) in enumerate(((PV.XM, "mic"), (-PV.XM, "speaker"))):
        ax = fig.add_subplot(sub[j])
        draw(ax, [(M[k], COL[k], np.zeros(3)) for k in ("front", f"cap_{kind}", f"board_{kind}")], rot(0, -90))
        ax.set_xlim(xc - 17, xc + 17); ax.set_ylim(-13, 3)
        ax.set_title(f"{kind} pod from below ({'left' if kind == 'mic' else 'right'} lens): "
                     + ("3 mm holes under the mic ports" if kind == "mic" else "6 mm holes under the speakers") + "\n(1 mm bottom wall; the board shows green through them)", fontsize=11)
    # housing: plane through the Teensy (y = y0 + 58), seen from behind: (x, z)
    h = META["housing"]; y0 = META["y0"]
    T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)     # world (x,y,z) -> (x, z, y): plane y = c
    ax = fig.add_subplot(gs[1, 0])
    section(ax, ["temple_left", "housing_lid", "board_main"], T, y0 + 60, "Housing, cut through the Teensy (head on the left)",
            (h["xi"] - 3, h["xi"] + 26), (h["zlo"] - 2, h["zhi"] + 2))
    for txt, xy, to in (("base (part of the arm)", (h["xi"] + 0.6, h["zc"]), (h["xi"] - 2.5, h["zhi"] + 1.2)),
                        ("lid", (h["xi"] + 22.0, h["zc"] + 9), (h["xi"] + 18, h["zhi"] + 1.2)),
                        ("main board on rails", (h["mb0"] + 0.8, h["zc"] - 6), (h["xi"] + 6, h["zlo"] - 1.2)),
                        ("Teensy on 8.5 mm sockets", (h["t0"] + 0.8, h["zc"] + 2), (h["xi"] + 17, h["zlo"] - 1.2))):
        ax.annotate(txt, xy=xy, xytext=to, color=RED, fontsize=9, arrowprops=dict(arrowstyle="->", color=RED))
    ax = fig.add_subplot(gs[1, 1])
    section(ax, ["temple_left", "housing_lid", "board_main", "front"], T, y0 + 4.0,
            "Housing front bay: frame lug + lid screw", (h["xi"] - 3, h["xi"] + 14), (h["zlo"] - 2, h["zhi"] + 2))
    ax.annotate("frame lug\n(2 M2 from the head side)", xy=(64.5 + D_EDGE, 9.0), xytext=(h["xi"] + 7, h["zhi"] + 0.3), color=RED, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=RED))
    ax.annotate("lid screw boss", xy=(h["xi"] + 4.5, h["zlo"] + 3.6), xytext=(h["xi"] + 6, h["zlo"] - 1.4), color=RED, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=RED))
    ax = fig.add_subplot(gs[1, 2])
    Rm = rot(-90, 5)
    draw(ax, [(M["temple_left"], COL["temple_left"], np.zeros(3)), (M["board_main"], COL["board_main"], np.zeros(3))], Rm)
    ax.set_title("Housing base with the lid off (outside view)", fontsize=12)
    ax.set_xlim(y0 - 5, y0 + 100)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "parts_v21_sections.png"), facecolor=BG); plt.close(fig)




def pods():
    """Each pod cut three ways: through a mic/speaker, through J1, and a plan cut at the plug's height."""
    fig, axs = plt.subplots(2, 3, figsize=(19, 11), dpi=130); fig.patch.set_facecolor(BG)
    B = PV.BYC
    for row, (side, kind) in enumerate(((1, "mic"), (-1, "speaker"))):
        tf = PV.pod_tf(side)
        Rw = tf[:, :3]; t = tf[:, 3]
        inv = np.c_[Rw.T, -Rw.T @ t]                              # world -> pod-local
        perm = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)
        side_T = np.c_[perm @ inv[:, :3], perm @ inv[:, 3]]      # plane local x = c, plot (local y, z)
        keys = ["front", f"cap_{kind}", f"board_{kind}", f"plug_{kind}"]
        k = dict(color=RED, fontsize=9, arrowprops=dict(arrowstyle="->", color=RED))
        z0 = PV.Z0
        # 1) through a mic hole / speaker
        ax = axs[row, 0]
        section(ax, keys, side_T, 7.5, f"{kind} pod, cut through a {'mic hole' if kind == 'mic' else 'speaker'}"
                " (front of the glasses on the left)", (-8, 9), (-27, -15))
        if kind == "mic":
            ax.annotate("3–4.4 mm opening: the mic hears through\nits own board hole, as on the bare board", xy=(B + 1.95, z0 + 0.3), xytext=(2.5, -26.3), **k)
            ax.annotate("1.0 mm bottom wall under the board", xy=(B - 3, z0 + 0.3), xytext=(3.5, -16.0), **k)
        else:
            ax.annotate("speaker face over a plain\nround 6.0 mm hole", xy=(B, PV.SPK["seat"] - 0.5), xytext=(3.0, -26.3), **k)
            ax.annotate("air over the\nspeaker vent holes", xy=(B, PV.SPK["board"] + 1.3), xytext=(3.5, -16.0), **k)
        # 2) through J1
        ax = axs[row, 1]
        section(ax, keys, side_T, 0.0, f"{kind} pod, cut through J1 and the plug (front on the left)", (-8, 9), (-27, -15))
        if kind == "mic":
            ax.annotate("J1 + plug on top\nof the board", xy=(B + 2.5, -21.2), xytext=(-5.5, -16.0), **k)
            ax.annotate("bay: wires turn toward\nthe outer end", xy=(B + 6.2, -21.2), xytext=(4.5, -16.0), **k)
            ax.annotate("back cover (2 × M1.2 screws)", xy=(PV.YBACK - 0.7, -18.5), xytext=(1.5, -26.3), **k)
        else:
            ax.annotate("board flipped: J1 + plug\nhang under it", xy=(B + 2.5, -19.6), xytext=(-4.0, -16.0), **k)
            ax.annotate("back cover (2 × M1.2 screws)", xy=(PV.YBACK - 0.7, -18.5), xytext=(1.5, -26.3), **k)
        # 3) plan cut at the plug's height, seen from above (front of the glasses at the bottom)
        ax = axs[row, 2]
        zc = (PV.MIC["board"] + 0.8 + 1.45) if kind == "mic" else (PV.SPK["board"] - 1.45)
        section(ax, keys, inv, zc, f"{kind} pod from above, cut at the plug (front at the bottom)", (-16.5, 19.5) if side > 0 else (-19.5, 16.5), (-11, 11))
        ex = side * (PV.BW + 1.5)
        ax.annotate("cable goes up a slot open\ntoward the cheek (lay it in)", xy=(side * (PV.BW - 1.6), B + 6.0), xytext=(side * 4.0, 9.4), **k)
        ax.annotate("board slides in from behind;\nthe cover's fingers hold it", xy=(side * -8, B - 1.5), xytext=(side * 1.0, -9.6), ha="center", **k)
        ax.annotate("plug", xy=(0, B + 4.0), xytext=(side * -9.0, 8.0), **k)
        ax.annotate("M1.2 screw", xy=(-side * PV.SCR["sx"], B + 5.0), xytext=(-side * 12.0, -9.6), ha="center", **k)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "parts_v21_pods.png"), facecolor=BG); plt.close(fig)


def back_view(stl):
    """Frame front seen from the wearer's side, cable channels coloured."""
    cs, lenses, _, _ = PV.S.C.outline(stl, **PV.S.LIP)
    _, g_mic, g_spk = PV.grooves(cs, lenses)
    E, Xs = META["edge"], PV.XM + PV.BW - 1.6                     # frame half-width; where each cable leaves its pod
    fig, ax = plt.subplots(figsize=(16, 7.5), dpi=130); fig.patch.set_facecolor(BG)
    draw(ax, [(M["front"], (0.55, 0.56, 0.6), np.zeros(3))], rot(180, 0), light=(0.3, 0.8, 0.5))
    for g, col in ((g_mic, "#e07a2e"), (g_spk, "#2f72d9")):
        for p in g.to_polygons():
            p = np.asarray(p); ax.fill(-p[:, 0], p[:, 1], color=col, alpha=0.9, lw=0)
    kw = dict(fontsize=11, fontweight="bold", ha="center", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92))
    ax.annotate("speaker cable channel\n(1.6 mm wide, 2 mm deep)", xy=(0, 13.0), xytext=(0, 27), color="#1d4ed8",
                arrowprops=dict(arrowstyle="->", color="#1d4ed8"), **kw)
    ax.annotate("mic cable channel\n(2.2 mm wide)", xy=(-(E - 5.5), -5), xytext=(-40, -35), color="#b45309",
                arrowprops=dict(arrowstyle="->", color="#b45309"), **kw)
    ax.annotate("both cables enter the\nhousing here (left arm)", xy=(-(E - 2.5), 8), xytext=(-82, 30), color=RED,
                arrowprops=dict(arrowstyle="->", color=RED), **kw)
    ax.annotate("speaker cable leaves\nthe pod's outer end", xy=(Xs, -15), xytext=(36, -36), color="#1d4ed8",
                arrowprops=dict(arrowstyle="->", color="#1d4ed8"), **kw)
    ax.annotate("mic cable leaves\nthe pod's outer end", xy=(-Xs, -15), xytext=(-14, -36), color="#b45309",
                arrowprops=dict(arrowstyle="->", color="#b45309"), **kw)
    ax.annotate("lug for the right arm\n(its fork slides over it)", xy=(E + 1.0, 12.5), xytext=(82, 30), color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE), **kw)
    for sx in (1, -1):
        ax.annotate("nose pads\n(3 mm proud)" if sx == 1 else "", xy=(sx * 11.5, -3), xytext=(0, -16), color=RED,
                    arrowprops=dict(arrowstyle="->", color=RED), **kw)
    ax.set_xlim(-100, 100); ax.set_ylim(-42, 38)
    ax.set_title("Frame front from the wearer's side: the cables are pressed into the open channels (plugs on both ends stay outside)",
                 fontsize=12)
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "parts_v21_back.png"), facecolor=BG); plt.close(fig)


if __name__ == "__main__":
    exploded(); sheet(); sections(); pods(); back_view(sys.argv[1])   # reference frame STL (not in the repo)
    print("ok")
