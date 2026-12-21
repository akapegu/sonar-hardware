"""v2.1 printable parts: the shell_v21 --slim outer shape with everything cut in.

Parts (all PETG):
  front.stl        frame front: pod pockets open toward the cheek, open cable grooves on the back face, rear lugs
Pods are open at the back (toward the cheek): each board slides in from behind with J1 and its plug on, and J1 +
plug sit at the open back (the plug pokes out ~1.2 mm). The 3 mm mic holes are in the pod's 1 mm bottom wall; the
speaker pod has a window under J1 so the speakers sit 1.57 mm from the outside, over 6 mm holes. The cable rises
behind the pod into an open groove along its top-back edge and goes up the corner slot to its channel, so a cable
with a plug on each end is laid in, never threaded. The housing's cable windows are open to the lid joint.
  temple_left.stl  left arm + housing base (flat wall against the head, rails for the main board)
  housing_lid.stl  housing lid: thin over the main board, wide over the Teensy; USB opening, vents, button pinhole
  temple_right.stl right arm: ends in one U that slides forward over the frame's lug and lofts smoothly into the arm
Screws: 2 x M2x5 countersunk (left arm into the frame lug, from the head side), 2 x M2x6 countersunk (right arm,
from outside through the U into the lug), 3 x M2x8 countersunk (lid).
Each pod board is held in by a strip of tape over each bare board end (on the pod's solid end walls), not over the plug.

Run: parts_v21.py <reference-frame.stl>   -> parts_v21/*.stl, parts_v21_*.png
Axes as shell_v21: X across (+X = wearer's left), Y toward the ears, Z up.
"""
import sys, os, json
sys.argv.append("--slim")
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from manifold3d import Manifold, CrossSection, OpType, JoinType
import shell_v21 as S
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../pcb"))
import design as D

# rev B (first test print, 19 Dec 2026): 127 mm wide (was 50-22, 133 mm: it slid off), pods 4.5 mm further out
# (EchoSpeech CHI'23 4.3: the mic/speaker nearest the nose did worst), pods open toward the cheek (every inside face
# prints without support), slide-on right arm, both arms toed in 1 deg.
S.C.LENS_W, S.C.DBL = 48.0, 20.0
EDGE0 = 65.5                                # frame half-width the arm/lug numbers below were drawn at (50-22)
TOE = 1.0                                   # arms angled inward (deg): light grip; PETG arms can be warmed and bent in more

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "parts_v21")
R = S.R
box, rbox, wrap, T = S.box, S.rbox, S.wrap, S.T
U = lambda ms: Manifold.batch_boolean(list(ms), OpType.Add)
U2 = lambda cs: CrossSection.batch_boolean(list(cs), OpType.Add)

# ------------------------------------------------------------------ pods
# J1 (JST SH side-entry header) stays on the pod boards and the cable's plug stays on it. Datasheet (JST eSH):
# header 2.9 tall, 4.25 deep, 6.0 (4-pin) / 8.0 (6-pin) wide; plug with flange 7.0 / 9.0 wide, 2.8 thick, mated
# 6.25 long, i.e. the plug ends ~2 mm past the header's mouth, which sits 0.5 mm inside the board's back edge.
S.POD["y1"] = 8.25                          # 0.8 front wall + 7.4 pocket + 0.05: the back is open, J1 + plug sit at
                                            # the board's back edge and the plug pokes out of the pod (rev C)
Y1_NOSE = S.POD["y1"]                       # full depth all along: the board slides in from the back
S.POD["z0"] = S.POD["z1"] - 5.5             # 5.5 mm: the floors follow the real underside, so 0.5 mm came free
LENS_C = S.C.DBL / 2 + S.C.LENS_W / 2       # lens centre (34)
XM = LENS_C + 7.5                           # pod centre: inner mic/speaker under the lens centre, outer one 15 mm out
POD_HALF = 14.8                             # 29.6 mm: 22.5 mm slot + 3.55 mm end walls (where the tape sticks)
S.POD["x0"], S.POD["x1"] = XM - POD_HALF, XM + POD_HALF
CORNER_R, CORNER_X = 6.0, 52.0              # lower outer corner: a 6 mm round centred at |x| 52, blended up the side
X_END = S.POD["x1"] - 0.3                   # the pod's outer end: a plane |x| = X_END (the frame's bend leaves it be)
S.POD["r"] = 1.2                            # small edge round
P = S.POD
XA, XB = XM - 11, XM + 11                   # board ends (22 mm board)


def chord(ax):
    return float(wrap(XA) + (wrap(XB) - wrap(XA)) * (ax - XA) / (XB - XA))


_old_section = S.pod_section


def depth(ax):
    """Pod depth along its length: shallow on the nose side, full depth from just inside the plug outward."""
    t = np.clip((ax - (XM - 9.3)) / 3.1, 0.0, 1.0)
    t = t * t * (3 - 2 * t)
    return Y1_NOSE + (P["y1"] - Y1_NOSE) * t


def pod_section(x, k, zb, top=None):
    """As shell_v21, but the back face follows the straight board, not the frame's curve (keeps the back wall),
    and the depth steps down on the nose side."""
    extra = chord(abs(x)) - float(wrap(abs(x)))     # back face: one flat plane (the tape lies flat on it)
    y1, z0 = P["y1"], P["z0"]
    P["y1"] = depth(abs(x)) + extra
    if abs(x) > CORNER_X - 1.0:                    # keep the pod underside just inside the curved rim profile
        xc, half = (P["x0"] + P["x1"]) / 2, (P["x1"] - P["x0"]) / 2 + S.FADE
        bow = 0.5 * max(0.0, 1 - ((abs(x) - xc) / half) ** 2)              # (shell's gently curved bottom)
        tp = P["z1"] if top is None else top
        P["z0"] = min(max(z0, zb + P.get("bottom_lift", 0.22) + bow), tp - 1.5)
    try:
        return _old_section(x, k, zb, top)
    finally:
        P["y1"], P["z0"] = y1, z0


S.pod_section = pod_section

TH = np.arctan2(float(wrap(XB) - wrap(XA)), 22.0)          # board angle in the curved frame (~6.9 deg)
YC = (float(wrap(XA)) + float(wrap(XB))) / 2 + (P["y0"] + P["y1"]) / 2


def pod_tf(side):
    """3x4: pod-local (x along the board, y front->back, global z) -> global."""
    a = side * TH
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0, side * XM], [s, c, 0, YC], [0, 0, 1, 0]], float)


BW, BH = D.SMALL_W / 2 + 0.25, D.SMALL_H / 2 + 0.2   # allow for print variation and dressed panel tabs
BYC = -(P["y1"] - P["y0"]) / 2 + 0.8 + BH   # board centre (pod-local y): board right behind the 0.8 mm front wall
LEDGE = 9.75                                 # ceiling cavity half-length: the board's bare ends press on ledges
Z0, Z1 = P["z0"], P["z1"]                   # -21.1 .. -15.6
ZB = Z0 - 0.48                              # real underside: the curved bottom bulges ~0.5 mm below z0 (measured)
JST = dict(h=2.95, hdr_back=-1.25 - 0.7, plug_end=5.0)   # mated height; header back incl. pin tails; plug end (rel. BYC)
# Mic board components face up. The mic port is offset from the package centre.
# C1 and C2 can be 1.8 mm tall before solder (Murata GRM31C5C1H104JA01L).
MIC = dict(board=ZB + 1.0, jw=4.9)                         # 1.0 mm bottom wall under the board
MIC["top"] = MIC["board"] + 0.8 + 0.25 + JST["h"] + 0.3    # roof over J1 + plug (0.25: board slot clearance)
# speaker board flipped: speakers and J1 hang below it. J1 + plug (2.95) are taller than a speaker (1.48): J1 sits in
# a window through the bottom wall (visible from below), so the speaker faces sit only 1.57 mm up, each over a plain
# round 6.0 mm hole (the 5.1 mm max body has 0.45 mm radial clearance when centred).
SPK = dict(jfloor=ZB, jw=3.9)                               # window under J1 (plug flange 7.0 wide)
SPK["board"] = SPK["jfloor"] + 0.1 + JST["h"]               # board bottom: J1/plug under it, 0.1 inside the outside
SPK["seat"] = SPK["board"] - 1.48                           # speaker faces (1.48 tall)
SPK_AIR = 0.5                                               # air over the speakers' back vents
# board retention: a strip of tape over each bare board end, stuck to the pod's back face (no clips, no screws)
YBACK = P["y1"] / 2                         # pod back face (pod-local y)
GROOVE_W = 1.8                              # open cable groove along the pod's top-back edge (pod-local y width)
SLOT_C = 0.25                               # board slot taller than the 0.8 mm board, so it slides in
FIT = 0.2                                   # FDM fit per side


def outer(side, a, b):
    """x-range from a (toward the nose) to b (toward the pod's outer end), pod-local."""
    return (a, b) if side > 0 else (-b, -a)


def cyl(axis, a, b, r, cx, cy, seg=40):
    """Cylinder along axis 'x'|'y'|'z' from a to b; (cx, cy) are the other two coordinates in order."""
    m = Manifold.cylinder(b - a, r, r, seg)
    if axis == "z":
        return m.translate((cx, cy, a))
    if axis == "y":
        return m.rotate((-90, 0, 0)).translate((cx, a, cy))
    return m.rotate((0, 90, 0)).translate((a, cx, cy))


def cone_z(z_lo, z_hi, r_lo, r_hi, x, y):
    return Manifold.cylinder(z_hi - z_lo, r_lo, r_hi, 40).translate((x, y, z_lo))


def teardrop(axis, a, b, r, c1, c2, seg=40):
    """Hole with a 45 deg roof toward +Y (up when the front prints face down), so it needs no support.
    axis 'z': (c1, c2) = (x, y); axis 'x': (c1, c2) = (y, z)."""
    if axis == "z":
        c = CrossSection.batch_hull([CrossSection.circle(r, seg).translate((c1, c2)),
                                     CrossSection.circle(0.02, 8).translate((c1, c2 + r * 1.414))])
        return c.extrude(b - a).translate((0, 0, a))
    c = CrossSection.batch_hull([CrossSection.circle(r, seg).translate((-c2, c1)),
                                 CrossSection.circle(0.02, 8).translate((-c2, c1 + r * 1.414))])
    return c.extrude(b - a).rotate((0, 90, 0)).translate((a, 0, 0))


MIC_SHIFT = 0.0
MIC_REAR_WALL = 0.85
YB = 20.0                                   # cuts run out through the back (pod-local y)


def pod_cuts(kind, side):
    """Pocket cut out of the front (pod-local). Everything runs straight back and out through the pod's back face,
    so with the front printed face down every inside face is a vertical wall or a floor (no supports, no ceilings).
    The board slides in from behind with its plug on; J1 + plug sit at the open back. The cable rises behind the pod
    into an open groove along its top-back edge, runs to the outer end and goes up the open slot (ramps) to its
    channel. Tape over the bare board ends holds the board."""
    yf = BYC - BH                                                       # front wall's inner face (0.8 mm wall)
    jw = (MIC if kind == "mic" else SPK)["jw"]
    ga, gb = outer(side, -jw, BW + 0.4)                                 # groove: from the plug to the outer end
    if kind == "mic":                                                   # mics + J1 on top, ports through the board
        b = MIC["board"]; top = b + 0.8 + SLOT_C
        cav = box(-BW, BW, yf, YB, b, top)                              # board slot
        cav += box(-LEDGE, LEDGE, yf, YB, top - 0.01, top + 2.15)      # pass both populated 1206s along the entire insertion path
        cav += box(-jw, jw, BYC + JST["hdr_back"] - 0.3, YB, top - 0.01, MIC["top"])   # J1 + plug
        cav += box(ga, gb, YBACK - GROOVE_W, YB, Z1 - 1.3, Z1 + 5)    # cable groove (merges with J1's space)
        for x in (-7.5, 7.5):                                           # port holes under the mics' PCB ports
            hole = teardrop("z", -40, b + 0.01, 1.5, x, BYC + 1.95 - MIC_SHIFT)     # 3.0 mm, stays under the board
            cav += hole ^ box(-40, 40, -40, YBACK - MIC_REAR_WALL, -40, 40)  # flat toward cheek
    else:                                                               # board flipped: speakers + J1 hang below it
        b = SPK["board"]
        cav = box(-BW, BW, yf, YB, b, b + 0.8 + SLOT_C)
        cav += box(-LEDGE, LEDGE, yf, YB, b + 0.79, b + 0.8 + SLOT_C + SPK_AIR)   # air over the back vents
        cav += box(-10.5, 10.5, BYC - 3.0, YB, b - 2.0, b + 0.01)       # the speakers' path in
        cav += box(-jw, jw, BYC + JST["hdr_back"] - 0.3, YB, -40, b + 0.01)   # J1 + plug, in a window
        cav += box(ga, gb, YBACK - GROOVE_W, YB, b + 0.8 + SLOT_C - 0.01, Z1 + 5)   # cable groove
        for x in (-7.5, 7.5):                                           # 6.0 mm sound holes under the speaker faces
            hole = teardrop("z", -40, SPK["seat"] + 0.01, 3.0, x, BYC)
            cav += hole ^ box(-40, 40, -40, BYC + 3.0, -40, 40)
    return cav


# ------------------------------------------------------------------ cable grooves (front view XZ, pre-warp)
def reinforce_rim(solid, lenses):
    both = lenses[0] + lenses[1]
    # Restrict the reinforcement to the brow and outer sides, away from the nose and pods.
    side = CrossSection.square((15, 30)).translate((51, -15))
    zone = side + side.mirror((1, 0)) + CrossSection.square((110, 15)).translate((-55, 10))
    rim = both.offset(3.35, R, 2, 64) ^ zone
    return solid + rim


def grooves(cs, lenses):
    lenL = [l for l in lenses if l.bounds()[0] > 0][0]                 # +X = wearer's left = mic side
    lenR = [l for l in lenses if l.bounds()[0] < 0][0]
    band = lambda l, w: l.offset(0.8 + w, R, 2, 48) - l.offset(0.8, R, 2, 48)       # 0.8 mm ridge to the lens
    rect = lambda x0, x1, z0, z1: CrossSection.square((x1 - x0, z1 - z0)).translate((x0, z0))
    safe = cs.offset(-0.8, R, 2, 48) - (lenL + lenR).offset(0.8, R, 2, 48)          # ridges >= 0.8 mm (2 lines)
    mic = band(lenL, 2.2) ^ rect(XG, 80, -40, 5.6)
    spk = (band(lenR, 1.6) ^ (rect(-80, -XG, -40, 40) + rect(-80, 80, 10, 40))) + (band(lenL, 1.6) ^ rect(-80, 80, 10, 40))
    k = (S.C.DBL / 2 + S.C.LENS_W) / 61.0                              # drawn at 50-22 (lens outer edge at 61)
    pts = [(-17 * k, 15.2), (-10 * k, 13.8), (0, 13.0), (10 * k, 13.8), (17 * k, 15.2)]
    bridge = None
    for a, b in zip(pts, pts[1:]):
        seg = CrossSection.batch_hull([CrossSection.circle(0.8, 24).translate(a), CrossSection.circle(0.8, 24).translate(b)])
        bridge = seg if bridge is None else bridge + seg
    return ((mic + spk + bridge) ^ safe), mic ^ safe, (spk + bridge) ^ safe


XG = float((pod_tf(1) @ np.array([BW - 1.6, YBACK, 0, 1]))[0]) + 3.0   # channel ends 3 mm out from where
                                            # its slot drops into the pod (on the lens's flat bottom, not its side)
GROOVE_D = 2.5                              # allow three layers of fine wire in the side channels


def ramps(g_mic, g_spk):
    """Pre-warp cuts taking each channel's lower end down into the outer end of the pod's top-back cable groove: a
    smooth curved slot, open toward the back, swept as round discs (no wedges)."""
    out = []
    for side, g, wire_z in ((1, g_mic, Z1 + 0.1), (-1, g_spk, Z1 - 0.3)):
        def centre(x):                                                  # the channel's middle and half-width at x
            b = (g ^ CrossSection.square((0.2, 40)).translate((x - 0.1, -40))).bounds()
            return (b[1] + b[3]) / 2, (b[3] - b[1]) / 2
        x0 = XG * side
        z0, r0 = centre(x0 + 0.1 * side)
        z1, _ = centre(x0 + 1.0 * side)
        t0 = np.array([-side * 0.9, z0 - z1]); t0 /= np.linalg.norm(t0)      # carry on along the channel
        lx = [(pod_tf(side) @ np.array([side * x, YBACK, 0, 1]))[0] for x in (BW - 2.6, BW - 0.6)]
        na, nb = min(lx), max(lx)                                       # drops into the groove's outer end
        ny = float(np.min([(pod_tf(side) @ np.array([side * x, YBACK - GROOVE_W - 0.2, 0, 1]))[1]
                           for x in (BW - 2.6, BW - 0.6)]))
        ny -= float(wrap((na + nb) / 2))                                # notch front face, pre-warp
        P0, P3 = np.array([x0, z0]), np.array([(na + nb) / 2, wire_z - 0.6])
        # an L with a round corner: along the channel, then straight down through the pod top into the notch
        P1, P2 = P0 + 1.8 * t0, P3 + np.array([0.0, 0.8 * (z0 - P3[1])])
        rings = []
        for t in np.linspace(0, 1, 25):
            q = (1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2 + t ** 3 * P3
            e = t * t * (3 - 2 * t)
            r = (1 - e) * (r0 + 0.02) + e * 0.85                        # flare into the pod groove
            yf = (1 - e) * (T - GROOVE_D) + e * (ny + 0.2)
            disc = lambda rr: CrossSection.circle(rr, 40).translate(tuple(q))
            ym = max(yf + 0.3, T - 0.3)                                 # lip flared 45 deg from just under the back face
            fl = 0.7 * min(1.0, t / 0.45) ** 2                         # no flare where it leaves the channel (lens ridge)
            rings.append(Manifold.batch_hull([S.prism(disc(r), yf, ym), S.prism(disc(r + fl), ym + fl, 20.0)]))
        out += [Manifold.batch_hull([a, b]) for a, b in zip(rings, rings[1:])]
        out.append(S.rbox(na, nb, ny + 0.2, 20.0, wire_z - 1.6, wire_z, 0.5))   # the notch itself, rounded
    return U(out)


# ------------------------------------------------------------------ nose pads (moulded in, as on the reference frame)
PAD_Z = [z * (1 - S.RAISE / (S.LENS_H / 2)) if z < 0 else z      # along the rim strip beside the nose
         for z in (-9.0, -6.0, -3.0, 0.0, 3.0)]                  # (lower half squashed with the lens)
PAD_D = [1.0, 2.4, 3.0, 2.6, 1.2]          # how far each point stands proud of the back face
PAD_IN = 2.0                               # pad centre this far in from the nose edge (strip is 4.3-6 mm wide)


def nose_pads(cs, lenses):
    """Teardrop ridges on the back face of the nasal rim, ~3 mm proud, ~13 mm tall. The frame is flat for |x| < 30,
    so they are added after the warp in final coordinates (back face at y = T)."""
    rim = cs - (lenses[0] + lenses[1])

    def nose_x(z):                         # first rim crossing from the centre line outward at height z
        xs = []
        for poly in rim.to_polygons():
            p = np.asarray(poly); q = np.roll(p, -1, 0)
            for a, b in zip(p, q):
                if (a[1] - z) * (b[1] - z) < 0:
                    xs.append(a[0] + (z - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
        return min(x for x in xs if x > 0)

    pads = []
    for side in (1, -1):
        pts = []
        for z, d in zip(PAD_Z, PAD_D):
            x = side * (nose_x(z) + PAD_IN)
            pts.append([Manifold.sphere(1.7, 32).translate((x, T - 1.0, z)),
                        Manifold.sphere(1.1, 32).translate((x, T + d - 1.1, z))])
        for a, b in zip(pts, pts[1:]):
            pads.append(Manifold.batch_hull(a + b))
    return U(pads)


# ------------------------------------------------------------------ arm lugs and housing
DY = 0.0
Y00 = 14.892                                # housing front (y0) the lug/arm y numbers were drawn at (50-22)
LUG_Y1 = 23.8                               # set from y0 in build()
LUG_SCREW_Y = (17.8, 22.0)                  # first screw clear of the housing front wall (no sliver beside its hole)
CSK_R = 2.0                                 # M2 countersunk head (3.8 mm) + FDM play


def lug(side, d):
    """d: how far the frame edge moved from EDGE0 (all x below were drawn at EDGE0)."""
    if side > 0:                                   # left: inside the housing front bay, screws from the head side
        z0, z1, xa, xb = 6.0, 12.0, 63.0 + d, 66.5 + d
    else:                                          # right: at arm height, screws from outside through the arm's U
        z0, z1, xa, xb = 8.4, 16.6, -66.5 - d, -63.0 - d
    xe = (65.4 + d) * side                         # stay inside the frame edge in front of the housing
    # root widened toward the lens (1 mm off the lens edge; on the left up to the housing's head-side wall)
    lo, hi = (62.4 + d, min(xb, xe)) if side > 0 else (max(xa, xe), -61.8 - d)
    if side > 0:        # left: the wide root stops at the housing front wall (a slant would carve the pad behind it)
        m = rbox(xa, xb, 15.2 + DY, LUG_Y1, z0, z1, 1.0) + box(lo, hi, 12.0 + DY, 16.0 + DY, z0, z1)
    else:               # right: the wide root blends into the post
        root = box(lo, hi, 12.0 + DY, 15.3 + DY, z0, z1)
        m = rbox(xa, xb, 15.2 + DY, LUG_Y1, z0, z1, 1.0) + Manifold.batch_hull([root, box(xa + 0.3, xb - 0.3, 15.2 + DY, 17.0 + DY, z0, z1)])
    zc = (z0 + z1) / 2
    taps = U(teardrop("x", xa - 1, xb + 1, 0.9, y, zc) for y in LUG_SCREW_Y)     # 1.8 mm: M2 self-taps
    return m - taps, (z0, z1, xa, xb, zc)


# Leave room for the plugged-in J1 to clear the frame lug and turn the wires.
BAY, TAIL_SPACE = 15.0, 2.1
H_LEN, H_H, H_THIN, H_THICK, H_FROM, WALL = BAY + D.MAIN_W + 6, 26.0, 10.0, 22.7, BAY + 30, 1.2


def housing(edge, y0, zh):
    xi = edge - 4.5                                 # inner face (head side)
    d = edge - EDGE0
    zc = zh - 6.5
    zlo, zhi = zc - H_H / 2, zc + H_H / 2
    split = xi + WALL + TAIL_SPACE + D.BOARDS["main"]["thick"]  # main board top face
    o = lambda dx, th, ya, yb, r: rbox(xi + dx, xi + th - dx, ya + dx, yb - dx, zlo + dx, zhi - dx, r)

    def shape(d):                                   # outer (d = 0) or cavity (d = WALL)
        thin = o(d, H_THIN, y0, y0 + H_FROM - 4, max(2.5 - d, 0.6))
        step = Manifold.batch_hull([o(d, H_THIN, y0 + H_FROM - 10, y0 + H_FROM - 4, max(2.5 - d, 0.6)),
                                    o(d, H_THICK, y0 + H_FROM, y0 + H_LEN, max(2.5 - d, 0.6))])
        return thin + step

    shell = shape(0.0) - shape(WALL)
    # HCTL C2897377 tails are 3.2 mm from the seating plane, 1.6 mm below nominal FR4.
    mb0, mb1 = xi + WALL + TAIL_SPACE, split
    by0, by1 = y0 + BAY, y0 + BAY + D.MAIN_W
    bz0, bz1 = zc - 10.0, zc + 10.0
    t0 = mb1 + 8.5 + 2.54
    ty0 = by1 - 35.56
    usb_x = t0 + 1.6 + 1.3
    info = dict(xi=xi, zc=zc, split=split, mb0=mb0, mb1=mb1, by0=by0, by1=by1, bz0=bz0, bz1=bz1, t0=t0, ty0=ty0,
                usb_x=usb_x, zlo=zlo, zhi=zhi)

    # openings in the front wall (against the frame's back face): cables in, lug through
    # (they run 1.5 mm past the front wall, clear of the 1.3 mm inside corner fillet: ending inside it left knife edges)
    # both cable windows run out to the lid joint: with the lid off each cable (a plug on both ends) is laid in
    front_open = box(xi + 1.0, split + 0.2, y0 - 1, y0 + WALL + 1.5, zc - 7.9, zc - 0.5) + \
        box(xi + 1.0, split + 0.2, y0 - 1, y0 + WALL + 1.5, zc + 6.3, zc + 11.7) + \
        box(62.0 + d, 66.7 + d, y0 - 1, y0 + WALL + 1.5, 5.8, 12.2)
    # USB window: its outer edge would fall on the housing's rounded back corner (a knife edge), so it runs out
    # through that corner as a clean notch
    usb = rbox(usb_x - 4.5, xi + H_THICK + 3.0, by1 + 0.3, y0 + H_LEN + 5, zc - 6, zc + 6, 1.0)

    tray_side = box(xi - 10, split, -50, 300, -50, 60)
    lid_side = box(split, xi + 40, -50, 300, -50, 60)
    tray = (shell ^ tray_side) - front_open - usb
    lid = (shell ^ lid_side) - front_open - usb

    # tray: rails under the board's long edges, pad behind the lug screws, screw bosses
    for za, zb in ((bz0, bz0 + 1.0), (bz1 - 1.0, bz1)):
        tray += box(xi + WALL - 0.01, mb0, by0, by1, za, zb)
    # Locate the board before the lid is installed. Keep the guides below the component face.
    for za, zb in ((bz0 - 1.4, bz0 - 0.25), (bz1 + 0.25, bz1 + 1.4)):
        for y in (by0 + 6, by1 - 10):
            tray += box(xi + WALL - 0.01, mb0 + 1.0, y, y + 4, za, zb)
    tray += box(xi + WALL - 0.01, mb0 + 1.0, by0 - 1.6, by0 - 0.3, zc - 5, zc + 5)
    tray += box(xi + WALL - 0.01, 63.0 + d - 0.05, y0 + WALL - 0.01, LUG_Y1 + 0.3, 5.0, 13.0)
    screws = []
    for y in LUG_SCREW_Y:                                           # arm -> frame lug (from the head side)
        screws += [cyl("x", xi - 1, 63.2 + d, 1.2, y, 9.0), Manifold.cylinder(1.2, CSK_R, 1.0, 40).rotate((0, 90, 0)).translate((xi - 0.01, y, 9.0))]
    FY, FZ = y0 + 5.0, zlo + WALL + 2.4                             # lid front screw, low in the front bay
    tray += cyl("x", xi + WALL - 0.01, split, 2.1, FY, FZ) + box(xi + WALL - 0.01, split, FY - 2.0, FY + 2.0, zlo + WALL - 0.01, FZ)
    tray_taps = [cyl("x", xi + WALL + 0.5, split + 0.1, 0.85, FY, FZ)]
    BY = by1 + 2.5
    back_z = (zc - 9.7, zc + 9.5)
    for z in back_z:                                                # lid back screws, from the head side
        wz = (zlo + WALL - 0.01, z) if z < zc else (z, zhi - WALL + 0.01)   # web joining each post to the floor/roof
        tray += cyl("x", xi + WALL - 0.01, split, 2.1, BY, z) + box(xi + WALL - 0.01, split, BY - 2.0, BY + 2.0, *wz)
        screws += [cyl("x", xi - 1, split + 0.1, 1.15, BY, z), Manifold.cylinder(1.2, 2.1, 1.0, 40).rotate((0, 90, 0)).translate((xi - 0.01, BY, z))]
        lid += cyl("x", split, xi + H_THICK - WALL + 0.01, 2.1, BY, z) + box(split, xi + H_THICK - WALL + 0.01, BY - 2.0, BY + 2.0, *wz)
        lid -= cyl("x", split - 1, xi + H_THICK - WALL - 0.6, 0.85, BY, z)
    cut = U(screws + tray_taps)
    tray -= cut
    # lid: front screw tube + countersink from outside, ribs pressing the board edges, vents, button pinhole
    lid += cyl("x", split, xi + H_THIN - WALL + 0.01, 2.1, FY, FZ) + box(split, xi + H_THIN - WALL + 0.01, FY - 2.0, FY + 2.0, zlo + WALL - 0.01, FZ)
    lid -= cyl("x", split - 1, xi + H_THIN + 1, 1.15, FY, FZ)
    lid -= Manifold.cylinder(1.2, 1.0, 2.1, 40).rotate((0, 90, 0)).translate((xi + H_THIN - 1.19, FY, FZ))
    inner = shape(WALL - 0.01)
    for za, zb in ((zlo + WALL - 0.5, bz0 + 1.0), (bz1 - 1.0, zhi - WALL + 0.5)):
        lid += box(split + 0.2, split + 1.2, by0 + 9.0, by1 - 1.0, za, zb) ^ inner
    for i in range(6):
        y = ty0 + 12 + i * 2.4
        lid -= rbox(xi + H_THICK - WALL - 0.5, xi + H_THICK + 1, y - 0.6, y + 0.6, zc - 5, zc + 5, 0.5)
    lid -= cyl("x", xi + H_THICK - WALL - 1, xi + H_THICK + 1, 1.0, ty0 + 3.0, zc)        # program button pinhole
    return tray, lid, info, cut


def rslab(x0, x1, y, z0, z1, r):
    """A 0.02 mm thin rounded-rectangle slice at y (for lofting; rbox would squash r to the slice's thickness)."""
    cs = CrossSection.square((x1 - x0 - 2 * r, z1 - z0 - 2 * r)).offset(r, JoinType.Round, quality=40)
    return Manifold.extrude(cs, 0.02).rotate((90, 0, 0)).translate((x0 + r, y + 0.01, z0 + r))


def arm(side, x_mid, y0, zh, y_from):
    """shell_v21's arm path, starting at y_from."""
    key = np.array([(0, 0.0), (40, -0.5), (95, -1.5), (110, -4.0), (124, -11.0), (S.TEMPLE_LEN - 12, -21.0)])
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(key, axis=0), axis=1))]
    ss = np.linspace(0, s_[-1], 28)
    pts = list(zip(np.interp(ss, s_, key[:, 0]), np.interp(ss, s_, key[:, 1])))
    hs = list(np.interp(ss, s_, [8.5, 7.5, 6.5, 6.0, 5.5, 5.0]))
    keep = [(dy, dz, h) for (dy, dz), h in zip(pts, hs) if y0 + dy > y_from]
    keep = [(y_from - y0, keep[0][1], keep[0][2])] + keep
    blobs = [rbox(x_mid - 2, x_mid + 2, y0 + dy - 1, y0 + dy + 1, zh + dz - h / 2, zh + dz + h / 2, 1.9) for dy, dz, h in keep]
    return U(Manifold.batch_hull([a, b]) for a, b in zip(blobs, blobs[1:]))


# ------------------------------------------------------------------ boards (for checks and pictures)
def boards(edge, y0, zh, hi):
    out = {}
    for side, kind in ((1, "mic"), (-1, "speaker")):
        tf = pod_tf(side)
        y = BYC
        b = (MIC if side > 0 else SPK)["board"]
        parts = [box(-11, 11, y - 3.5, y + 3.5, b, b + 0.8)]
        # Upper package dimensions, plus 0.10 mm for solder. KiCad y runs toward the front.
        for p in D.BOARDS[kind]["parts"]:
            x, cy = side * (p.x - 11), y + 3.5 - p.y
            if p.fp == D.MIC:
                cy -= 0.71  # Knowles section 8, port 1.04 mm from end, package turned 180 degrees
                parts.append(box(x - 1.375, x + 1.375, cy - 1.8, cy + 1.8, b + 0.8, b + 0.8 + 1.18))
            elif p.fp == D.C1206:
                parts.append(box(x - 1.7, x + 1.7, cy - 0.9, cy + 0.9, b + 0.8, b + 0.8 + 1.9))
            elif p.fp == D.SPK:
                parts.append(cyl("z", b - 1.73, b, 2.55, x, cy))
        if side > 0:
            jz0, jz1, hw, pw = b + 0.8, b + 0.8 + 2.9, 4.0, 4.5
        else:
            jz0, jz1, hw, pw = b - 2.9, b, 3.0, 3.5
        # J1 header (mouth 0.5 mm inside the back edge) and the mated plug, poking out of the pod's open back; the
        # cable (1.3 mm bundle of 30 AWG wires) rises behind the pod, then runs along the top-back groove outward
        jst = box(-hw, hw, y + 3.0 - 4.25, y + 3.0, jz0, jz1) + \
            box(-pw, pw, y + 3.0 - 3.0, y + JST["plug_end"], jz0 + 0.05, jz1 - 0.05)
        zc = (jz0 + jz1) / 2
        gz = Z1 - 0.6 if kind == "mic" else b + 0.8 + SLOT_C + 0.7      # bundle centre in the groove
        ye = y + JST["plug_end"]
        xa, xb = outer(side, -0.65, BW - 0.7)
        cable = box(-0.65, 0.65, ye, ye + 1.3, min(zc, gz) - 0.65, max(zc, gz) + 0.65) + \
            box(-0.65, 0.65, YBACK - GROOVE_W + 0.05, ye + 1.3, gz - 0.65, gz + 0.65) + \
            box(xa, xb, YBACK - GROOVE_W + 0.05, YBACK - 0.05, gz - 0.65, gz + 0.65)
        out[f"board_{kind}"] = U(parts).transform(tf)
        out[f"plug_{kind}"] = (jst + cable).transform(tf)
    i = hi
    m = [box(i["mb0"], i["mb1"], i["by0"], i["by1"], i["bz0"], i["bz1"])]
    # Component face points out (+X), USB at the back. KiCad +x goes toward -Y, +y toward +Z.
    # Conservative bodies for fitted passives and ICs, including lead span on U1/U2.
    sizes = {D.R0805: (2.1, 1.35, 0.75), D.C0805: (2.2, 1.45, 1.6), D.L0805: (2.2, 1.45, 1.6),
             D.TSSOP20: (6.6, 6.6, 1.3), D.SOIC14: (6.2, 8.8, 1.85)}
    face = i["mb1"]
    for p in D.MAIN:
        if p.dnp or p.fp == D.TP:
            continue
        y, z = i["by1"] - p.x, i["bz0"] + p.y
        if p.fp == D.HDR:
            m.append(box(face, i["t0"], i["ty0"], i["by1"], z - 1.27, z + 1.27))
            for n in range(14):
                py = y - n * 2.54
                m.append(box(face - 3.2, i["mb0"], py - 0.32, py + 0.32, z - 0.32, z + 0.32))
        elif p.fp in (D.JST6, D.JST4):
            hw = 4.0 if p.fp == D.JST6 else 3.0
            mouth = y - 2.575
            m.append(box(face, face + 2.9, mouth, mouth + 4.25, z - hw, z + hw))
            m.append(box(face + 0.05, face + 2.85, mouth - 2, mouth, z - hw - 0.5, z + hw + 0.5))
        else:
            length, width, height = sizes[p.fp]
            if p.rot % 180:
                length, width = width, length
            m.append(box(face, face + height, y - length / 2, y + length / 2, z - width / 2, z + width / 2))
    m += [box(i["t0"], i["t0"] + 1.6, i["ty0"], i["by1"], i["zc"] - 8.89, i["zc"] + 8.89),
          box(i["t0"] + 1.6, i["t0"] + 4.2, i["by1"] - 5, i["by1"] + 0.8, i["zc"] - 3.75, i["zc"] + 3.75)]
    out["board_main"] = U(m)
    return out


# ------------------------------------------------------------------ build
def build(stl, trim_y=YB, outline=None):
    cs, lenses, _, _ = S.C.outline(stl, **S.LIP)
    # the pods' outer ends sit under the lower outer corners: fill each corner out to a round of radius CORNER_R
    # (a plain Wayfarer corner) that still holds the pod's insides; the pod's end follows that round
    lens_u = lenses[0] + lenses[1]
    zfb = min(S.rim_bottom(cs, x) for x in np.arange(XM - 6.0, XM + 0.1, 1.0))
    side_part = cs ^ CrossSection.square((40.0, -8.0 - zfb)).translate((XM - 3.0, zfb))   # the corner as it is
    fill = CrossSection.batch_hull([side_part, CrossSection.circle(CORNER_R, 96).translate((CORNER_X, zfb + CORNER_R)),
                                    CrossSection.square((CORNER_X - XM, 1.0)).translate((XM, zfb))])
    fills = [fill, fill.mirror((1, 0))]                          # convex hull: tangent all round, no bumps
    solid = cs + lens_u + U2(fills)
    # The narrow top rim used to pinch a nominal 1.6 mm channel below 1.2 mm.
    # Build up the outer contour locally while keeping the lens and both 0.8 mm ridges.
    solid = reinforce_rim(solid, lenses).offset(6, R, 2, 48).offset(-6, R, 2, 48)
    if outline is not None:
        solid = outline(solid)
    cs = solid - lens_u
    b = cs.bounds(); edge = max(-b[0], b[2])
    eb = (cs ^ CrossSection.square((10, 100)).translate((edge - 1.0, -50))).bounds()
    zh = (eb[1] + eb[3]) / 2
    y0 = float(wrap(edge)) + T - 0.2                 # housing front sits 0.2 mm into the frame: trimmed wall stays ~1 mm

    g_all, g_mic, g_spk = grooves(cs, lenses)
    # A nominal width is not enough: clipping to the rim used to split the path
    # for a 1.2 mm bundle. A 1.5 mm disc must travel along the main groove.
    for name, g in (("mic", g_mic), ("speaker", g_spk)):
        paths = g.offset(-0.75, R, 2, 48).decompose()
        def spans(q):
            x0, z0, x1, z1 = q.bounds()
            if name == "mic":
                return z0 < -12 and z1 > 4
            return x0 < -58 and x1 > 58 and z0 < -12 and z1 > 18
        if not any(spans(q) for q in paths):
            raise ValueError(f"{name} rim groove too narrow or interrupted")
    slot_zone = CrossSection.square((XG + 3.0 - (XM + BW - 5.0), 14.0)).translate((XM + BW - 5.0, Z0 - 1.0))
    slot_zone = slot_zone + slot_zone.mirror((1, 0))              # where the slots leave the channels: small back
    f = S.smooth_rounded_prism(cs, T, S.EDGE_R, back_zone=g_all.offset(3.0, R, 2, 24) + slot_zone)   # rounds there too
    hole = U(S.prism(l, -30, 40) for l in lenses)
    # the pod's tail ends at a plane |x| = x_cut (planes of constant x survive the warp), high in the corner where
    # the cut face is small; past it the fading tail would leave thin slivers
    x_cut = min(float((pod_tf(1) @ [POD_HALF + 2.0, y, 0.0, 1.0])[0]) for y in (YBACK, trim_y)) - 0.25
    for side in (1, -1):                            # the pod's bottom follows the round corner up (pod_section)
        pl = S.pod_loft(side, cs) - hole
        keep = box(*sorted((-side * 100.0, side * x_cut)), -50, 50, -50, 50)
        f = f + ((pl ^ keep) ^ S.prism(solid.offset(1.0, R, 2, 48), -30, 40))
    # the slots (and their flared lips) stay out of the 0.8 mm ridge beside the lens, as the channels do
    f = f - S.prism(g_all, T - GROOVE_D, 20.0) - (ramps(g_mic, g_spk) - S.prism(lens_u.offset(0.8, R, 2, 48), -30, 40))
    f = f.refine_to_length(0.8).warp_batch(lambda v: np.c_[v[:, 0], v[:, 1] + wrap(v[:, 0]), v[:, 2]])

    for side, kind in ((1, "mic"), (-1, "speaker")):
        f = f - pod_cuts(kind, side).transform(pod_tf(side))
    d = edge - EDGE0
    global DY, LUG_Y1, LUG_SCREW_Y                  # the lugs and arm joints move with the frame's end
    DY = y0 - Y00
    LUG_Y1, LUG_SCREW_Y = 23.8 + DY, (17.8 + DY, 22.0 + DY)       # 4.2 mm apart: the countersinks don't touch
    lugL, lgL = lug(1, d)
    lugR, lgR = lug(-1, d)

    tray, lid, hi, screw_cut = housing(edge, y0, zh)
    temple_left = tray + arm(1, edge - 2.5, y0, zh, y0 + H_LEN - 3) - screw_cut   # re-cut: the arm root reaches the back screw
    # right arm: one rounded U that slides forward over the lug (0.15 mm play each side), its outer leg carrying the
    # 2 screws into the lug's 2 holes; the U tapers smoothly into the arm
    z0, z1, xa, xb, zcR = lgR
    xi = -(edge - 4.5)                                                  # the U's inner (head-side) face
    # one lofted solid: the U's section held to just behind the slot, then eased (smoothstep) into the arm's
    # section, so there is no crease anywhere between the U and the arm
    a_m = arm(-1, -(edge - 2.5), y0, zh, LUG_Y1 + 2.0)
    ya, yb = LUG_Y1 + 1.2, LUG_Y1 + 14.0
    ax0, _, az0, ax1, _, az1 = (a_m ^ box(-100, 0, yb - 0.01, yb + 0.01, -50, 50)).bounding_box()
    secs = []
    for t in np.linspace(0, 1, 15):
        k = t * t * (3 - 2 * t)
        l = lambda u0, u1: u0 + (u1 - u0) * k
        y = l(ya, yb)
        secs.append(rslab(l(xa - 2.5, ax0), l(xi, ax1), y, l(z0, az0), l(z1, az1), 0.99))   # = the arm's corners
    secs = [rslab(xa - 2.5, xi, 15.4 + DY, z0, z1, 0.99)] + secs      # straight U part: same slices, so no seam
    u = U(Manifold.batch_hull([p, q]) for p, q in zip(secs, secs[1:]))
    u -= box(xa - 0.15, xb + 0.15, 0.0, LUG_Y1 + 0.2, z0 - 1, z1 + 1)   # the slot the lug slides into
    u -= box(xb, xi + 1, 0.0, 17.0 + DY, z0 - 1, z1 + 1)               # inner leg starts behind the lug's root
    temple_right = u + (a_m - box(-100, 0, 0, yb - 0.3, -50, 50))
    for y in LUG_SCREW_Y:
        temple_right -= cyl("x", xa - 4, xa + 0.5, 1.2, y, zcR)
        temple_right -= Manifold.cylinder(1.2, CSK_R, 1.0, 40).rotate((0, 90, 0)).translate((xa - 2.51, y, zcR))

    # toe-in: each arm with its lug turns about the housing's / arm's front inner corner
    def toe(m, side):
        px, py = side * (edge - 4.5), y0
        return m.translate((-px, -py, 0)).rotate((0, 0, side * TOE)).translate((px, py, 0))
    temple_left, lid, lugL = toe(temple_left, 1), toe(lid, 1), toe(lugL, 1)
    temple_right, lugR = toe(temple_right, -1), toe(lugR, -1)
    front = f + lugL + lugR + nose_pads(cs, lenses)
    temple_left, lid = temple_left - front, lid - front    # trim where the flat housing front meets the curved frame
    parts = dict(front=front, temple_left=temple_left, housing_lid=lid, temple_right=temple_right)
    meta = dict(edge=edge, y0=y0, zh=zh, housing=hi, toe=TOE, grooves=dict(mic=g_mic, spk=g_spk))
    brd = boards(edge, y0, zh, hi)
    brd["board_main"] = toe(brd["board_main"], 1)
    return parts, brd, meta


def to_tm(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


if __name__ == "__main__":
    parts, brd, meta = build(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for k, m in parts.items():
        t = to_tm(m)
        t.export(os.path.join(OUT, k + ".stl"))
        back = trimesh.load(os.path.join(OUT, k + ".stl"))      # as a slicer sees it: STL float32, touching points merged
        report[k] = dict(watertight=bool(t.is_watertight and back.is_watertight), size_mm=[round(float(v), 1) for v in t.extents],
                         cm3=round(m.volume() / 1000, 2), genus=m.genus(), bodies=len(m.decompose()))
        assert report[k]["bodies"] == 1, f"{k}: {report[k]['bodies']} separate bodies, expected 1"   # each part one piece
    names = list(parts)
    clash = {}
    for i, a in enumerate(names):
        for bname in names[i + 1:]:
            v = (parts[a] ^ parts[bname]).volume()
            if v > 0.001:
                clash[f"{a} x {bname}"] = round(v, 2)
        for bk, bm in brd.items():
            v = (parts[a] ^ bm).volume()
            if v > 0.001:
                clash[f"{a} x {bk}"] = round(v, 3)
    report["clashes_mm3"] = clash
    print(json.dumps(report, indent=1))
    if clash or not all(report[k]["watertight"] for k in parts):
        raise SystemExit("Invalid assembly. Check the clash and watertight report above.")
    import pickle
    pickle.dump(dict({k: to_tm(m) for k, m in parts.items()}, **{k: to_tm(m) for k, m in brd.items()}),
                open(os.path.join(OUT, "meshes.pkl"), "wb"))
    json.dump(dict(edge=meta["edge"], y0=meta["y0"], zh=meta["zh"], housing=meta["housing"], toe=meta["toe"],
                   pod_deg=float(np.degrees(TH))),
              open(os.path.join(OUT, "meta.json"), "w"), indent=1, default=float)
