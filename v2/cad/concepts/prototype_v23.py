"""Rebuild the outer-pod front from the original reference frame. Dimensions in mm."""
from itertools import product
from pathlib import Path
import sys
import numpy as np

from prototype_v22 import P, SRC, OUT as PREVIOUS, components, cut_seats, export, flare, solid, verify

OUT = SRC.parent / "print_v23"
OFFSET, SHIFT = 2.0, .65


def configure():
    # Re-evaluate the bent rim chord, both board transforms and both cable ramps.
    P.XM = P.LENS_C + 7.5 + OFFSET
    P.XA, P.XB = P.XM - 11, P.XM + 11
    P.P["x0"], P.P["x1"] = P.XM - P.POD_HALF, P.XM + P.POD_HALF
    P.CORNER_X = 52 + OFFSET
    P.TH = np.arctan2(float(P.wrap(P.XB) - P.wrap(P.XA)), 22)
    P.YC = (float(P.wrap(P.XA)) + float(P.wrap(P.XB)) + P.P["y0"] + P.P["y1"]) / 2
    P.XG = (P.pod_tf(1) @ [P.BW - 1.6, P.YBACK, 0, 1])[0] + 1.15
    P.MIC_SHIFT, P.MIC_REAR_WALL = SHIFT, 1.2


def assembled():
    # Undo export_print_v21.orient using the unchanged rim datums, with the
    # measured bounding-box centre saved by the generator.
    import json
    offset = json.loads((OUT / "origin.json").read_text())
    return solid(OUT / "1_front.stl").rotate((-90, 0, 0)).translate(offset)


def check_ports(front):
    # A 0.5 mm PCB hole plus 0.10 mm radial reserve, at all slot corners.
    for x, dx, dy in product((-7.5, 7.5), (-.25, .25), (-.2, .155)):
        probe = P.cyl("z", -24, P.MIC["board"], .35, x + dx, P.BYC + 1.95 + dy)
        if (front ^ probe.transform(P.pod_tf(1))).volume() > .00001:
            raise ValueError(f"Mic port clipped at {x}, {dx}, {dy}")
    print("PASS: 8 off-centre port checks")


if __name__ == "__main__":
    import json
    configure()
    parts, _, _ = P.build(sys.argv[1], trim_y=14.0)
    # Only the front changes. Keep compatibility with the original arms and lid.
    front = flare(cut_seats(parts["front"]), SHIFT)
    OUT.mkdir(exist_ok=True)
    x0, y0, z0, x1, y1, z1 = front.bounding_box()
    (OUT / "origin.json").write_text(json.dumps([(x0+x1)/2, y0, (z0+z1)/2]))
    export(front, OUT / "1_front.stl")
    loaded = assembled()
    verify(loaded, solid(PREVIOUS / "5_button_print_4x.stl"), components())
    check_ports(loaded)
    print("Bounds", loaded.bounding_box(), "pod angle", np.degrees(P.TH))
