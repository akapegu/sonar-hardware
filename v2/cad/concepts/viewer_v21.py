"""Viewer model for shell_v21 --slim: the outer shell plus simple board blocks, as a Y-up GLB (base64 text) and a JSON of
label positions / sizes for the web viewer. Run: viewer_v21.py <reference-frame.stl>  (output: viewer_v21/)"""
import sys, os, json, base64
sys.argv.append("--slim")
import numpy as np, trimesh
import shell_v21 as S
from manifold3d import CrossSection

HERE = os.path.dirname(os.path.abspath(__file__))
GL = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])   # CAD (X left, Y back, Z up) -> glTF (Y up)


def blk(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b


def mat(rgb, rough=0.6, metal=0.0):
    return trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=list(rgb) + [255], roughnessFactor=rough, metallicFactor=metal))


def main(stl):
    cs, lenses, _, _ = S.C.outline(stl, **S.LIP)
    front = S.front_part(cs, lenses)
    b = cs.bounds(); edge = max(-b[0], b[2])
    eb = (cs ^ CrossSection.square((10, 100)).translate((edge - 1.0, -50))).bounds()
    zh = (eb[1] + eb[3]) / 2
    y0 = float(S.wrap(edge)) + S.T - 0.5
    parts = {"frame__front": S.to_trimesh(front),
             "frame__temple_left": S.to_trimesh(S.temple(1, edge - 2.5, y0, zh, housing=True)),
             "frame__temple_right": S.to_trimesh(S.temple(-1, -(edge - 2.5), y0, zh))}
    sizes = {k: [round(float(v), 1) for v in m.extents] + [round(float(m.volume) / 1000, 1)] for k, m in parts.items()}

    P = S.POD; zc_pod = (P["z0"] + P["z1"]) / 2
    boards = {}
    for side, name in ((1, "mic"), (-1, "speaker")):          # +X = wearer's left = mics
        # the frame curves back toward its ends (wrap) but the board is flat: angle it along the chord of the curve
        xm = (P["x0"] + P["x1"]) / 2; xa_, xb_ = xm - 11, xm + 11
        th = side * np.arctan2(float(S.wrap(xb_) - S.wrap(xa_)), 22.0)
        yc = float(S.wrap(xa_) + S.wrap(xb_)) / 2 + (P["y0"] + P["y1"]) / 2
        Tm = trimesh.transformations.rotation_matrix(th, (0, 0, 1)); Tm[:3, 3] = (side * xm, yc, zc_pod)
        def put(m):
            return m.apply_transform(Tm)
        boards[f"board_{name}__pcb"] = (put(blk(-11, 11, -3.5, 3.5, -0.5, 0.5)), (40, 110, 60))
        for dx in (-7.5, 7.5):
            if name == "mic":   # bottom-port mics on top, bare side down
                boards[f"board_mic__m{dx:+.0f}"] = (put(blk(dx - 1.75, dx + 1.75, -1.3, 1.3, 0.5, 1.5)), (200, 200, 205))
            else:               # flipped: speakers face down
                boards[f"board_speaker__s{dx:+.0f}"] = (put(blk(dx - 2.25, dx + 2.25, -2.25, 2.25, -2.0, -0.5)), (190, 192, 196))
        print(name, "board angled %.1f deg" % np.degrees(th))

    # main board on edge in the housing, Teensy facing out, USB at the back (stack as in glasses_v2.py)
    xi = edge - 4.5; zc = zh - 6.5
    mb0 = xi + 1.2 + 1.2; mb1 = mb0 + 1.6
    by1 = y0 + S.H_LEN - 2.0; by0 = by1 - 66.0
    boards["board_main__pcb"] = (blk(mb0, mb1, by0, by1, zc - 10, zc + 10), (29, 106, 51))
    boards["board_main__plugs"] = (blk(mb1, mb1 + 2.9, by0 + 2, by0 + 8, zc - 7, zc + 7), (235, 235, 230))
    ty0 = by1 - 35.56
    for s in (-1, 1):
        zz = zc + s * (17.78 / 2 - 1.27)
        boards[f"board_main__socket{s:+d}"] = (blk(mb1, mb1 + 8.5 + 2.54, ty0, by1, zz - 1.27, zz + 1.27), (25, 25, 28))
    t0 = mb1 + 8.5 + 2.54
    boards["board_main__teensy"] = (blk(t0, t0 + 1.6, ty0, by1, zc - 8.89, zc + 8.89), (30, 90, 45))
    boards["board_main__usb"] = (blk(t0 + 1.6, t0 + 4.2, by1 - 5, by1 + 0.8, zc - 3.75, zc + 3.75), (170, 172, 178))

    scene = trimesh.Scene()
    for k, m in parts.items():
        m = m.copy(); m.visual = mat((42, 44, 48)); scene.add_geometry(m, node_name=k, geom_name=k)
    for k, (m, col) in boards.items():
        m.visual = mat(col, 0.5, 0.2 if "usb" in k else 0.0); scene.add_geometry(m, node_name=k, geom_name=k)
    scene.apply_transform(GL)
    od = os.path.join(HERE, "viewer_v21"); os.makedirs(od, exist_ok=True)
    glb = scene.export(file_type="glb")
    open(os.path.join(od, "glasses_v21.glb"), "wb").write(glb)
    open(os.path.join(od, "glasses_v21.txt"), "w").write(base64.b64encode(glb).decode())

    g = lambda x, y, z: [round(float(x), 1), round(float(z), 1), round(float(-y), 1)]
    lo, hi = scene.bounds
    info = dict(glb_kb=len(glb) // 1024, txt_kb=len(base64.b64encode(glb)) // 1024,
                target=[round(float(v), 1) for v in (lo + hi) / 2], ground=round(float(lo[1]) - 0.5, 1),
                labels=[["Mic pod · 2 mics", g(P["x0"] + 12.5, 4, P["z0"])],
                        ["Speaker pod · 2 speakers", g(-(P["x0"] + 12.5), 4, P["z0"])],
                        ["Main board (thin part)", g(xi + 10, y0 + 16, zc + 13)],
                        ["Teensy 4.0 (wide part)", g(xi + 22.7, y0 + 56, zc + 13)],
                        ["USB to computer", g(xi + 18, y0 + S.H_LEN, zc)]],
                sizes=sizes, edge=round(edge, 1), zh=round(zh, 1), y0=round(y0, 1))
    json.dump(info, open(os.path.join(od, "info.json"), "w"), indent=1)
    print(json.dumps(info))


if __name__ == "__main__":
    main(sys.argv[1])
