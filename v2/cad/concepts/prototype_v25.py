"""Slim v2.5. Tape over the bare pod board ends, no pod pilots or recesses."""
import json
import sys
import numpy as np

import prototype_v23 as base
from prototype_v22 import P, SRC, components, export, flare, solid
from check_fit import check

OUT = SRC.parent / "print_v25"


def profile(whole):
    # Follow the long side-to-bottom curve on both sides before filleting the
    # rim. The outer PCB corner and the bend in the wire groove limit the cut.
    controls = np.array([[60.55, -6], [58.05, -14.4], [58.85, -21.8], [52.45, -21.8]])
    t = np.linspace(0, 1, 121)
    arc = np.c_[(1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3] @ controls
    corner = P.CrossSection([np.vstack([arc, [[arc[-1, 0], -30], [70, -30], [70, -6]]])])
    return whole - corner - corner.mirror((1, 0))


def assembled():
    offset = json.loads((OUT / "origin.json").read_text())
    return solid(OUT / "1_front.stl").rotate((-90, 0, 0)).translate(offset)


def tape(side, end):
    """Nominal tape placement for visualization only. +Y is toward the cheek."""
    return P.box(*P.outer(end, 8.5, 13), 4.11, 4.19, -20.55, -17.55).transform(P.pod_tf(side))


def check_ends(m):
    boards = components()
    for side, kind in [(1, "mic"), (-1, "speaker")]:
        tf = P.pod_tf(side)
        b = (P.MIC if side == 1 else P.SPK)["board"]
        for end in (-1, 1):
            # Solid rear contact patch behind each strip, including the area
            # previously interrupted by a pilot. Stay away from the cable bend.
            patch = P.box(*P.outer(end, 11.3, 12.65), 3.60, 4.00, -20.48, -17.60)
            if (patch.transform(tf) - m).volume() > 1e-5:
                raise ValueError(f"Missing tape land at {kind} {end}")
            strip = tape(side, end)
            if (strip ^ (m + boards["plug_" + kind] + boards["board_" + kind])).volume() > 1e-5:
                raise ValueError(f"Tape guide intersects assembly at {kind} {end}")
            for dx in (-.25, .25):
                for dz in (0, .25):
                    edge = P.box(-11+dx, 11+dx, 4.11, 4.19, b+dz, b+dz+.8)
                    overlap = (edge.transform(tf) ^ strip).volume() / .08
                    if overlap < 1.5:
                        raise ValueError(f"Tape misses {kind} edge at {dx}, {dz}")
    # Check a continuous slab beneath the outside of the microphone slot.
    floor = P.box(10.5, 11.24, -3.3, 3.8, P.MIC["board"]-.65, P.MIC["board"]-.001)
    if (floor.transform(P.pod_tf(1)) - m).volume() > 1e-5:
        raise ValueError("Outer mic slot has insufficient support")
    print("PASS: four solid tape lands, 16 projected edge overlaps and outer mic floor")


def validate(m):
    check(m)
    base.check_ports(m)
    check_ends(m)
    old = base.assembled()
    if abs(m.bounding_box()[1] - old.bounding_box()[1]) > .001:
        raise ValueError("Front projection changed")
    for z in (-10, -14, -16, -18, -19, -20, -21):
        print(f"z {z}: half width {m.slice(z).bounds()[2]:.2f}")


if __name__ == "__main__":
    base.configure()
    # A smaller cross-section fillet leaves a larger flat for the tape and
    # keeps material below the outside PCB corner as the silhouette narrows.
    P.P.update(r=.75, bottom_lift=.045)
    parts, _, _ = P.build(sys.argv[1], trim_y=14, outline=profile)
    m = flare(parts["front"], base.SHIFT)
    OUT.mkdir(exist_ok=True)
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    (OUT / "origin.json").write_text(json.dumps([(x0+x1)/2, y0, (z0+z1)/2]))
    export(m, OUT / "1_front.stl")
    validate(assembled())
