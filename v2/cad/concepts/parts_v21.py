"""v2.1 printable parts: the shell_v21 --slim outer shape with everything cut in.

Parts (all PETG):
  front.stl        frame front: pod pockets open at the bottom, cable grooves on the back face, rear lugs for the arms
  cap_mic.stl      mic pod floor: 0.6 mm frame, 4 mm opening under each mic port      - 2 x M1.2x4 screws from below
  cap_speaker.stl  speaker pod floor: plain round 6.0 mm holes + J1/plug trench      - 2 x M1.2x4 screws from below
Pods keep J1 and the cable plug: each board drops in from below with its plug on, the cable is laid into a bay
behind the board and leaves through a notch in the pod's outer end (open at the bottom), so nothing is threaded.
  temple_left.stl  left arm + housing base (flat wall against the head, rails for the main board)
  housing_lid.stl  housing lid: thin over the main board, wide over the Teensy; USB opening, vents, button pinhole
  temple_right.stl right arm with its hinge knuckle
Screws: 2 x M2x5 countersunk (left arm into the frame lug, from the head side), 2 x M2x6 countersunk (right arm,
from outside), 3 x M2x8 countersunk (lid), 4 x M1.2x4 round-head laptop screws (pod floors; they cut their own
thread in the printed pilots, no drilling).

Run: parts_v21.py <reference-frame.stl>   -> parts_v21/*.stl, parts_v21_*.png
Axes as shell_v21: X across (+X = wearer's left), Y toward the ears, Z up.
"""
import sys, os, json
sys.argv.append("--slim")
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from manifold3d import Manifold, CrossSection, OpType
import shell_v21 as S

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "parts_v21")
R = S.R
box, rbox, wrap, T = S.box, S.rbox, S.wrap, S.T
U = lambda ms: Manifold.batch_boolean(list(ms), OpType.Add)

# ------------------------------------------------------------------ pods
# J1 (JST SH side-entry header) stays on the pod boards and the cable's plug stays on it. Datasheet (JST eSH):
# header 2.9 tall, 4.25 deep, 6.0 (4-pin) / 8.0 (6-pin) wide; plug with flange 7.0 / 9.0 wide, 2.8 thick, mated
# 6.25 long, i.e. the plug ends ~2 mm past the header's mouth, which sits 0.5 mm inside the board's back edge.
S.POD["y1"] = 11.7                          # deepest part (plug + cable): 0.8 front wall + 7.3 pocket + 2.75 bay + 0.85 wall
Y1_NOSE = 10.0                              # nose half, where there is no plug or cable behind the board
S.POD["z0"] = S.POD["z1"] - 5.5             # 5.5 mm: the floors follow the real underside, so 0.5 mm came free
S.POD["x0"], S.POD["x1"] = 23.0, 51.0       # 28 mm: 2.85 mm end walls take an M1.2 screw each
S.POD["r"] = 2.0                            # soft edges, but the bottom stays flat out to the speaker openings
P = S.POD
XM = (P["x0"] + P["x1"]) / 2                # 37: pod centre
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
    extra = max(0.0, chord(abs(x)) - float(wrap(abs(x))))
    y1 = P["y1"]
    P["y1"] = depth(abs(x)) + extra
    try:
        return _old_section(x, k, zb, top)
    finally:
        P["y1"] = y1


S.pod_section = pod_section

TH = np.arctan2(float(wrap(XB) - wrap(XA)), 22.0)          # board angle in the curved frame (~3.7 deg)
YC = (float(wrap(XA)) + float(wrap(XB))) / 2 + (P["y0"] + P["y1"]) / 2


def pod_tf(side):
    """3x4: pod-local (x along the board, y front->back, global z) -> global."""
    a = side * TH
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0, side * XM], [s, c, 0, YC], [0, 0, 1, 0]], float)


BW, BH = 11.15, 3.65                        # half board + 0.15 clearance: the board can't shift
BYC = -(P["y1"] - P["y0"]) / 2 + 0.8 + BH   # board centre (pod-local y): board right behind the 0.8 mm front wall
BAY = 6.4                                   # plug/cable bay reaches BYC + BAY: plug ends at BYC + 5.0, 1.4 mm for the wires
NOSE_BAY = 4.8                              # on the nose side the floor piece only reaches past the mic opening
LEDGE = 9.4                                 # ceiling cavity half-length: the board's bare ends press on ledges
Z0, Z1 = P["z0"], P["z1"]                   # -21.1 .. -15.6
ZB = Z0 - 0.48                              # real underside: the curved bottom bulges ~0.5 mm below z0 (measured)
JST = dict(h=2.95, hdr_back=-1.25 - 0.7, plug_end=5.0)   # mated height; header back incl. pin tails; plug end (rel. BYC)
# mic board: mics and J1 on top. The floor piece is a 0.6 mm frame with a 4 mm opening under each mic port, so the
# mic hears through its own PCB hole only, exactly as on the bare board (its solder ring seals the port: no gasket).
MIC = dict(cap_top=ZB + 0.6, board=ZB + 0.6, jw=4.9)
MIC["top"] = MIC["board"] + 0.8 + JST["h"] + 0.3           # roof over J1 + plug
# speaker board flipped: speakers and J1 hang below it. J1 + plug (2.95) are taller than a speaker (1.48), so the
# speaker faces sit 1.95 mm up, each in a plain round 6.0 mm hole (the 4.85 mm speaker has 0.58 mm air all round).
SPK = dict(jfloor=ZB + 0.4, jw=3.9)
SPK["board"] = SPK["jfloor"] + 0.1 + JST["h"]               # board bottom: 0.4 floor + 0.1 + J1/plug under the board
SPK["seat"] = SPK["board"] - 1.48                           # speaker faces (1.48 tall)
SPK["cap_top"] = SPK["board"]                               # floor piece reaches the board: it rests on it
# floor piece fixing: an end tab under each end wall, one M1.2x4 round-head (laptop) screw up into each wall.
# The 1.0 mm pilot prints a little small with a 0.4 nozzle, so the screw cuts its own thread (no drilling).
TAB = dict(x1=14.6, top=Z0 + 1.4, sx=12.7, pilot=0.5, clear=0.75, head_r=1.25, head_h=0.8, depth=4.0)
FIT = 0.2                                   # FDM sliding fit per side (floor pieces in their pockets)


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


def bay_box(side, kind, z0, z1, inset=0.0):
    """Plug + cable bay behind the board, from just inside the plug to the outer end; a shallow strip on the nose side."""
    jw = (MIC if kind == "mic" else SPK)["jw"]
    xa, xb = outer(side, -jw - 0.6 + inset, BW - inset)
    na, nb = outer(side, -BW + inset, -jw - 0.5)
    return box(xa, xb, BYC + BH - 0.01, BYC + BAY - inset, z0, z1) + box(na, nb, BYC + BH - 0.01, BYC + NOSE_BAY - inset, z0, z1)


def pod_cuts(kind, side):
    """Pocket cut out of the front (pod-local); everything is open at the bottom, so the board drops in with the
    plug already on and the cable is laid in, never threaded."""
    pocket = box(-BW, BW, BYC - BH, BYC + BH, -40, 0)
    if kind == "mic":
        top = MIC["board"] + 0.8
        cav = pocket.translate((0, 0, top)) + box(-LEDGE, LEDGE, BYC - BH, BYC + BH, top - 0.01, top + 1.4)
        cav += box(-MIC["jw"], MIC["jw"], BYC + JST["hdr_back"] - 0.3, BYC + BH, top - 0.01, MIC["top"])   # over J1
        cav += bay_box(side, kind, -40, MIC["top"])
        wire_z = MIC["top"] - 0.6
    else:
        top = SPK["board"] + 0.8
        cav = pocket.translate((0, 0, top)) + box(-LEDGE, LEDGE, BYC - BH, BYC + BH, top - 0.01, top + 0.8)  # air over vents
        cav += bay_box(side, kind, -40, SPK["cap_top"])
        wire_z = SPK["cap_top"] - 0.2
    # notch through the pod's outer end wall, open at the bottom: the cable leaves here toward its back-face channel
    xa, xb = outer(side, BW - 0.5, BW + 4.0)
    cav += box(xa, xb, BYC + JST["plug_end"] - 0.2, BYC + BAY, -40, wire_z)
    # recess for the floor piece's end tabs + M1.2 pilot holes up into the end walls
    for sx in (-1, 1):
        cav += box(*sorted((sx * (BW - 0.5), sx * TAB["x1"])), BYC - BH, BYC + BH, -40, TAB["top"])
        cav += teardrop("z", TAB["top"] - 0.1, TAB["top"] + TAB["depth"], TAB["pilot"], sx * TAB["sx"], BYC)
    return cav


def cap_region(kind, side):
    """Outline of the floor piece (pod-local): pocket + bay, 0.1 mm smaller all round, up to its top."""
    top = (MIC if kind == "mic" else SPK)["cap_top"]
    r = box(-BW + FIT, BW - FIT, BYC - BH + FIT, BYC + BH, -40, top) + bay_box(side, kind, -40, top, inset=FIT)
    for sx in (-1, 1):                                                  # end tabs under the end walls
        r += box(*sorted((sx * (BW - 0.1), sx * (TAB["x1"] - FIT))), BYC - BH + FIT, BYC + BH - FIT, -40, TAB["top"])  # clear of the board end
    return r


def cap_cut(kind, side):
    """What is removed from the floor-piece blank (pod-local)."""
    hs = []
    for sx in (-1, 1):                                                  # screw: clearance hole + head recess
        hs += [cyl("z", -40, TAB["top"] + 1, TAB["clear"], sx * TAB["sx"], BYC),
               cyl("z", -40, Z0 + TAB["head_h"], TAB["head_r"], sx * TAB["sx"], BYC)]
    if kind == "mic":
        for x in (-7.5, 7.5):                                           # mic ports 1.95 mm behind the board centre
            y = BYC + 1.95                                              # 3.0 mm at the board (stays under it),
            hs += [cyl("z", ZB + 0.3, MIC["cap_top"] + 1, 1.5, x, y),   # flaring to ~4.4 mm at the outside
                   cone_z(ZB - 0.6, ZB + 0.31, 2.3, 1.5, x, y)]
        return U(hs)
    # trench for J1 + plug under the flipped board, continuing into the bay toward the outer end
    xa, xb = outer(side, -SPK["jw"] - 0.7, BW + 1.0)                 # in the bay only the floor is left (no fin)
    hs += [box(-SPK["jw"], SPK["jw"], BYC + JST["hdr_back"] - 0.3, BYC + JST["plug_end"] + 0.3, SPK["jfloor"], SPK["cap_top"] + 1),
           box(xa, xb, BYC + BH - 0.01, BYC + BAY + 0.5, SPK["jfloor"], SPK["cap_top"] + 1)]
    for x in (-7.5, 7.5):
        # plain round 6.0 mm hole straight down from the speaker face: 0.55 mm wall to the floor piece's front edge
        hs += [cyl("z", -40, SPK["cap_top"] + 1, 3.0, x, BYC)]
    return U(hs)


# ------------------------------------------------------------------ cable grooves (front view XZ, pre-warp)
def grooves(cs, lenses):
    lenL = [l for l in lenses if l.bounds()[0] > 0][0]                 # +X = wearer's left = mic side
    lenR = [l for l in lenses if l.bounds()[0] < 0][0]
    band = lambda l, w: l.offset(0.8 + w, R, 2, 48) - l.offset(0.8, R, 2, 48)       # 0.8 mm ridge to the lens
    rect = lambda x0, x1, z0, z1: CrossSection.square((x1 - x0, z1 - z0)).translate((x0, z0))
    safe = cs.offset(-0.8, R, 2, 48) - (lenL + lenR).offset(0.8, R, 2, 48)          # ridges >= 0.8 mm (2 lines)
    mic = band(lenL, 2.2) ^ rect(53, 80, -40, 5.6)
    spk = (band(lenR, 1.6) ^ (rect(-80, -53, -40, 40) + rect(-80, 80, 10, 40))) + (band(lenL, 1.6) ^ rect(-80, 80, 10, 40))
    pts = [(-17, 15.2), (-10, 13.8), (0, 13.0), (10, 13.8), (17, 15.2)]
    bridge = None
    for a, b in zip(pts, pts[1:]):
        seg = CrossSection.batch_hull([CrossSection.circle(0.8, 24).translate(a), CrossSection.circle(0.8, 24).translate(b)])
        bridge = seg if bridge is None else bridge + seg
    return ((mic + spk + bridge) ^ safe), mic ^ safe, (spk + bridge) ^ safe


GROOVE_D = 2.0                              # deeper, as the 3 mm side rims leave a 1.4 mm wide channel


def ramps(g_mic, g_spk):
    """Pre-warp cuts taking each channel's lower end down into the notch at the pod's outer end: a smooth curved
    slot, open toward the back, swept as round discs (the channel's straight end becomes a round one, no wedges)."""
    out = []
    for side, g, wire_z in ((1, g_mic, MIC["top"] - 0.6), (-1, g_spk, SPK["cap_top"] - 0.2)):
        def centre(x):                                                  # the channel's middle and half-width at x
            b = (g ^ CrossSection.square((0.2, 40)).translate((x - 0.1, -40))).bounds()
            return (b[1] + b[3]) / 2, (b[3] - b[1]) / 2
        x0 = 53.0 * side
        z0, r0 = centre(x0 + 0.1 * side)
        z1, _ = centre(x0 + 1.0 * side)
        t0 = np.array([-side * 0.9, z0 - z1]); t0 /= np.linalg.norm(t0)      # carry on along the channel
        na, nb = (49.6, 51.6) if side > 0 else (-51.6, -49.6)
        ny = float(np.min([(pod_tf(side) @ np.array([x, BYC + JST["plug_end"] - 0.2, 0, 1]))[1] for x in (BW, BW + 4)]))
        ny -= float(wrap((na + nb) / 2))                                # notch front face, pre-warp
        P0, P3 = np.array([x0, z0]), np.array([(na + nb) / 2, wire_z - 0.6])
        # an L with a round corner: along the channel, then straight down through the pod top into the notch
        P1, P2 = P0 + 1.8 * t0, P3 + np.array([0.0, 0.8 * (z0 - P3[1])])
        rings = []
        for t in np.linspace(0, 1, 25):
            q = (1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2 + t ** 3 * P3
            e = t * t * (3 - 2 * t)
            r = (1 - e) * (r0 + 0.02) + e * 0.7                         # 1.4 mm at the notch, as the side channels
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
LUG_Y1 = 23.8
LUG_SCREW_Y = (18.2, 21.6)                  # first screw clear of the housing front wall (no sliver beside its hole)


def lug(side):
    if side > 0:                                   # left: inside the housing front bay, screws from the head side
        z0, z1, xa, xb = 6.0, 12.0, 63.0, 66.5
    else:                                          # right: at arm height, screws from outside through the knuckle
        z0, z1, xa, xb = 8.4, 16.6, -66.5, -63.0
    xe = 65.4 if side > 0 else -65.4               # stay inside the frame edge in front of the housing
    # root widened toward the lens (1 mm off the lens edge; on the left up to the housing's head-side wall)
    lo, hi = (62.4, min(xb, xe)) if side > 0 else (max(xa, xe), -61.8)
    if side > 0:        # left: the wide root stops at the housing front wall (a slant would carve the pad behind it)
        m = rbox(xa, xb, 15.2, LUG_Y1, z0, z1, 1.0) + box(lo, hi, 12.0, 16.0, z0, z1)
    else:               # right: the wide root blends into the post
        root = box(lo, hi, 12.0, 15.3, z0, z1)
        m = rbox(xa, xb, 15.2, LUG_Y1, z0, z1, 1.0) + Manifold.batch_hull([root, box(xa + 0.3, xb - 0.3, 15.2, 17.0, z0, z1)])
    zc = (z0 + z1) / 2
    taps = U(teardrop("x", xa - 1, xb + 1, 0.85, y, zc) for y in LUG_SCREW_Y)
    return m - taps, (z0, z1, xa, xb, zc)


H_LEN, H_H, H_THIN, H_THICK, H_FROM, WALL = 82.0, 26.0, 10.0, 22.7, 40.0, 1.2


def housing(edge, y0, zh):
    xi = edge - 4.5                                 # inner face (head side)
    zc = zh - 6.5
    zlo, zhi = zc - H_H / 2, zc + H_H / 2
    split = xi + 4.0                                # = main board top face
    o = lambda dx, th, ya, yb, r: rbox(xi + dx, xi + th - dx, ya + dx, yb - dx, zlo + dx, zhi - dx, r)

    def shape(d):                                   # outer (d = 0) or cavity (d = WALL)
        thin = o(d, H_THIN, y0, y0 + H_FROM - 4, max(2.5 - d, 0.6))
        step = Manifold.batch_hull([o(d, H_THIN, y0 + H_FROM - 10, y0 + H_FROM - 4, max(2.5 - d, 0.6)),
                                    o(d, H_THICK, y0 + H_FROM, y0 + H_LEN, max(2.5 - d, 0.6))])
        return thin + step

    shell = shape(0.0) - shape(WALL)
    # board stack (as glasses_v2.py): wall 1.2, socket pin tails 1.2, board 1.6, sockets 8.5 + 2.54, Teensy 1.6
    mb0, mb1 = xi + 2.4, split
    by0, by1 = y0 + 10.0, y0 + 76.0
    bz0, bz1 = zc - 10.0, zc + 10.0
    t0 = mb1 + 8.5 + 2.54
    ty0 = by1 - 35.56
    usb_x = t0 + 1.6 + 1.3
    info = dict(xi=xi, zc=zc, split=split, mb0=mb0, mb1=mb1, by0=by0, by1=by1, bz0=bz0, bz1=bz1, t0=t0, ty0=ty0,
                usb_x=usb_x, zlo=zlo, zhi=zhi)

    # openings in the front wall (against the frame's back face): cables in, lug through
    # (they run 1.5 mm past the front wall, clear of the 1.3 mm inside corner fillet: ending inside it left knife edges)
    front_open = box(xi + 1.0, xi + 3.2, y0 - 1, y0 + WALL + 1.5, zc - 7.9, zc - 0.5) + \
        box(xi + 1.0, xi + 4.2, y0 - 1, y0 + WALL + 1.5, zc + 6.3, zc + 11.7) + \
        box(62.0, 66.7, y0 - 1, y0 + WALL + 1.5, 5.8, 12.2)
    # USB window: its outer edge would fall on the housing's rounded back corner (a knife edge), so it runs out
    # through that corner as a clean notch
    usb = rbox(usb_x - 4.0, xi + H_THICK + 3.0, by1 + 0.5, y0 + H_LEN + 5, zc - 5.75, zc + 5.75, 1.5)

    tray_side = box(xi - 10, split, -50, 300, -50, 60)
    lid_side = box(split, xi + 40, -50, 300, -50, 60)
    tray = (shell ^ tray_side) - front_open - usb
    lid = (shell ^ lid_side) - front_open - usb

    # tray: rails under the board's long edges, pad behind the lug screws, screw bosses
    for za, zb in ((bz0, bz0 + 1.0), (bz1 - 1.0, bz1)):
        tray += box(xi + WALL - 0.01, mb0, by0, by1, za, zb)
    tray += box(xi + WALL - 0.01, 63.0 - 0.05, y0 + WALL - 0.01, LUG_Y1 + 0.3, 5.0, 13.0)
    screws = []
    for y in LUG_SCREW_Y:                                           # arm -> frame lug (from the head side)
        screws += [cyl("x", xi - 1, 63.2, 1.15, y, 9.0), Manifold.cylinder(1.2, 2.1, 1.0, 40).rotate((0, 90, 0)).translate((xi - 0.01, y, 9.0))]
    FY, FZ = y0 + 5.0, zlo + WALL + 2.4                             # lid front screw, low in the front bay
    tray += cyl("x", xi + WALL - 0.01, split, 2.1, FY, FZ) + box(xi + WALL - 0.01, split, FY - 2.0, FY + 2.0, zlo + WALL - 0.01, FZ)
    tray_taps = [cyl("x", xi + WALL + 0.5, split + 0.1, 0.85, FY, FZ)]
    BY = y0 + 78.5
    back_z = (zc - 9.7, zc + 9.5)
    for z in back_z:                                                # lid back screws, from the head side
        wz = (zlo + WALL - 0.01, z) if z < zc else (z, zhi - WALL + 0.01)   # web joining each post to the floor/roof
        tray += cyl("x", xi + WALL - 0.01, split, 2.1, BY, z) + box(xi + WALL - 0.01, split, BY - 2.0, BY + 2.0, *wz)
        screws += [cyl("x", xi - 1, split + 0.1, 1.15, BY, z), Manifold.cylinder(1.2, 2.1, 1.0, 40).rotate((0, 90, 0)).translate((xi - 0.01, BY, z))]
        lid += cyl("x", split - 0.01, xi + H_THICK - WALL + 0.01, 2.1, BY, z) + box(split - 0.01, xi + H_THICK - WALL + 0.01, BY - 2.0, BY + 2.0, *wz)
        lid -= cyl("x", split - 1, xi + H_THICK - WALL - 0.6, 0.85, BY, z)
    cut = U(screws + tray_taps)
    tray -= cut
    # lid: front screw tube + countersink from outside, ribs pressing the board edges, vents, button pinhole
    lid += cyl("x", split - 0.01, xi + H_THIN - WALL + 0.01, 2.1, FY, FZ) + box(split - 0.01, xi + H_THIN - WALL + 0.01, FY - 2.0, FY + 2.0, zlo + WALL - 0.01, FZ)
    lid -= cyl("x", split - 1, xi + H_THIN + 1, 1.15, FY, FZ)
    lid -= Manifold.cylinder(1.2, 1.0, 2.1, 40).rotate((0, 90, 0)).translate((xi + H_THIN - 1.19, FY, FZ))
    inner = shape(WALL - 0.01)
    for za, zb in ((zlo + WALL - 0.5, bz0 + 1.0), (bz1 - 1.0, zhi - WALL + 0.5)):
        lid += box(split, split + 1.0, by0 + 9.0, by1 - 1.0, za, zb) ^ inner
    for i in range(6):
        y = ty0 + 12 + i * 2.4
        lid -= rbox(xi + H_THICK - WALL - 0.5, xi + H_THICK + 1, y - 0.6, y + 0.6, zc - 5, zc + 5, 0.5)
    lid -= cyl("x", xi + H_THICK - WALL - 1, xi + H_THICK + 1, 1.0, ty0 + 3.0, zc)        # program button pinhole
    return tray, lid, info, cut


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
        if kind == "mic":
            b = MIC["board"]
            parts = [box(-11, 11, y - 3.5, y + 3.5, b, b + 0.8)] + \
                [box(x - 1.75, x + 1.75, y + 1.95 - 1.3, y + 1.95 + 1.3, b + 0.8, b + 1.8) for x in (-7.5, 7.5)]
            jz0, jz1, hw, pw = b + 0.8, b + 0.8 + 2.9, 4.0, 4.5
        else:
            b = SPK["board"]
            parts = [box(-11, 11, y - 3.5, y + 3.5, b, b + 0.8)] + [cyl("z", b - 1.48, b, 2.42, x, y) for x in (-7.5, 7.5)]
            jz0, jz1, hw, pw = b - 2.9, b, 3.0, 3.5
        # J1 header (mouth 0.5 mm inside the back edge) and the mated plug, then the cable turning to the outer end
        jst = box(-hw, hw, y + 3.0 - 4.25, y + 3.0, jz0, jz1) + \
            box(-pw, pw, y + 3.0 - 3.0, y + JST["plug_end"], jz0 + 0.05, jz1 - 0.05)
        zc = (jz0 + jz1) / 2
        xa, xb = outer(side, -1.0, BW + 3.0)
        cable = box(-1.0, 1.0, y + JST["plug_end"], y + BAY - 0.1, zc - 0.65, zc + 0.65) + \
            box(xa, xb, y + BAY - 1.4, y + BAY - 0.1, zc - 0.65, zc + 0.65)        # 1.3 mm bundle of 30 AWG wires
        out[f"board_{kind}"] = U(parts).transform(tf)
        out[f"plug_{kind}"] = (jst + cable).transform(tf)
    i = hi
    m = [box(i["mb0"], i["mb1"], i["by0"], i["by1"], i["bz0"], i["bz1"]),
         box(i["mb1"], i["mb1"] + 2.9, i["by0"] + 2, i["by0"] + 8, i["zc"] - 7, i["zc"] + 7)]
    for s in (-1, 1):
        z = i["zc"] + s * (17.78 / 2 - 1.27)
        m.append(box(i["mb1"], i["t0"], i["ty0"], i["by1"], z - 1.27, z + 1.27))
    m += [box(i["t0"], i["t0"] + 1.6, i["ty0"], i["by1"], i["zc"] - 8.89, i["zc"] + 8.89),
          box(i["t0"] + 1.6, i["t0"] + 4.2, i["by1"] - 5, i["by1"] + 0.8, i["zc"] - 3.75, i["zc"] + 3.75)]
    out["board_main"] = U(m)
    return out


# ------------------------------------------------------------------ build
def build(stl):
    cs, lenses, _, _ = S.C.outline(stl, **S.LIP)
    b = cs.bounds(); edge = max(-b[0], b[2])
    eb = (cs ^ CrossSection.square((10, 100)).translate((edge - 1.0, -50))).bounds()
    zh = (eb[1] + eb[3]) / 2
    y0 = float(wrap(edge)) + T - 0.2                 # housing front sits 0.2 mm into the frame: trimmed wall stays ~1 mm

    g_all, g_mic, g_spk = grooves(cs, lenses)
    f = S.smooth_rounded_prism(cs, T, S.EDGE_R, back_zone=g_all.offset(3.0, R, 2, 24))
    hole = U(S.prism(l, -30, 40) for l in lenses)
    for side in (1, -1):
        f = f + (S.pod_loft(side, cs) - hole)
    f = f - S.prism(g_all, T - GROOVE_D, 20.0) - ramps(g_mic, g_spk)
    f = f.refine_to_length(0.8).warp_batch(lambda v: np.c_[v[:, 0], v[:, 1] + wrap(v[:, 0]), v[:, 2]])

    caps = {}
    for side, kind in ((1, "mic"), (-1, "speaker")):
        tf = pod_tf(side)
        blank = f ^ cap_region(kind, side).transform(tf)
        caps[kind] = blank - cap_cut(kind, side).transform(tf)
        f = f - pod_cuts(kind, side).transform(tf)
    lugL, lgL = lug(1)
    lugR, lgR = lug(-1)
    front = f + lugL + lugR + nose_pads(cs, lenses)

    tray, lid, hi, screw_cut = housing(edge, y0, zh)
    tray, lid = tray - front, lid - front          # trim where the flat housing front meets the curved frame
    temple_left = tray + arm(1, edge - 2.5, y0, zh, y0 + H_LEN - 3) - screw_cut   # re-cut: the arm root reaches the back screw
    # right arm: knuckle outside the lug, a plate behind it, then the arm
    z0, z1, xa, xb, zcR = lgR
    knuckle = rbox(xa - 2.5, xa - 0.1, 15.4, LUG_Y1, z0, z1, 1.0)
    plate = rbox(xa - 2.5, -(edge - 4.5), LUG_Y1 + 0.2, LUG_Y1 + 3.2, z0, z1, 1.0)
    temple_right = knuckle + plate + arm(-1, -(edge - 2.5), y0, zh, LUG_Y1 + 2.0)
    for y in LUG_SCREW_Y:
        temple_right -= cyl("x", xa - 4, xa + 0.5, 1.15, y, zcR)
        temple_right -= Manifold.cylinder(1.2, 2.1, 1.0, 40).rotate((0, 90, 0)).translate((xa - 2.51, y, zcR))
    parts = dict(front=front, cap_mic=caps["mic"], cap_speaker=caps["speaker"], temple_left=temple_left,
                 housing_lid=lid, temple_right=temple_right)
    meta = dict(edge=edge, y0=y0, zh=zh, housing=hi, grooves=dict(mic=g_mic, spk=g_spk))
    return parts, boards(edge, y0, zh, hi), meta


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
                         cm3=round(m.volume() / 1000, 2), genus=m.genus())
    names = list(parts)
    clash = {}
    for i, a in enumerate(names):
        for bname in names[i + 1:]:
            v = (parts[a] ^ parts[bname]).volume()
            if v > 0.5:
                clash[f"{a} x {bname}"] = round(v, 2)
        for bk, bm in brd.items():
            v = (parts[a] ^ bm).volume()
            if v > 0.05:
                clash[f"{a} x {bk}"] = round(v, 3)
    report["clashes_mm3"] = clash
    print(json.dumps(report, indent=1))
    import pickle
    pickle.dump(dict({k: to_tm(m) for k, m in parts.items()}, **{k: to_tm(m) for k, m in brd.items()}),
                open(os.path.join(OUT, "meshes.pkl"), "wb"))
    json.dump(dict(edge=meta["edge"], y0=meta["y0"], zh=meta["zh"], housing=meta["housing"]),
              open(os.path.join(OUT, "meta.json"), "w"), indent=1, default=float)
