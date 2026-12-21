"""Check the released v2.1 assembly without the external reference frame.

Run with v2/local/venv-cad/bin/python v2/cad/concepts/check_fit.py.
Loads STL geometry, not the build's cached Python meshes. All distances are mm.
"""
import itertools
import json
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold, Mesh

import parts_v21 as P


def solid(path):
    t = trimesh.load(path)
    if not t.is_volume:
        raise ValueError(f"{path}: expected a single watertight, consistently wound body")
    m = Manifold(Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32)))
    if m.is_empty() or len(m.decompose()) != 1:
        raise ValueError(f"{path}: invalid solid")
    return m


def check(front=None):
    src = Path(P.OUT)
    meta = json.loads((src / "meta.json").read_text())
    h = meta["housing"]
    names = ("front", "temple_left", "housing_lid", "temple_right")
    parts = {k: front if k == "front" and front is not None else solid(src / f"{k}.stl")
             for k in names}
    boards = P.boards(meta["edge"], meta["y0"], meta["zh"], h)
    x, y = h["xi"], meta["y0"]

    def toe(m):
        return m.translate((-x, -y, 0)).rotate((0, 0, meta["toe"])).translate((x, y, 0))

    boards["board_main"] = toe(boards["board_main"])
    errors = []
    tests = 0

    def clear(name, a, b):
        nonlocal tests
        overlap = (a ^ b).volume()
        tests += 1
        if not np.isfinite(overlap) or abs(overlap) > 0.001:  # STL coordinate rounding at contact faces
            errors.append(f"{name}: {overlap:.5f} mm³")

    for a, b in itertools.combinations(parts, 2):
        clear(f"{a} / {b}", parts[a], parts[b])
    for k, m in boards.items():
        for name, part in parts.items():
            clear(f"{k} / {name}", m, part)
    # Slide populated boards in from behind. Sample every 0.5 mm, including
    # offsets to either side of centre and near the top of the PCB slot.
    for side, kind in ((1, "mic"), (-1, "speaker")):
        tf = P.pod_tf(side)
        board, plug = boards["board_" + kind], boards["plug_" + kind]
        clear(f"{kind} / plug", board, plug)
        assembly = board + plug
        for dx, dz in itertools.product((-0.15, 0.15), (0, 0.2)):
            for dy in np.arange(0, 8.1, 0.5):
                shift = tf[:, :3] @ [dx, dy, dz]
                clear(f"{kind} insertion {dx, dy, dz}", assembly.translate(shift), parts["front"])
        # Unobstructed openings up to the PCB port or speaker face, and air above the rear vent.
        for px in (-7.5, 7.5):
            if side > 0:
                path = P.cyl("z", -30, P.MIC["board"], 0.5, px, P.BYC + 1.95)
            else:
                b = P.SPK["board"]
                path = P.cyl("z", -30, b - 1.48, 2.55, px, P.BYC)
                path += P.cyl("z", b + 0.8, b + 1.5, 0.75, px, P.BYC)
            clear(f"{kind} acoustic openings {px}", path.transform(tf), parts["front"])
    # Drop the plugged-in carrier into the open tray from outside.
    move = trimesh.transformations.rotation_matrix(np.radians(meta["toe"]), [0, 0, 1])
    for dx in np.arange(0.5, 8.1, 0.5):
        shifted = boards["board_main"].translate(move[:3, 0] * dx)
        for target in ("front", "temple_left"):
            clear(f"carrier at +{dx} / {target}", shifted, parts[target])
    # Close the lid over the plugged-in assembly and slide the right arm over its lug.
    for step in np.arange(0.5, 12.1, 0.5):
        arm = parts["temple_right"].translate(move[:3, :3].T[:, 1] * step)
        clear(f"right arm at +{step}", arm, parts["front"])
        lid = parts["housing_lid"].translate(move[:3, 0] * step)
        for name, target in (("tray", parts["temple_left"]), ("front", parts["front"]), ("carrier", boards["board_main"])):
            clear(f"lid at +{step} / {name}", lid, target)
    # Rectangular cable overmould gauge. The actual USB cable needs a dry fit.
    usb = P.box(h["usb_x"] - 3.5, h["usb_x"] + 3.5, h["by1"] + 0.8, h["by1"] + 25,
                h["zc"] - 5.25, h["zc"] + 5.25)
    for target in ("temple_left", "housing_lid"):
        clear(f"USB 10.5 × 7 / {target}", toe(usb), parts[target])
    if errors:
        raise SystemExit(f"{len(errors)} of {tests} checks failed\n" + "\n".join(errors[:15]))
    print(f"PASS: {tests} clearance checks. Four watertight parts. Flexible wire routing requires a physical test.")


if __name__ == "__main__":
    check()
