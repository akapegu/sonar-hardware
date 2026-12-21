"""Generate a standalone offline inspection view of Sonar v2.3 through v2.5, in CAD millimetres."""
import base64
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from prototype_v23 import configure, assembled
from prototype_v22 import P, SRC, button, components, cut_seats, flare, mount, solid

HERE = Path(__file__).resolve().parent
DEST = HERE / "viewer_v23"
meta = json.loads((SRC / "meta.json").read_text())
h = meta["housing"]
blob = bytearray()
objects = []


def add(name, m, material, delta=(0, 0, 0), tol=.005):
    """Quantize the display mesh to 5 microns. Manufacturing meshes stay untouched."""
    mesh = m.simplify(tol).to_mesh()
    pts = np.rint(mesh.vert_properties[:, :3] * 200).astype(int)
    assert 0 < len(pts) < 65536 and np.abs(pts).max() < 32768
    faces = mesh.tri_verts.flatten().astype(int)
    objects.append([name, material, delta, len(pts), len(faces)])
    for data in [np.diff(pts, axis=0, prepend=[[0, 0, 0]]), np.diff(faces, prepend=0)]:
        blob.extend(data.astype("<i2").tobytes())


def toe(m, side=1):
    x, y = side * h["xi"], meta["y0"]
    return m.translate((-x, -y, 0)).rotate((0, 0, side * meta["toe"])).translate((x, y, 0))


def screw(length):
    # Display head recess, nominal major diameter, no thread detail.
    shank = P.cyl("z", -length, -.9, 1, 0, 0, 24)
    head = P.cone_z(-.9, 0, 1, 1.9, 0, 0)
    return (shank + head) - (P.box(-1, 1, -.2, .2, -.45, .1) + P.box(-.2, .2, -1, 1, -.45, .1))


def arm_screw(group, length, x, y, z, direction, side, travel):
    bolt = screw(length).rotate((0, direction * 90, 0)).translate((x, y, z))
    add(group, toe(bolt, side), "metal", travel)


def assembly(compare=False, taped=False):
    if taped:
        import prototype_v25 as slim
        configure()
        front = slim.assembled()
        add("corner", front ^ P.box(25, 65, -4, 25, -25, -2), "frame", tol=.009)
    else:
        old = cut_seats(solid(SRC / "front.stl"))
        old_flare = flare(old)
        old_tf = P.pod_tf(1)
        configure()
        # Superimpose the two older mouths in pod coordinates for direct comparison.
        change = P.pod_tf(1) @ np.linalg.inv(np.vstack([old_tf, [0, 0, 0, 1]]))
        control = old.transform(change)
        old_flare = old_flare.transform(change)
        front = assembled()
    add("front", front, "frame", tol=.024 if compare else .012)
    add("left", solid(SRC / "temple_left.stl"), "frame", (10, 19, 0))
    add("right", solid(SRC / "temple_right.stl"), "frame", (-14, 19, 0))
    add("lid", solid(SRC / "housing_lid.stl"), "lid", (65, 19, 0))
    y0 = meta["y0"]
    for y in [17.8, 22]:
        y += y0 - P.Y00
        arm_screw("leftFix", 5, h["xi"], y, 9, -1, 1, (-7, 19, 0))
        arm_screw("rightFix", 6, -meta["edge"] - 3.5, y, 12.5, -1, -1, (-29, 19, 0))
    arm_screw("lidFix", 8, h["xi"] + P.H_THIN, y0 + 5, h["zlo"] + 3.6, 1, 1, (80, 19, 0))
    for z in [h["zc"] - 9.7, h["zc"] + 9.5]:
        arm_screw("lidFix", 8, h["xi"], h["by1"] + 2.5, z, -1, 1, (-7, 19, 0))
    boards = components()
    for side, group in [(1, "mic"), (-1, "speaker")]:
        tf = P.pod_tf(side)
        shift = (0, 13, -6)
        b = (P.MIC if side > 0 else P.SPK)["board"]
        substrate = P.box(-11, 11, P.BYC - 3.5, P.BYC + 3.5, b, b + .8)
        packages = boards["board_" + group] - substrate.transform(tf)
        if side > 0:
            for x in (-7.5, 7.5):
                substrate -= P.cyl("z", b - .1, b + .9, .25, x, P.BYC + 1.95)
        board = substrate.transform(tf)
        plug = boards["plug_" + group]
        add(group, board, "pcb", shift)
        add(group, packages, "sensor", shift)
        add(group + "Plug", plug, "plug", shift)
        for end in (-1, 1):
            if taped:
                add(group + "Tape", slim.tape(side, end), "tape", (0, 24, -11))
                continue
            add(group + "Disc", mount(button(), side, end), "orange", (0, 22, -9))
            add(group + "Fix", mount(screw(5).translate((0, 0, 1.6)), side, end), "metal", (0, 32, -12))
        region = P.box(-16, 16, -6, 8, -25, -12).transform(tf)
        add(group + "Shell", front ^ region, "frame")
        if side == 1:
            if not compare and not taped:
                add("oldShell", old_flare ^ region, "frame")
                add("straightShell", control ^ region, "frame")
            # Slice across the centre of a mic port. Look along the local board X axis.
            slice_box = P.box(7.48, 7.52, -6, 7, -23, -14).transform(tf)
            add("flaredCut", front ^ slice_box, "frame", tol=.002)
            if not compare and not taped:
                add("oldCut", old_flare ^ slice_box, "frame", tol=.002)
                add("straightCut", control ^ slice_box, "frame", tol=.002)
            add("portBoard", board ^ slice_box, "pcb", (0, 4, 0))
            add("portMic", packages ^ slice_box, "sensor", (0, 4, 2))
    main = boards["board_main"]
    carrier = P.box(h["mb0"], h["mb1"], h["by0"], h["by1"], h["bz0"], h["bz1"])
    teensy = P.box(h["t0"], h["t0"] + 1.6, h["ty0"], h["by1"], h["zc"] - 8.89, h["zc"] + 8.89)
    usb = main ^ P.box(h["t0"] + 1.6, 90, 0, 140, -30, 30)
    add("carrier", toe(carrier), "pcb", (30, 19, 0))
    add("teensy", toe(teensy), "teensy", (43, 19, 0))
    add("teensy", toe(usb), "metal", (43, 19, 0))
    # Slice the populated CAD envelope by layer so sockets and pins remain visible.
    for lo, hi, mat in [(50, h["mb0"], "gold"), (h["mb1"], h["t0"], "chip")]:
        layer = main ^ P.box(lo, hi, 0, 140, -30, 30)
        add("carrier", toe(layer), mat, (30, 19, 0))


def add_round():
    from prototype_v24 import assembled as slim
    current = slim()
    add("round_front", current, "frame", tol=.024)
    region = P.box(39, 65, -4, 25, -25, -2)
    add("corner", assembled() ^ region, "frame", tol=.012)
    add("round_corner", current ^ region, "frame", tol=.012)
    for side, group in [(1, "mic"), (-1, "speaker")]:
        area = P.box(-16, 16, -6, 8, -25, -12).transform(P.pod_tf(side))
        add("round_" + group + "Shell", current ^ area, "frame", tol=.009)
    plane = P.box(7.48, 7.52, -6, 7, -23, -14).transform(P.pod_tf(1))
    add("round_flaredCut", current ^ plane, "frame", tol=.002)


if __name__ == "__main__":
    compare = "--round" in sys.argv
    taped = "--tape" in sys.argv
    if taped and compare:
        raise SystemExit("Select one revision per build")
    assembly(compare, taped)
    if compare:
        add_round()
    payload = base64.b64encode(gzip.compress(blob, compresslevel=9, mtime=0)).decode()
    template = HERE / "viewer_v25" if taped else DEST
    source = (template / "inspector.html").read_text()
    source = source.replace("@RENDER@", (DEST / "render.js").read_text())
    fragment = source.replace("@MESHES@", json.dumps(objects, separators=(",", ":"))).replace("@DATA@", payload)
    assert len(fragment.encode()) < 1000000
    fragment = fragment.replace("@COMPARE@", json.dumps(compare))
    dest = HERE / "viewer_v24" if compare else template
    dest.mkdir(exist_ok=True)
    shell = (DEST / "shell.html").read_text()
    if compare or taped:
        shell = shell.replace("v2.3", "v2.5" if taped else "v2.4")
    (dest / "index.html").write_text(shell.replace("@VIEW@", fragment))
    if "--inline" in sys.argv:
        Path(sys.argv[sys.argv.index("--inline") + 1]).write_text(fragment)
    print(len(objects), "meshes,", len(fragment), "characters")
