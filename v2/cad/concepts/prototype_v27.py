"""Ear-fit alternative to v2.6. Assembly in mm, +X on the electronics side."""
import numpy as np
import prototype_v26 as base
from corner_v27 import corner_trim
from prototype_v26 import P, HERE, H, Y0, ZH, BOX, HULL, move, toe

OUT = HERE / "print_v27"
FRAME, LID = OUT/base.FRAME.name, OUT/base.LID.name
# Sagittal centreline. Its first tangent continues the existing arm just
# beyond the tray. The forward sections and the two ear seats stay level.
CURVE = np.array([[110.2,10.43], [126.4,8.05], [133.7,-1.5], [135.8,-18.15]])
TUCK = 2.5
POD_OFFSET = 0.0  # Keep the original v2.5 board and connector datums.


# The diagonal coordinate q = |x| + 0.5 z keeps the whole pocket and all
# four tape patches on the unstretched side. At the split through the lens
# openings the bridge is unchanged and the outer rims take the full +5 mm.
SPLIT_Z = -4.83
Q = np.linspace(47.1,54.3,17)
SHIFT = base.EXTRA*base.smooth((Q-Q[0])/(Q[-1]-Q[0]))


def lateral(x,z):
    if z >= SPLIT_Z:
        return base.lateral(x)
    return x+np.sign(x)*np.interp(abs(x)+.5*z,Q,SHIFT)


def reshape(face):
    face = face.warp_batch(lambda v: base.widen(v, lambda x,z: x))
    high, low = face.split_by_plane((0,0,1),SPLIT_Z)
    high = high.warp_batch(lambda v: np.column_stack((base.lateral(v[:,0]),v[:,1:])))
    # Cut before shearing. Each band is affine, including its internal
    # wire groove, so long narrow triangles cannot fold over a bend.
    pieces = [high]
    for side in (1,-1):
        normal = np.array([side,0,.5])/np.sqrt(1.25)
        outer,low = low.split_by_plane(normal,Q[0]/np.sqrt(1.25))
        for i in range(1,len(Q)):
            outer, band = outer.split_by_plane(normal,Q[i]/np.sqrt(1.25))
            slope = (SHIFT[i]-SHIFT[i-1])/(Q[i]-Q[i-1])
            b = SHIFT[i]-slope*Q[i]
            pieces.append(band.transform(np.array([[1+slope,0,side*.5*slope,side*b],
                                                   [0,1,0,0],[0,0,1,0]])))
        pieces.append(base.move(outer,side))
    return P.U(pieces+[low])


def boards():
    return base.boards(POD_OFFSET)


def station(t):
    y, z = np.array([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]) @ CURVE
    inner = H["xi"]+base.EXTRA - (y-Y0)*np.tan(np.deg2rad(base.META["toe"]))
    x = inner + 2 - TUCK*base.smooth((t-.19)/.81)
    return np.array([x,y,z])


def hook():
    # Hull adjacent beads only. Rounded elongated cross-sections soften into
    # an oval at the tip, where the path is nearly vertical.
    sphere = P.Manifold.sphere(1,28)
    beads = []
    for t in np.linspace(0,1,23):
        p = station(t)
        u = base.smooth(t/.65)
        r = 2.01 + .74*u
        dz = 1.24*(1-u)
        bead = sphere.scale((2.01,r,r))
        beads.append(HULL([bead.translate(p+[0,0,s*dz]) for s in (-1,1)]))
    return P.U(HULL([a,b]) for a,b in zip(beads,beads[1:]))


def right_arm(m):
    return move(toe(m,-1),-1)


def balance_land():
    # A tall flat outside face between two softly raised stops. Narrow the
    # cross-section as it grows taller to preserve lateral arm compliance.
    # No notches cut into the original beam and no extra width on the inside.
    x = -H["xi"]
    rows = [(26,8.12,16.14,4.03),(29,7.83,16.36,4.18),
            (32,6.7,17.08,4.38),(35,5.12,18.08,3.81),
            (37,4.66,18.22,3.95),(39,4.52,18.28,3.36),
            (91,4.52,18.28,3.36),(93,4.66,18.22,3.95),
            (96,5.26,17.31,3.75),(99,6.86,15.48,3.83),
            (102,7.48,14.48,4.08),(105,7.66,14.02,3.97)]
    return right_arm(base.loft([(y,x-w,x-.003,lo,hi,1.48) for y,lo,hi,w in rows]))


def frame():
    front = base.build(reshape,POD_OFFSET).trim_by_plane((0,-1,0),-110.5)
    front -= right_arm(BOX(-66,-50,32,102,2,20))
    tip = hook()
    body = front + tip + tip.mirror((1,0,0)) + balance_land()
    return (body - corner_trim()).simplify(.0001)


def lid():
    # Leave the skin-side tray closed. Reuse the same USB and program access,
    # edge ribs, fastening tubes and seats. Only perforate the outer panels.
    _, cover, _, _ = P.housing(base.META["edge"],Y0,ZH)
    z, xi = H["zc"], H["xi"]
    cuts = []
    for y in [22.5,27.3,32.1,36.9,41.7,46.5,65.8,86.6,91.4]:
        x = xi + (P.H_THIN if y<50 else P.H_THICK)
        cuts.append(P.rbox(x-3.7,x+3.7,y-1.6,y+1.6,z-8.8,z+8.8,1.5))
    # Follow the actual sloping panel. Its two outer fillet centres are
    # 12.7 mm apart in X and 10 mm in Y. Keep material at both changes of angle.
    ang = np.arctan2(10,P.H_THICK-P.H_THIN)
    normal = np.array([np.sin(ang),-np.cos(ang),0])
    along = np.array([np.cos(ang),np.sin(ang),0])
    corner = np.array([xi+P.H_THIN-2.5,Y0+P.H_FROM-6.5,z])
    for d in [4,8.5,13]:
        tool = P.rbox(-3.6,3.6,-1.45,1.45,-8.8,8.8,1.4)
        cuts.append(tool.rotate((0,0,np.degrees(ang)-90)).translate(corner+normal*1.9+along*d))
    # Vents through the underside of the thick section only, beyond the ribs.
    for y in [61.5,66.35,71.2,76.05,80.9,85.75,90.6]:
        cuts.append(P.rbox(xi+8,xi+19,y-1.55,y+1.55,z-16,z-9,1.45))
    return cover - P.U(cuts)


def load():
    return base.load(OUT)


def balance(parts):
    """Solid PETG comparison only. Components, wiring and screws excluded."""
    halves = np.array([sum(part.trim_by_plane((s,0,0),0).volume()
                           for part in parts) for s in (1,-1)])*.00127
    moment = sum(m.volume*m.center_mass[0] for m in map(P.to_tm,parts))*.00127
    return halves, moment


if __name__ == "__main__":
    base.save(frame(),OUT,lid())
    for label, pair in [("v2.6",base.load()),("v2.7",load())]:
        halves, moment = balance(pair)
        print(label,"g L/R",halves.round(2),"g difference",round(halves[0]-halves[1],2),
              "g mm",round(moment,1),"bounds",np.round(pair[0].bounding_box(),2))
        for m in pair:
            print(m.status(),m.genus(),round(m.volume()/1000,3))
