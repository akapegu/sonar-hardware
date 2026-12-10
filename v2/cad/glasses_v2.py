"""Sonar rig v2: glasses frame with the three v2 boards built in (single source for the CAD).

Run:  python glasses_v2.py   (needs: pip install manifold3d trimesh numpy)
Writes the printable parts to stl/ and a coloured assembly (frame + boards + cables) to glasses_v2.glb.

Frame size: Wayfarer-style, 50-22-149, 129 mm total width, 41 mm lens height. Open frame (no lenses).
Boards and parts come from ../pcb/design.py, so the board models match the ordered PCBs.

Axes (mm): X across the face, Y toward the ears, Z up, so +X is the wearer's LEFT (mic side).
Front face of the frame at Y = 0, lens centres at Z = 0.
The printed parts are modelled with the mic side at -X and mirrored at export (MIRROR); the boards are
placed directly in the final frame so they are never mirrored.

Layout
- Left lower rim: mic pod (22 x 7 mm board, bare side down, two 1.0 mm sound holes to the face).
- Right lower rim: speaker pod (board flipped so the speakers face down, 3.8 mm windows,
  closed air space behind the board's vent holes).
- Pods are not tilted: a 5 mm source at 30-40 kHz loses only 0.4-0.8 dB at the ~27 deg mouth angle.
- Cables (JST-SH jumpers) run in open grooves on the back face: mic cable up the left corner,
  speaker cable up the right corner and across the brow. Both pass through the left end block
  into the temple housing.
- Left temple housing: main board standing on edge, Teensy facing out, USB at the back.
  Its thickness (about 23 mm) is set by the 8.5 mm Teensy sockets.
- Temples screw onto the end blocks (2 x M2 each), no folding hinge.
"""
import math
import os
import sys

import numpy as np
import manifold3d as mf
from manifold3d import CrossSection, Manifold, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "pcb"))
import design as D  # noqa: E402

SEG = 24

# ------------------------------------------------------------------ fit parameters (copy from glasses that fit)
LENS_W, LENS_H, DBL = 50.0, 41.0, 22.0      # lens width, lens height, bridge (distance between lenses)
END = 3.5                                   # side rim, gives 2*(50) + 22 + 2*3.5 = 129 mm total
TEMPLE_LEN = 149.0                          # hinge to tip, along the temple
FT = 5.0                                    # front thickness (Y)
BROW_TOP = 25.5                             # top of the brow bar (Z)
XC = DBL / 2 + LENS_W / 2                   # lens centre x = 36
X_EDGE = XC + LENS_W / 2 + END              # outer frame edge x = 64.5
HINGE_Z = 12.0                              # centre height of the end blocks and temples

# ------------------------------------------------------------------ helpers


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    """Box with all edges rounded (hull of 8 spheres)."""
    r = min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3, (z1 - z0) / 2 - 1e-3)
    s = Manifold.sphere(r, SEG)
    pts = [s.translate((x, y, z)) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)]
    return Manifold.batch_hull(pts)


def capsule(a, b, r):
    s = Manifold.sphere(r, 16)
    return Manifold.batch_hull([s.translate(tuple(a)), s.translate(tuple(b))])


def tube(points, r):
    return Manifold.batch_boolean([capsule(points[i], points[i + 1], r) for i in range(len(points) - 1)],
                                  mf.OpType.Add)


def cyl_x(x0, x1, y, z, r):
    return Manifold.cylinder(x1 - x0, r, r, SEG).rotate((0, 90, 0)).translate((x0, y, z))


def cyl_y(y0, y1, x, z, r):
    return Manifold.cylinder(y1 - y0, r, r, SEG).rotate((-90, 0, 0)).translate((x, y0, z))


def cyl_z(z0, z1, x, y, r, r2=None):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, SEG).translate((x, y, z0))


def xz_prism(cs, y0, y1):
    """2-D section in the XZ plane (2-D y = Z) extruded from Y = y0 to Y = y1."""
    return cs.extrude(y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def affine(m3, t):
    """3x4 matrix for Manifold.transform from a 3x3 rotation and a translation."""
    m3 = np.asarray(m3, float)
    return [list(m3[0]) + [t[0]], list(m3[1]) + [t[1]], list(m3[2]) + [t[2]]]


def rot_z_about(m, deg, cx, cy):
    return m.translate((-cx, -cy, 0)).rotate((0, 0, deg)).translate((cx, cy, 0))


# ------------------------------------------------------------------ front frame outline (XZ plane)
# Right lens in (u, z), u = outward from the lens centre; Wayfarer-like trapezoid, rounded later.
LENS_PTS = [(-25, 17), (-20.5, 20.5), (24, 20.5), (25, 17.5), (24.2, 4), (20.5, -12), (14, -19.6),
            (2, -20.5), (-12, -19.6), (-21, -13.5), (-25, 0)]


def lens_cs(side):
    s = 1 if side > 0 else -1
    pts = [(XC * s + u * s, z) for u, z in LENS_PTS]
    if s > 0:
        pts = pts[::-1]          # keep counter-clockwise after mirroring
    return CrossSection([pts]).offset(-3, JoinType.Round, 2, SEG).offset(3, JoinType.Round, 2, SEG)


LENS_L, LENS_R = lens_cs(-1), lens_cs(1)
LENSES = LENS_L + LENS_R


def outline_cs():
    rim = LENSES.offset(END, JoinType.Round, 2, SEG)
    brow = CrossSection.square((2 * X_EDGE, BROW_TOP - 9)).translate((-X_EDGE, 9))
    bridge = CrossSection.square((24, 10)).translate((-12, 8))
    # cheek pieces: fill the frame between each pod's outer end and the lower-outer rim, so the pods look part
    # of the frame and the cable leaving the pod side stays hidden behind the front from the pod to the corner
    cheeks = [CrossSection.batch_hull([
        CrossSection.square((6.6, POD_TOP - POD_BOT)).translate((s * (XC + 9.6) - 3.3, POD_BOT)),
        CrossSection.circle(2.5, SEG).translate((s * (XC + 22.5), -13.5))]) for s in (-1, 1)]
    u = rim + brow + bridge + cheeks[0] + cheeks[1]
    u = u.offset(-2.5, JoinType.Round, 2, SEG).offset(2.5, JoinType.Round, 2, SEG)   # round outer corners
    u = u.offset(4, JoinType.Round, 2, SEG).offset(-4, JoinType.Round, 2, SEG)       # fill inner corners
    return u


def lens_bottom(x):
    """Lowest Z of the lens openings at a given X (for placing the pods under the lenses)."""
    zs = []
    for poly in LENSES.to_polygons():
        n = len(poly)
        for i in range(n):
            (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
            if (x1 - x) * (x2 - x) <= 0 and x1 != x2:
                zs.append(z1 + (z2 - z1) * (x - x1) / (x2 - x1))
    return min(zs)


# ------------------------------------------------------------------ small boards in their pods
SW, SH, ST = D.SMALL_W, D.SMALL_H, 0.8          # 22 x 7 x 0.8
POD_X0, POD_X1 = -12.6, 12.6                    # pod outer, board-local x
POD_Y0, POD_Y1 = -5.0, 11.5                     # front wall at -5 (flush with the frame front), back cap at 11.5
POD_FWD = 4.5                                   # pods stick out 4.5 mm in front of the frame so they reach only
POD_SHIFT_Y = -POD_Y0 - POD_FWD                 # 7 mm behind its back face (cheek clearance); board-local y -> global y
POD_TOP = -21.0                                 # pod top (global Z), 0.5 mm below the lens edge
POD_BOT = -27.6                                 # pod bottom (global Z)
CAP_T = 1.2

# mic pod (board components up, sound holes through the floor)
MIC_ZC = POD_BOT + 1.0                          # board bottom face sits on a 1.0 mm floor
# speaker pod (board flipped, speaker faces 0.6 mm behind the outer surface)
SPK_ZC = POD_BOT + 0.6 + 1.48                   # component face of the board (global Z)


def board_xy(bx, by, flip):
    """Board coordinates (KiCad, mm from top-left, y down) -> pod-local x, y."""
    x = bx - SW / 2
    return (-x if flip else x), SH / 2 - by


def mic_pod_local():
    return rbox(POD_X0, POD_X1, POD_Y0, POD_Y1, POD_BOT - MIC_ZC, POD_TOP - MIC_ZC, 2.0) - mic_pod_neg()


def mic_pod_neg():
    """Everything cut out of the mic pod (also re-cut after the frame is united)."""
    cav = box(-11.25, 11.25, -3.75, POD_Y1 + 1, 0.0, 4.2)                     # board + parts, open at the back
    holes = []
    for p in D.MIC_BOARD:
        if p.ref in ("M1", "M2"):
            x, y = board_xy(p.x, p.y, False)
            holes.append(cyl_z(POD_BOT - MIC_ZC - 1, 0.1, x, y, 0.5))             # 1.0 mm sound hole
    return cav + Manifold.batch_boolean(holes, mf.OpType.Add)


def mic_cap_local():
    return box(-11.1, 11.1, POD_Y1 - CAP_T, POD_Y1, 0.15, 4.05)              # solid: the cable leaves sideways


def spk_pod_local():
    zb = POD_BOT - SPK_ZC                      # outer bottom, board-local
    body = rbox(POD_X0, POD_X1, POD_Y0, POD_Y1, zb, POD_TOP - SPK_ZC, 2.0)
    chin = rbox(-5.6, 5.6, -2.8, POD_Y1, -3.6, 0, 1.2)                         # room for J1 (2.9 mm) under the board
    return body + chin - spk_pod_neg()


def spk_pod_neg():
    """Everything cut out of the speaker pod (also re-cut after the frame is united)."""
    zb = POD_BOT - SPK_ZC
    cav = box(-11.25, 11.25, -3.75, POD_Y1 + 1, -1.5, ST)                      # board + speakers
    cav += box(-4.4, 4.4, -1.8, POD_Y1 + 1, -3.0, ST)                          # J1 and its plug
    cav += box(-10.0, 10.0, -3.0, POD_Y1 + 1, ST, ST + 1.6)                    # air behind the vent holes
    win = []
    for p in D.SPK_BOARD:
        if p.ref in ("SP1", "SP2"):
            x, y = board_xy(p.x, p.y, True)
            win.append(cyl_z(zb - 3, 0.0, x, y, 1.9))                          # 3.8 mm window
    return cav + Manifold.batch_boolean(win, mf.OpType.Add)


def spk_cap_local():
    cap = box(-11.1, 11.1, POD_Y1 - CAP_T, POD_Y1, -1.35, ST + 1.45)
    cap += box(-4.25, 4.25, POD_Y1 - CAP_T, POD_Y1, -2.85, ST)
    return cap


# Cable exit: the wires turn outward behind the plug (pod-local y 7.6-10.3) and leave through a slot in the
# pod's outer end wall straight into the corner groove, so no cable is exposed. Pre-mirror: mic pod at -X.
EXIT_Y = 9.0
EXIT_Z = {-1: 2.6, 1: 1.2}             # speaker wires pass behind the board's back edge, above it            # pod-local z of the exit (mic: above the board, speaker: under it)


def exit_point(side):
    zc = MIC_ZC if side < 0 else SPK_ZC
    return (side * (XC + 13.0), POD_SHIFT_Y + EXIT_Y, zc + EXIT_Z[side])


def exit_slot(side):
    z = EXIT_Z[side]
    x0, x1 = (-14.0, -10.9) if side < 0 else (9.5, 14.0)
    return place_pod(box(x0, x1, EXIT_Y - 1.2, EXIT_Y + 1.2, z - 1.15, z + 1.15), side)


def place_pod(m, side):
    zc = MIC_ZC if side < 0 else SPK_ZC
    return m.translate((side * XC, POD_SHIFT_Y, zc))


# ------------------------------------------------------------------ end blocks and temples
EB_X = 4.0                                     # end block width (inward from the frame edge)
EB_Y1 = FT + 7.0                               # end block back face
SCREW_Z = {-1: (2.5, 6.5), 1: (5.0, 19.0)}     # M2 screws through the temple into the end block
SCREW_Y = (FT + EB_Y1) / 2
CABLE_HOLE = dict(y0=FT + 1.6, y1=FT + 6.2, z0=15.0, z1=23.2)   # 8.2 x 4.6 mm, passes a 6-pin JST plug


def end_block(side):
    s = side
    xo, xi = s * X_EDGE, s * (X_EDGE - EB_X)
    blk = rbox(min(xo, xi), max(xo, xi), FT - 1, EB_Y1, 0, 24, 1.2)
    return blk


# temple housing (left), modelled at -X (pre-mirror). Two printed parts split at the main board's top face:
# a flat TRAY against the head (inner wall, rails, screws into the end block) and a curved COVER that is
# thin (10 mm overall) over the front half, where the board only carries low parts, and full depth only
# over the Teensy on its 8.5 mm sockets. Three M2 screws from the tray side hold the cover.
H_IN = -X_EDGE                  # inner face (touches the end block)
H_WALL = 1.2
PIN_TAIL = 1.2                  # socket pin tails under the main board: trim them to 1 mm after soldering
MB_BOT = H_IN - H_WALL - PIN_TAIL               # main board bottom face
MB_T = 1.6
PART_X = MB_BOT - MB_T                          # split plane tray / cover = board top face
SOCK_H, MALE_H, TEENSY_T, USB_H = 8.5, 2.54, 1.6, 2.6
TEENSY_BOT = PART_X - SOCK_H - MALE_H
TEENSY_TOP = TEENSY_BOT - TEENSY_T
CAV_OUT = TEENSY_TOP - USB_H - 0.3              # cavity outer face over the Teensy
CAV_OUT_THIN = PART_X - 4.6                     # over the front half: JST plugs (2.9 mm) + cable slack
H_OUT, H_OUT_THIN = CAV_OUT - H_WALL, CAV_OUT_THIN - H_WALL
H_Y0, H_Y1 = FT + 0.5, 90.2
CAV_Y0, CAV_Y1 = H_Y0 + H_WALL, H_Y1 - H_WALL
MB_Y_USB = 83.8                                 # main board USB end (bx = 0); board runs forward to y = 17.8
THICK_Y0 = MB_Y_USB - 35.56 - 0.8               # Teensy (and its sockets) start here
THIN_Y1 = 31.0                                  # thin section ends here, then the cover slopes out
H_Z0, H_Z1 = 0.2, 23.8
CAV_Z0, CAV_Z1 = H_Z0 + H_WALL, H_Z1 - H_WALL
MB_Z_BOT = 2.0                                  # by = 0 edge (board stands with that edge down)
MB_Z_TOP = MB_Z_BOT + 20.0
ARM_T = 4.5
R_OUT = 4.0
FRONT_SCREW = (10.3, 11.0)      # (y, z) from the cover's outer face into a tray boss (end block covers the tray here)
BACK_SCREWS = [(86.4, 3.4), (86.4, 20.6)]   # from the tray's inner face into cover bosses, behind the board


def mb_to_global():
    """3x4 transform, final frame: main-board coordinates (bx, -by, z up from the bottom face) -> global.
    Housing on the +X (left) side: parts face outward (+X), USB end (bx = 0) at the back, by = 0 edge down.
    A proper rotation (det +1), so the board is not mirrored."""
    rot = [[0, 0, 1], [-1, 0, 0], [0, -1, 0]]
    return affine(rot, (-MB_BOT, MB_Y_USB, MB_Z_BOT))


def arm_path(side):
    """Centre line of the temple arm from the housing back to the tip, with (thickness, height) per point."""
    s = side
    xc = s * (X_EDGE + ARM_T / 2)
    straight = 112.0
    bend = TEMPLE_LEN - straight
    pts = [(FT, 4.5, 10.0), (60, 4.5, 10.0), (FT + straight, 4.2, 8.5)]
    out = [((xc, y, HINGE_Z), t, h) for y, t, h in pts]
    a = math.radians(32)
    for f in (0.5, 1.0):
        out.append(((xc, FT + straight + bend * f * math.cos(a), HINGE_Z - bend * f * math.sin(a)),
                    4.0 - 0.5 * f, 8.0 - 1.8 * f))
    return out


def arm(side, y_start):
    pts = arm_path(side)
    pts = [((pts[0][0][0], y_start, pts[0][0][2]), pts[0][1], pts[0][2])] + [p for p in pts[1:] if p[0][1] > y_start + 1]
    pieces = []
    for (c0, t0, h0), (c1, t1, h1) in zip(pts, pts[1:]):
        def slab(c, t, h):
            return rbox(c[0] - t / 2, c[0] + t / 2, c[1] - 0.5, c[1] + 0.5, c[2] - h / 2, c[2] + h / 2, 1.4)
        pieces.append(Manifold.batch_hull([slab(c0, t0, h0), slab(c1, t1, h1)]))
    return Manifold.batch_boolean(pieces, mf.OpType.Add)


def housing_shell():
    thin = rbox(H_OUT_THIN, H_IN, H_Y0, THIN_Y1, H_Z0, H_Z1, R_OUT)
    thick = rbox(H_OUT, H_IN, THICK_Y0 - 0.5, H_Y1, H_Z0, H_Z1, R_OUT)
    tail = rbox(H_IN - ARM_T, H_IN, H_Y1 + 12, H_Y1 + 13, HINGE_Z - 5, HINGE_Z + 5, 1.4)
    # square inner-front edge where the housing meets the end block: no gap at the hinge to see the cables through
    joint = rbox(H_IN - 6, H_IN + 3, H_Y0, H_Y0 + 9, H_Z0, H_Z1, 1.0) ^ box(-200, H_IN, -50, 300, -50, 50)
    return Manifold.batch_hull([thin, thick]) + joint + Manifold.batch_hull([thick ^ box(-200, 0, H_Y1 - 8, H_Y1, -50, 50), tail])


def housing_cavity():
    r = R_OUT - H_WALL
    thin = rbox(CAV_OUT_THIN, H_IN - H_WALL, CAV_Y0, THIN_Y1, CAV_Z0, CAV_Z1, r)
    thick = rbox(CAV_OUT, H_IN - H_WALL, THICK_Y0, CAV_Y1, CAV_Z0, CAV_Z1, r)
    sq = box(PART_X - 0.01, H_IN - H_WALL, CAV_Y0, CAV_Y1, CAV_Z0, CAV_Z1)   # square corners in the tray
    return Manifold.batch_hull([thin, thick]) + sq


def _usb_cut():
    usb_x = TEENSY_TOP - USB_H / 2               # micro-USB plug overmold up to 11 x 7.5 mm
    zc = MB_Z_BOT + 10
    return rbox(usb_x - 4.0, usb_x + 4.0, MB_Y_USB, H_Y1 + 8, zc - 5.75, zc + 5.75, 1.5)


TRAY_SIDE = box(PART_X, 0, -50, 300, -50, 50)
COVER_SIDE = box(-300, PART_X, -50, 300, -50, 50)


def left_temple():
    """Tray (inner half of the housing) + arm. Screws into the end block through its inner wall."""
    body = (housing_shell() - housing_cavity()) ^ TRAY_SIDE
    body += arm(-1, H_Y1 + 12)
    for z0, z1 in ((CAV_Z0, CAV_Z0 + 1.0), (CAV_Z1 - 1.0, CAV_Z1)):          # rails under the board edges
        body += box(MB_BOT, H_IN - H_WALL + 0.01, MB_Y_USB - 66, MB_Y_USB, z0, z1)
    hole = box(H_IN - H_WALL - 1, H_IN + 1, CABLE_HOLE["y0"], CABLE_HOLE["y1"], CABLE_HOLE["z0"], CABLE_HOLE["z1"])
    screws = [cyl_x(H_IN - H_WALL - 1, H_IN + 0.1, SCREW_Y, z, 1.15) for z in SCREW_Z[-1]]
    y, z = FRONT_SCREW                                                          # boss for the cover's front screw
    body += cyl_x(CAV_OUT_THIN + 0.3, H_IN - H_WALL + 0.01, y, z, 2.3) - cyl_x(CAV_OUT_THIN - 1, H_IN - H_WALL - 1.0, y, z, 0.8)
    for y, z in BACK_SCREWS:                                                    # countersunk M2 from the head side
        screws.append(cyl_x(PART_X - 1, H_IN + 1, y, z, 1.2))
        screws.append(Manifold.cylinder(1.3, 1.0, 2.1, SEG).rotate((0, 90, 0)).translate((H_IN - 1.29, y, z)))
    return body - _usb_cut() - hole - Manifold.batch_boolean(screws, mf.OpType.Add)


def left_cover():
    """Curved outer half of the housing: thin over the front, deep over the Teensy, vents over the processor."""
    cover = (housing_shell() - housing_cavity()) ^ COVER_SIDE
    cover -= box(-300, 300, H_Y1 - 8, 400, -50, 50) ^ box(H_IN - ARM_T - 0.01, 0, -50, 400, -50, 50)  # arm stays on the tray
    for y, z in BACK_SCREWS:                                                    # bosses for the tray screws
        cover += cyl_x(CAV_OUT - 0.5, PART_X, y, z, 2.0) - cyl_x(CAV_OUT - 0.4, PART_X + 0.1, y, z, 0.8)
    y, z = FRONT_SCREW                                                          # countersunk front screw
    cover -= cyl_x(H_OUT_THIN - 1, CAV_OUT_THIN + 0.2, y, z, 1.2)
    cover -= Manifold.cylinder(1.3, 2.1, 1.0, SEG).rotate((0, 90, 0)).translate((H_OUT_THIN - 0.01, y, z))
    # ribs pressing the board onto the rails (clear of the sockets and of J1/J2 at the front end)
    for z0, z1 in ((CAV_Z0 + 0.3, CAV_Z0 + 1.3), (CAV_Z1 - 1.3, CAV_Z1 - 0.3)):
        cover += box(CAV_OUT - 0.5, PART_X, MB_Y_USB - 60, MB_Y_USB - 2, z0, z1) ^ \
            Manifold.batch_hull([rbox(H_OUT_THIN + 0.6, H_IN, H_Y0, THIN_Y1, H_Z0, H_Z1, R_OUT - 0.6),
                                 rbox(H_OUT + 0.6, H_IN, THICK_Y0 - 0.5, H_Y1, H_Z0, H_Z1, R_OUT - 0.6)])
    for i in range(6):                                                          # vents over the processor
        y = MB_Y_USB - 14 - i * 2.6
        cover -= rbox(H_OUT - 2, CAV_OUT + 0.5, y - 0.6, y + 0.6, 7.0, 17.0, 0.5)
    return cover - _usb_cut()


def right_temple():
    lug = rbox(X_EDGE, X_EDGE + ARM_T, H_Y0, EB_Y1 + 1.5, 1.0, 23.0, 1.5)
    body = lug + arm(1, EB_Y1)
    for z in SCREW_Z[1]:
        body -= cyl_x(X_EDGE - 0.1, X_EDGE + ARM_T + 1, SCREW_Y, z, 1.15)
        body -= Manifold.cylinder(1.3, 1.0, 2.1, SEG).rotate((0, 90, 0)).translate((X_EDGE + ARM_T - 1.29, SCREW_Y, z))
    return body


# ------------------------------------------------------------------ cable paths (global)
def corner_path(side, top_z):
    """Rib/groove centre line on the back face from the pod's outer end up the outer corner."""
    s = side
    # 1.9 mm outside the lens edge, i.e. inside the 3.5 mm rim band, so the cable is hidden from the front
    u_pts = [(16.5, -20.2), (22.1, -13.0), (26.1, 3.7), (26.5, min(top_z, 17.4))]
    if top_z > 17.4:
        u_pts.append((26.3, top_z))
    return [(s * (XC + u), z) for u, z in u_pts]


GROOVE_Y = FT + 0.4             # groove floor, just behind the frame back face
BROW_Z = 23.1


def frame_channels():
    """Ribs (added) and grooves (cut) for the two cables."""
    ribs, cuts = [], []

    def run(pts_xz, w, rib):
        for (x0, z0), (x1, z1) in zip(pts_xz, pts_xz[1:]):
            r = w / 2
            if rib:
                ribs.append(capsule((x0, GROOVE_Y + r, z0), (x1, GROOVE_Y + r, z1), r + 1.4))
            s = Manifold.sphere(r, 16)
            cuts.append(Manifold.batch_hull([s.translate((x0, GROOVE_Y + r, z0)), s.translate((x1, GROOVE_Y + r, z1)),
                                             s.translate((x0, GROOVE_Y + 20, z0)), s.translate((x1, GROOVE_Y + 20, z1))]))

    for side, w, top in ((-1, 3.0, 18.0), (1, 3.0, BROW_Z)):  # left corner: mic cable, right: speaker cable
        run(corner_path(side, top), w, True)
        # first leg: from the pod's side exit forward into the groove (cut + rib)
        r = w / 2
        (xa, za), e = corner_path(side, top)[0], exit_point(side)
        a = (xa, GROOVE_Y + w / 2, za)
        ribs.append(capsule(e, a, r + 1.2))
        sp = Manifold.sphere(r, 16)
        cuts.append(Manifold.batch_hull([sp.translate(e), sp.translate(a), sp.translate((e[0], e[1] + 20, e[2])),
                                         sp.translate((a[0], a[1] + 20, a[2]))]))
    brow = [(XC + 26.3, BROW_Z), (-(XC + 26.5), BROW_Z), (-(XC + 26.5), 19.0)]
    for (x0, z0), (x1, z1) in zip(brow, brow[1:]):            # brow groove, cut into the 6 mm brow (no rib)
        s = Manifold.sphere(1.4, 16)
        cuts.append(Manifold.batch_hull([s.translate((x0, FT - 1.4, z0)), s.translate((x1, FT - 1.4, z1)),
                                         s.translate((x0, FT + 20, z0)), s.translate((x1, FT + 20, z1))]))
    back_only = box(-200, 200, FT - 0.01, 60, -60, 60)
    inside = xz_prism(outline_cs(), FT - 0.01, 60)             # ribs never stick out past the frame outline
    rib = Manifold.batch_boolean(ribs, mf.OpType.Add) ^ back_only ^ inside
    return rib, Manifold.batch_boolean(cuts, mf.OpType.Add)


def front_frame():
    out = outline_cs()
    base = xz_prism(out, 0, FT)
    base -= xz_prism(LENSES, -1, FT + 1)                                            # open frame, no lenses
    rib, cuts = frame_channels()
    pods = place_pod(mic_pod_local(), -1) + place_pod(spk_pod_local(), 1)
    blocks = end_block(-1) + end_block(1)
    nose = Manifold.batch_boolean([
        rbox(-2, 2, 0, 9, -9, 3, 1.5).rotate((0, 0, 0)).rotate((0, -28 * s, 0)).translate((9.5 * s, FT - 1, -6))
        for s in (-1, 1)], mf.OpType.Add)
    frame = base + rib + pods + blocks + nose
    # recut the pod insides (the rib and blocks must not fill them) and the cable channels
    frame -= place_pod(mic_pod_neg(), -1) + place_pod(spk_pod_neg(), 1)
    frame -= cuts
    frame -= exit_slot(-1) + exit_slot(1)
    hole = box(-X_EDGE - 1, -X_EDGE + EB_X + 1.5, CABLE_HOLE["y0"], CABLE_HOLE["y1"], CABLE_HOLE["z0"], CABLE_HOLE["z1"])
    frame -= hole
    for s in (-1, 1):                                           # M2 pilot holes in the end blocks
        for z in SCREW_Z[s]:
            x0 = s * (X_EDGE - EB_X - 0.5)
            frame -= cyl_x(min(x0, s * (X_EDGE + 1)), max(x0, s * (X_EDGE + 1)), SCREW_Y, z, 0.8)
    return frame


# ------------------------------------------------------------------ board and part models (for the render)
COL = {
    "frame": (0.07, 0.07, 0.08, 1.0), "pcb": (0.08, 0.36, 0.17, 1.0), "teensy": (0.10, 0.42, 0.20, 1.0),
    "ic": (0.06, 0.06, 0.07, 1.0), "cap": (0.72, 0.58, 0.40, 1.0), "res": (0.10, 0.10, 0.10, 1.0),
    "jst": (0.93, 0.90, 0.80, 1.0), "metal": (0.78, 0.79, 0.80, 1.0), "gold": (0.85, 0.68, 0.30, 1.0),
    "socket": (0.12, 0.12, 0.13, 1.0), "cable_mic": (0.85, 0.20, 0.18, 1.0), "cable_spk": (0.15, 0.45, 0.85, 1.0),
    "lens": (0.55, 0.70, 0.78, 0.18), "lid": (0.07, 0.07, 0.08, 1.0),
}
FP_SIZE = {   # footprint -> (length along x at rot 0, width, height, colour)
    D.R0805: (2.0, 1.25, 0.55, "res"), D.C0805: (2.0, 1.25, 0.9, "cap"), D.L0805: (2.0, 1.25, 0.9, "res"),
    D.R0402: (1.0, 0.5, 0.35, "res"), D.C1206: (3.2, 1.6, 1.1, "cap"),
    D.TSSOP20: (4.4, 6.5, 1.1, "ic"), D.SOIC14: (3.9, 8.7, 1.6, "ic"), D.SOT235: (2.9, 1.6, 1.2, "ic"),
}


def board_model(parts, w, h, t, extra):
    """Parts on a board in board coordinates (bx, -by, z up from the bottom face). Returns {colour: Manifold}."""
    out = {"pcb": [box(0, w, -h, 0, 0, t)]}
    for p in parts:
        if p.dnp or p.side == "B" or p.fp not in FP_SIZE:
            continue
        L, W, H, c = FP_SIZE[p.fp]
        if int(round(p.rot)) % 180 == 90:
            L, W = W, L
        out.setdefault(c, []).append(box(p.x - L / 2, p.x + L / 2, -p.y - W / 2, -p.y + W / 2, t, t + H))
    for c, m in extra:
        out.setdefault(c, []).append(m)
    return out


def jst_side_entry(cx, edge_y, n, t, facing):
    """JST-SH side-entry receptacle + plug. facing +1 = mating face toward -by (board's top edge).
    Returns list of (colour, Manifold) in board coordinates (y = -by)."""
    wid = n + 4.0
    body = box(cx - wid / 2, cx + wid / 2, -(edge_y + 4.25), -edge_y, t, t + 2.9)
    plug = box(cx - wid / 2 + 1.2, cx + wid / 2 - 1.2, -edge_y, -edge_y + 4.6, t + 0.2, t + 2.7)
    return [("jst", body), ("jst", plug)]


def mic_board_parts():
    t = ST
    extra = jst_side_entry(SW / 2, 0.5, 6, t, 1)
    for p in D.MIC_BOARD:
        if p.ref in ("M1", "M2"):
            cy = p.y + (3.50 / 2 - 1.040)          # body centre (port is off-centre)
            extra.append(("metal", box(p.x - 1.325, p.x + 1.325, -cy - 1.75, -cy + 1.75, t, t + 0.98)))
    return board_model([p for p in D.MIC_BOARD if p.ref not in ("J1",)], SW, SH, t, extra)


def spk_board_parts():
    t = ST
    extra = jst_side_entry(SW / 2, 0.5, 4, t, 1)
    for p in D.SPK_BOARD:
        if p.ref in ("SP1", "SP2"):
            extra.append(("metal", cyl_z(t, t + 1.3, p.x, -p.y, 2.5)))
            extra.append(("gold", cyl_z(t + 1.3, t + 1.48, p.x, -p.y, 2.5, 2.2)))
    return board_model([p for p in D.SPK_BOARD if p.ref not in ("J1", "SP1", "SP2")], SW, SH, t, extra)


def main_board_parts():
    t = MB_T
    extra = []
    for p in D.MAIN:
        if p.ref in ("JT1", "JT2"):
            y = -p.y
            extra.append(("socket", box(0.0, 35.56, y - 1.27, y + 1.27, t, t + SOCK_H)))
            extra.append(("socket", box(0.0, 35.56, y - 1.27, y + 1.27, t + SOCK_H, t + SOCK_H + MALE_H)))
            for i in range(14):
                extra.append(("gold", box(1.27 + 2.54 * i - 0.32, 1.27 + 2.54 * i + 0.32, y - 0.32, y + 0.32,
                                          t + SOCK_H + MALE_H + TEENSY_T, t + SOCK_H + MALE_H + TEENSY_T + 1.0)))
        elif p.ref in ("J1", "J2"):
            n = 6 if p.ref == "J1" else 4
            wid = n + 4.0
            y = -p.y
            extra.append(("jst", box(D.MAIN_W - 4.75, D.MAIN_W - 0.5, y - wid / 2, y + wid / 2, t, t + 2.9)))
            extra.append(("jst", box(D.MAIN_W - 0.5, D.MAIN_W + 4.1, y - wid / 2 + 1.2, y + wid / 2 - 1.2, t + 0.2, t + 2.7)))
    tb = t + SOCK_H + MALE_H
    extra.append(("teensy", box(0.0, 35.56, -10 - 8.89, -10 + 8.89, tb, tb + TEENSY_T)))
    extra.append(("ic", box(15.0, 25.0, -15.0, -5.0, tb + TEENSY_T, tb + TEENSY_T + 1.0)))        # processor
    extra.append(("ic", box(27.0, 31.0, -12.0, -8.0, tb + TEENSY_T, tb + TEENSY_T + 0.8)))        # flash
    extra.append(("metal", box(-0.7, 4.9, -13.7, -6.3, tb + TEENSY_T, tb + TEENSY_T + USB_H)))    # micro-USB
    return board_model([p for p in D.MAIN if p.ref not in ("JT1", "JT2", "J1", "J2")], D.MAIN_W, D.MAIN_H, t, extra)


def pod_board_transform(side):
    """3x4: small-board coordinates (bx, -by, z up from the bare face) -> global.
    Mic: components up. Speaker: flipped about the board's y axis so the speakers face down."""
    if side > 0:    # final frame: mic at +X
        r, t = np.eye(3), np.array([-SW / 2, SH / 2, 0.0]) + np.array([XC, POD_SHIFT_Y, MIC_ZC])
    else:           # speaker at -X
        r, t = np.diag([-1.0, 1.0, -1.0]), np.array([SW / 2, SH / 2, ST]) + np.array([-XC, POD_SHIFT_Y, SPK_ZC])
    return affine(r, tuple(t))


def cables():
    """Cable centre lines (global, temple unrotated)."""
    em, es = exit_point(-1), exit_point(1)
    mic_in = [(-XC, POD_SHIFT_Y + 7.6, MIC_ZC + 2.25), (-XC - 3, POD_SHIFT_Y + EXIT_Y, em[2]), em]
    spk_in = [(XC, POD_SHIFT_Y + 7.6, SPK_ZC - 1.45), (XC + 3, POD_SHIFT_Y + EXIT_Y, es[2]), es]
    ym = GROOVE_Y + 1.9
    left = [(x, ym, z) for x, z in corner_path(-1, 18.0)]
    right = [(x, ym - 0.4, z) for x, z in corner_path(1, BROW_Z)]
    brow = [(-(XC + 26.5), FT - 0.9, BROW_Z), (-(XC + 26.5), FT - 0.9, 21.0)]
    yh = (CABLE_HOLE["y0"] + CABLE_HOLE["y1"]) / 2
    # the main board stands with its by = 0 edge at the bottom (see mb_to_global), so J1 is the upper connector
    j1 = (MB_BOT - MB_T - 1.45, MB_Y_USB - D.MAIN_W - 4.6, MB_Z_BOT + 14.7)
    j2 = (MB_BOT - MB_T - 1.45, MB_Y_USB - D.MAIN_W - 4.6, MB_Z_BOT + 5.0)
    mic = mic_in + left[:-1] + \
          [(-X_EDGE - 2, yh, 18.0), (j1[0], yh + 1.2, j1[2] + 0.8), (j1[0], j1[1] - 3, j1[2]), j1]
    spk = spk_in + right + \
          [((XC + 26.3), FT - 0.9, BROW_Z)] + brow + \
          [(-(XC + 26.5), yh, 21.0), (-X_EDGE - 2, yh, 21.0), (-72.2, 12.5, 19.0), (-72.2, 14.2, 11.0), (j2[0] - 1.2, 11.0, j2[2]),
           (j2[0], j2[1] - 3, j2[2]), j2]   # around the cover screw boss, behind the J1 plug
    mirror = lambda pts: [(-x, y, z) for x, y, z in pts]   # modelled at -X, final mic side is +X
    return mirror(mic), mirror(spk)


# ------------------------------------------------------------------ build + export
def to_trimesh(m):
    import trimesh
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(vertices=v, faces=f, process=False)


def build(write=True):
    import trimesh
    parts = {
        "front": front_frame(),
        "temple_left": left_temple(),
        "cover_left": left_cover(),
        "temple_right": right_temple(),
        "cap_mic": place_pod(mic_cap_local(), -1),
        "cap_speaker": place_pod(spk_cap_local(), 1),
    }
    parts = {k: m.mirror((1, 0, 0)) for k, m in parts.items()}   # mic side to +X (wearer's left)
    stl_dir = os.path.join(HERE, "stl")
    if write:
        os.makedirs(stl_dir, exist_ok=True)
        for f in os.listdir(stl_dir):
            if f.endswith(".stl"):
                os.remove(os.path.join(stl_dir, f))
        for name, m in parts.items():
            to_trimesh(m).export(os.path.join(stl_dir, name + ".stl"))

    # assembly scene (Y-up for glTF: x, z, -y)
    scene = trimesh.Scene()
    yup = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)

    def add(name, m, colour, group):
        if m is None or m.is_empty():
            return
        tm = to_trimesh(m)
        tm.apply_transform(yup)
        r, g, b, a = COL[colour]
        mat = trimesh.visual.material.PBRMaterial(
            name=colour, baseColorFactor=[r, g, b, a],
            metallicFactor=0.9 if colour in ("metal", "gold") else 0.0,
            roughnessFactor=0.35 if colour in ("metal", "gold", "lens") else 0.6,
            alphaMode="BLEND" if a < 1 else "OPAQUE", doubleSided=a < 1)
        tm.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(tm, node_name=f"{group}__{name}", geom_name=f"{group}__{name}")

    for name, m in parts.items():
        add(name, m, "frame", "frame")

    def add_board(name, model, tf):
        for c, ms in model.items():
            add(f"{name}_{c}", Manifold.batch_boolean(ms, mf.OpType.Add).transform(tf), c, f"board_{name}")

    add_board("mic", mic_board_parts(), pod_board_transform(1))
    add_board("speaker", spk_board_parts(), pod_board_transform(-1))
    add_board("main", main_board_parts(), mb_to_global())
    mic, spk = cables()
    add("mic_cable", tube(mic, 1.05), "cable_mic", "cable")
    add("speaker_cable", tube(spk, 0.9), "cable_spk", "cable")
    if write:
        scene.export(os.path.join(HERE, "glasses_v2.glb"))
    return parts, scene


if __name__ == "__main__":
    parts, scene = build()
    for k, m in parts.items():
        lo, hi = np.array(m.bounding_box()[:3]), np.array(m.bounding_box()[3:])
        print(f"{k:13s} size {hi - lo} vol {m.volume() / 1000:.1f} cm3 genus {m.genus()}")
    print("lens bottom at pod ends:", [round(lens_bottom(x), 2) for x in (-48.6, -23.4, 23.4, 48.6)],
          "pod top", POD_TOP)
    print("housing x", round(H_OUT, 2), "to", H_IN, "(thickness", round(H_IN - H_OUT, 1), "mm)")
