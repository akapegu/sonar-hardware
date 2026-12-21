"""Build and check the v2.2 retaining buttons and front from the v2.1 assembly STL."""
from itertools import product
import json
from pathlib import Path

import numpy as np
from manifold3d import Manifold

import parts_v21 as P
from check_fit import check, solid
from export_print_v21 import orient, rx

SRC = Path(P.OUT)
OUT = SRC.parent / "print_v22"
TEST = OUT / "fit_tests"
X, Z = 12.85, -19.05      # pilot centre relative to the middle of each pod
SEAT, THICK, RAD = 4.03, 1.8, 2.75
DEPTH, PILOT = 4.2, 0.85
PODS = ((1, "mic"), (-1, "speaker"))


def button():
    # Flat on the bed. Break the outside edge facing the cheek.
    blank = P.cyl("z", 0, THICK - .25, RAD, 0, 0, 72)
    blank += Manifold.cylinder(.25, RAD, RAD - .25, 72).translate((0, 0, THICK - .25))
    bore = P.cyl("z", -.1, THICK + .1, 1.15, 0, 0, 64)
    bore += Manifold.cylinder(1.05, 1.15, 2.20, 64).translate((0, 0, THICK - .95))
    return blank - bore


def fastener():
    # 5 mm overall, 3.8 mm head at 90 degrees. Seat 0.2 mm below the rim.
    top = THICK - .2
    body = P.cyl("z", top - 5, top - .9, 1, 0, 0, 64)
    return body + Manifold.cylinder(.9, 1, 1.9, 64).translate((0, 0, top - .9))


def mount(part, side, end):
    return part.rotate((-90, 0, 0)).translate((end * X, SEAT, Z)).transform(P.pod_tf(side))


def cut_seats(front):
    cuts = []
    for side, end in product((1, -1), repeat=2):
        # Face only the rim under the disc. Keep the original slot and front stop.
        spot = P.cyl("z", 0, 4, RAD + .2, 0, 0, 72)
        pilot = P.cyl("z", -DEPTH, .2, PILOT, 0, 0, 48)
        cuts.append(mount(spot + pilot, side, end))
        # Require solid material around each pilot and beyond its tip.
        gauge = mount(P.cyl("z", -DEPTH - .75, 0, 1.4, 0, 0, 48), side, end)
        if (gauge - front).volume() > 1e-5:
            raise ValueError(f"Insufficient pilot wall at {side}, {end}")
    return front - P.U(cuts)


def flare(front, shift=0):
    # Sweep only the front half of the outer mouth forward (-Y). Preserve the
    # original throat at the PCB, straight line of sight and the cheek-side web.
    b, y = P.MIC["board"], P.BYC + 1.95 - shift
    for x in (-7.5, 7.5):
        wedge = Manifold.batch_hull([P.cyl("z", b - .21, b - .2, 1.5, x, y),
                                     P.cyl("z", b - 1.5, b - 1.49, 1.5, x, y - 1.29)])
        wedge ^= P.box(x - 2, x + 2, -2, y, b - 2, b)
        tool = wedge.transform(P.pod_tf(1))
        removed = (front ^ tool).volume()
        if not .4 < removed < 1.6:
            raise ValueError(f"Unexpected mic flare volume {removed}")
        print(f"Mic x={x:+g} mm, removed {removed:.3f} mm³")
        front -= tool
    return front


def coupon(front, side):
    return front ^ P.box(*P.outer(side, 23, 62), -1, 30, -25, -9)


def export(m, path):
    # Return the STL reloaded and transformed back to assembly coordinates.
    mesh = P.to_tm(m)
    rot = rx(90)
    printed = orient(mesh, rot)
    shift = printed.vertices[0] - rot[:3, :3] @ mesh.vertices[0]
    printed.export(path)
    saved = solid(path)
    print(f"{path.name}: {printed.volume / 1000:.3f} cm³")
    return saved.translate(-shift).rotate((-90, 0, 0))


def components():
    meta = json.loads((SRC / "meta.json").read_text())
    return P.boards(meta["edge"], meta["y0"], meta["zh"], meta["housing"])


def verify(front, disc, boards):
    check(front)
    screw = fastener()
    min_area = np.inf
    for side, kind in PODS:
        tf = P.pod_tf(side)
        b = (P.MIC if side == 1 else P.SPK)["board"]
        board, plug = boards["board_" + kind], boards["plug_" + kind]
        for end in (-1, 1):
            tab, bolt = mount(disc, side, end), mount(screw, side, end)
            # The thread intentionally bites into the pilot. The core must fit.
            core = mount(P.cyl("z", -3.4, .1, .84, 0, 0), side, end)
            for label, a, target in (("seat", tab, front), ("head", bolt, tab),
                                     ("pilot", core, front), ("PCB", tab + bolt, board),
                                     ("connector and cable", tab + bolt, plug)):
                if abs((a ^ target).volume()) > .001:
                    raise ValueError(f"{kind} {end}: interference with {label}")
            # Push a bare PCB 0.10 mm into the retainer plane. Test at all
            # four extremes of slot play. Report average blocked cross-section.
            for dx, dz in product((-.25, .25), (0, P.SLOT_C)):
                gauge = P.box(-11 + dx, 11 + dx, SEAT, SEAT + .1, b + dz, b + dz + .8)
                area = (tab ^ gauge.transform(tf)).volume() / .1
                min_area = min(min_area, area)
                if area < .25:
                    raise ValueError(f"{kind} {end}: insufficient capture at {dx}, {dz}")
    print(f"PASS: four button and screw fits, 16 edge captures, minimum {min_area:.3f} mm²")


def main():
    TEST.mkdir(exist_ok=True, parents=True)
    (OUT / "alternate").mkdir(exist_ok=True)
    control = cut_seats(solid(SRC / "front.stl"))
    new = flare(control)
    path = OUT / "5_button_print_4x.stl"
    P.to_tm(button()).export(path)
    disc = solid(path)
    front = export(new, OUT / "1_front.stl")
    for side, name in PODS:
        export(coupon(new, side), TEST / f"{name}_pod.stl")
    export(coupon(control, 1), TEST / "mic_pod_straight.stl")
    boards = components()
    verify(front, disc, boards)
    straight = export(control, OUT / "alternate" / "1_front_straight.stl")
    verify(straight, disc, boards)


if __name__ == "__main__":
    main()
