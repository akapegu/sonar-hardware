"""Slim v2.4. Rounded lower corners on the v2.3 rim, unchanged cheek-side plugs."""
import json
import sys
import numpy as np
import prototype_v23 as base
from prototype_v22 import P, SRC, OUT as BUTTONS, components, solid, verify, export, mount, cut_seats, flare

OUT = SRC.parent / "print_v24"


def profile(whole):
    # Long tangent transition from the side into the lower rim. Mirror the
    # same curve before the rim fillets, cable routes and pocket cuts are made.
    controls = np.array([[60.475, -6.5], [58.9, -15.4], [59.75, -21.8], [53, -21.8]])
    t = np.linspace(0, 1, 121)
    arc = np.c_[(1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3] @ controls
    corner = P.CrossSection([np.vstack([arc, [[53,-30],[70,-30],[70,-6.5]]])])
    return whole - corner - corner.mirror((1, 0))


def assembled():
    offset = json.loads((OUT / "origin.json").read_text())
    return solid(OUT / "1_front.stl").rotate((-90, 0, 0)).translate(offset)


def validate(m):
    verify(m, solid(BUTTONS / "5_button_print_4x.stl"), components())
    base.check_ports(m)
    for side in (1, -1):
        # Recheck the annulus on the actual sliced export, allowing for STL rounding.
        ring = P.cyl("z", -4.95, -.001, 1.4, 0, 0, 48) - P.cyl("z", -4.201, .01, .851, 0, 0, 48)
        if (mount(ring, side, side) - m).volume() > 1e-5:
            raise ValueError("Outer screw wall too thin")
    old = base.assembled()
    if abs(m.bounding_box()[1] - old.bounding_box()[1]) > .001:
        raise ValueError("Front projection changed")
    for z in (-10, -14, -16, -18, -19, -20, -21):
        print(f"z {z}: half width {old.slice(z).bounds()[2]:.2f} -> {m.slice(z).bounds()[2]:.2f}")


if __name__ == "__main__":
    base.configure()
    parts, _, _ = P.build(sys.argv[1], trim_y=14, outline=profile)
    rim = parts["front"]
    for side in (1,-1):
        # Keep the rear edge of the pilot land flat where the fillet rises.
        rim += mount(P.cyl("z", -.6, .01, 1.46, 0, 0, 48), side, side)
    m = flare(cut_seats(rim), base.SHIFT)
    OUT.mkdir(exist_ok=True)
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    (OUT / "origin.json").write_text(json.dumps([(x0+x1)/2,y0,(z0+z1)/2]))
    export(m, OUT / "1_front.stl")
    validate(assembled())
