"""Sonar v2.6. One continuous frame, independent v2.5 lid. Millimetres.
Use the actual v2.5 front as the datum, so no original donor frame is needed.
X is positive toward the wearer's left, Y toward the ears, Z up.
"""
import json
import shutil

import numpy as np

from prototype_v22 import P, PODS, SRC, components, solid
import prototype_v25 as prev

HERE = SRC.parent
OUT = HERE / "print_v26"
FRAME = OUT / "1_unibody.stl"
LID = OUT / "2_housing_lid.stl"
META = json.loads((SRC / "meta.json").read_text())
H, Y0, ZH = META["housing"], META["y0"], META["zh"]
EXTRA = 5.0                          # 10 mm wider than v2.5, split equally at the rims.
POD_OFFSET = EXTRA                   # v2.6 moved the pods with the temples.
WINDOW = {1: 9.45, -1: 10.45}        # underside half-widths, with a shelf at each end
BOX, HULL = P.box, P.Manifold.batch_hull
prev.base.configure()


def move(m, side=1):
    return m.translate((side * EXTRA, 0, 0))


def toe(m, side=1):
    x = side * H["xi"]
    return m.translate((-x, -Y0, 0)).rotate((0, 0, side * META["toe"])).translate((x, Y0, 0))


def pod(m, side, offset=POD_OFFSET):
    return m.transform(P.pod_tf(side)).translate((side*offset,0,0))


def tape(side, end, offset=POD_OFFSET):
    return prev.tape(side,end).translate((side*offset,0,0))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def lateral(x, z=None):
    return x + np.sign(x)*EXTRA*smooth((np.abs(x)-14)/12)


BROW_START, BROW_SCALE = 18.5, 1.25


def brow(z):
    return z+(BROW_SCALE-1)*np.maximum(z-BROW_START,0)


def widen(v, lateral_fn=lateral):
    x, y, z = v.T
    u = np.abs(x)
    # Only stretch empty rim between the original nose pad and board land.
    # On the front, add 1.9 mm at the bridge, feather into the two brows.
    extra = .78 + 1.12 * (1-smooth((u-4)/15))
    extra *= 1-smooth((u-49)/12)
    extra *= smooth((z+15)/9)
    depth = y-P.wrap(x)
    y = y - extra * (1-smooth(depth/2.85))
    # Grow the existing curved face of the lower rail. The shallowest
    # point of the front PCB stop is 0.608 mm behind that surface.
    rail = smooth((u-22)/10)*(1-smooth((u-55)/5))*smooth((-z-9)/6)
    y -= .78 * rail * (1-smooth(depth/.59))
    return np.column_stack((lateral_fn(x,z), y, z))


def open_pods(f, offset=POD_OFFSET):
    for side, kind in PODS:
        half = WINDOW[side]
        b = (P.MIC if side > 0 else P.SPK)["board"]
        # Radius the two inside corners where the ledges join the rail.
        # Rebuild the speaker shelves out to the actual circular envelope
        # instead of leaving the old rectangular speaker cut in the block.
        if side < 0:
            for end in (-1,1):
                support = BOX(*P.outer(end,7.3,11.5),-3.49,4.07,-21.18,b-.003)
                f += pod(support, side, offset)
        r = 1.05 if side > 0 else 3.05
        outline = P.CrossSection.square((2*(half-r),9)).offset(r,P.R,2,64)
        cut = outline.extrude(28+b+.06).translate((-half+r,P.BYC-P.BH+r+.002,-28))
        f -= pod(cut, side, offset)
    return f


def loft(rows):
    slabs = [P.rslab(x0,x1,y,z0,z1,r) for y,x0,x1,z0,z1,r in rows]
    return P.U(HULL([a,b]) for a,b in zip(slabs,slabs[1:]))


def left():
    # Rebuild the tray with only the three lid fixings. No plugged screw
    # holes or empty internal lug mortises. Reuse the v2.5 carrier datums.
    old = P.LUG_Y1, P.LUG_SCREW_Y
    try:
        P.LUG_Y1, P.LUG_SCREW_Y = Y0 + 23.8 - P.Y00, ()
        tray, _, h, screws = P.housing(META["edge"], Y0, ZH)
    finally:
        P.LUG_Y1, P.LUG_SCREW_Y = old
    assert h == H
    xi = H["xi"]
    tail = P.arm(1, xi+2, Y0, ZH, Y0+P.H_LEN-3)
    # Broad buttress from outer post to tray wall between the two wire ports.
    shoulder = loft([
        (8.4, 59.42, 61.76, 6.05, 11.95, .82),
        (10.2,58.53, 62.58, 5.85, 12.06, .91),
        (12.1,58.16, 63.32, 5.78, 12.10, .96),
        (13.2,58.07, 63.49, 5.77, 12.10, .98),
        (16.0,58.02, 63.45, 5.65, 12.15, .94),
        (19.5,58.02, 62.82, 5.50, 12.45, .94),
        (21.3,58.02, 61.70, 5.50, 12.45, .88),
        (22.9,58.02, 59.52, 5.50, 12.45, .67),
    ])
    # Fill the former gap between the lug and the inner tray wall.
    shoulder += BOX(xi+.4,xi+2.6,Y0+1.0,Y0+8.7,5.43,12.58)
    # Strengthen the long inner wall between the two rows of pin tails.
    spine = P.rbox(xi+.78,xi+2.05,h["by0"]-1,h["by1"]+1,h["zc"]-6,h["zc"]+6,.55)
    # Spread bending at the end of the tray into the thicker arm section.
    heel = loft([
        (97.0, xi+.05,xi+4.50, 5.25,16.35,.98),
        (99.6, xi+.02,xi+4.42, 6.05,15.56,1.18),
        (103., xi+.03,xi+4.18, 7.09,14.83,1.49),
        (109., xi+.12,xi+3.88, 8.05,14.04,1.65),
    ])
    return move(toe((tray+shoulder+spine+tail+heel)-screws))


def right():
    # A smooth solid elbow in place of the slotted fork. The vertical
    # speaker cable channel runs just inboard of the forward edge.
    shoulder = loft([
        (8.40, -61.70,-60.43, 8.12,16.72,.57),
        (9.65, -62.54,-60.43, 7.80,16.91,.85),
        (11.2, -63.15,-60.43, 7.61,17.10,1.10),
        (12.5, -63.43,-59.94, 7.49,17.16,1.22),
        (13.8, -63.50,-59.36, 7.46,17.16,1.28),
        (15.3, -63.48,-58.77, 7.46,17.12,1.36),
        (16.9, -63.42,-58.35, 7.49,17.05,1.45),
        (18.9, -63.31,-58.10, 7.56,16.96,1.50),
        (21.0, -63.18,-58.00, 7.64,16.85,1.53),
        (26.0, -62.75,-58.00, 7.77,16.57,1.62),
        (31.0, -62.31,-58.00, 7.89,16.26,1.72),
        (37.0, -62.05,-58.00, 7.99,16.08,1.84),
        (42.0, -61.95,-58.05, 8.18,15.76,1.87),
    ])
    tail = P.arm(-1, -H["xi"]-2, Y0, ZH, 35.5)
    return move(toe(shoulder + tail, -1),-1)


def build(reshape=None, pod_offset=POD_OFFSET):
    # Retire both projecting screw lugs. The part of each original root
    # still inside the rim merges into the solid elbow below.
    face = prev.assembled() ^ BOX(-80,80,-10,12.62,-30,30)
    # The right lug also reached across the top of the speaker wire groove.
    # Remove that overhang before sweeping the replacement arm around it.
    face -= BOX(-60.56,-58.73,9.68,14,8.28,16.63)
    face = open_pods(reshape(face) if reshape else face.warp_batch(widen), pod_offset)
    # Split first so even the long thin triangles sit on one side of
    # the stretch plane. Keep the two bed flats above the wire groove.
    high, low = face.split_by_plane((0,0,1), BROW_START)
    high = high.scale((1,1,BROW_SCALE)).translate((0,0,BROW_START*(1-BROW_SCALE)))
    frame = low + high + left() + right()
    # Small flats on both brow crowns give the inverted frame a common plane.
    frame ^= BOX(-95,105,-10,170,-40,21.65)
    return frame


def boards(offset=POD_OFFSET):
    d = components()
    for side, name in PODS:
        for prefix in ("board_", "plug_"):
            key = prefix+name
            d[key] = d[key].translate((side*offset,0,0))
    d["board_main"] = move(toe(d["board_main"]))
    return d


def save(frame, out=OUT, cover=None):
    out.mkdir(exist_ok=True)
    # Invert on the brow. Both temples and bridge carry bending in the XY plane.
    print_body = frame.rotate((180,0,0))
    x0,y0,z0,x1,y1,_ = print_body.bounding_box()
    origin = [(x0+x1)/2,(y0+y1)/2,z0]
    print_body = print_body.translate(-np.array(origin))
    P.to_tm(print_body).export(out/FRAME.name)
    (out / "origin.json").write_text(json.dumps(origin)+"\n")
    if cover is None:
        shutil.copyfile(HERE/"print_v21/3_housing_lid.stl", out/LID.name)
    else:
        # The supplied cover is in the tray's local coordinates, before toe-in.
        flat = cover.rotate((0,-90,0))
        x0,y0,z0,x1,y1,_ = flat.bounding_box()
        P.to_tm(flat.translate((-(x0+x1)/2,-(y0+y1)/2,-z0))).export(out/LID.name)


def load(out=OUT):
    body = solid(out/FRAME.name).translate(json.loads((out/"origin.json").read_text())).rotate((180,0,0))
    # Lid STL is head-side down, centred in X/Y after undoing toe.
    lid = solid(out/LID.name).rotate((0,90,0))
    ref = solid(SRC/"housing_lid.stl")
    ctr = lambda m: np.mean(np.reshape(m.bounding_box(),(2,3)),axis=0)
    lid = lid.rotate((0,0,META["toe"]))
    lid = lid.translate(ctr(ref)-ctr(lid))
    return body, move(lid)


if __name__ == "__main__":
    frame = build()
    print(frame.status(),frame.genus(),frame.volume(),len(frame.decompose()),frame.bounding_box())
    save(frame)
    body, lid = load()
    print("Overlap", (body^lid).volume())
    for name, m in boards().items():
        print(name, (body^m).volume(),(lid^m).volume())
