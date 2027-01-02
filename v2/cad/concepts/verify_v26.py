"""Validate the parts a printer receives, after export and assembly transforms."""
from itertools import product
import sys
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import trimesh

import prototype_v26 as cad
from prototype_v26 import (P, H, PODS, Y0, BOX, move, toe, prev,
                           HERE, OUT, FRAME, LID, EXTRA, WINDOW)

KIT = HERE.parent / "Sonar-v2.6-unibody.zip"
FILES = {FRAME.name: FRAME, LID.name: LID, "PRINT.md": OUT/"PRINT.md",
         "Sonar-v2.6.html": HERE/"viewer_v26/index.html"}


def wires(model=cad):
    # Centres along the two channels, sampled from the nominal curved rim.
    # Only the long runs, excluding the free bends near plugs and sockets.
    def pt(x,z):
        xx = model.lateral(x,z)
        return (xx, float(P.wrap(x))+4.38, cad.brow(z))

    top = [(0,13),(4,13.32),(8,13.67),(10,13.90),(12,14.16),(13,14.4),
           (14,14.68),(15,15.25),(16,15.8),(17,16.29),(20,17.48),(23,18.30),
           (26,18.87),(29,19.25),(32,19.49),(35,19.59),(38,19.56),(41,19.43),
           (44,19.18),(47,18.78),(50,18.08),(52,17.42),(54,16.38),(55,15.73),
           (56,14.91),(57,13.89),(58,12.62)]
    side = [(54.61,-12),(56.30,-10),(57.44,-8),(58.27,-6),(58.85,-4),
            (59.24,-2),(59.48,0),(59.58,2),(59.59,4)]
    turn = [(59.59,7),(59.57,8),(59.45,9),(59.23,10),(58.92,11),(58.56,12)]
    # The two exits share the left tray's lateral offset.
    return {"mic": [pt(x+.05,z) for x,z in side] + [(59.64+EXTRA,12.7,3.7),(60.5+EXTRA,15.8,3)],
            "speaker": [pt(-x,z) for x,z in side+turn] +
                       [pt(-x,z) for x,z in reversed(top)] +
                       [pt(x,z) for x,z in top[1:-1]] +
                       [(56.94+EXTRA,10.58,14.),(57.85+EXTRA,11.65,14.),
                        (60.15+EXTRA,12.8,14.),(60.73+EXTRA,16.,14.)]}


def checks(model=cad, lid_genus=9, gap_points=(30,60,100,140)):
    frame, lid = model.load()
    boards = model.boards()
    errors, count = [], 0

    def pod(part, side):
        return cad.pod(part,side,model.POD_OFFSET)

    def test(name, ok):
        nonlocal count
        count += 1
        if not ok:
            errors.append(name)

    def clear(name, x, y):
        val = (x^y).volume()
        test(f"{name} overlap {val:.6f} mm³", abs(val)<.001)

    def filled(name, probe):
        val = (probe-frame).volume()
        test(f"{name} missing {val:.6f} mm³", abs(val)<.0001)

    for m, name, genus in ((frame,"body",4),(lid,"lid",lid_genus)):
        test(name+" topology", m.genus()==genus)
    for obj in (model.FRAME,model.LID):
        mesh = trimesh.load(obj)
        test(obj.name+" bed",abs(mesh.bounds[0,2])<.0001)
        test(obj.name+" triangles",np.all(mesh.area_faces>0))
        print(obj.name,np.round(mesh.extents,2),"mm,",round(mesh.volume/1000,3),"cm³")
    if model is cad:
        test("original lid",LID.read_bytes()==(HERE/"print_v21/3_housing_lid.stl").read_bytes())
    previous = prev.assembled()
    width = lambda m: m.bounding_box()[3] - m.bounding_box()[0]
    test("front width vs v2.5",abs(width(frame)-width(previous)-10)<.06)
    for y in gap_points:
        sect=frame.rotate((90,0,0)).slice(y).decompose()
        gap = min(s.bounds()[0] for s in sect if s.bounds()[0]>0)-max(s.bounds()[2] for s in sect if s.bounds()[2]<0)
        target = 2*(H["xi"]+EXTRA-(y-Y0)*np.tan(np.deg2rad(cad.META["toe"])))
        test(f"arm spacing at {y}",abs(gap-target)<.05)
        print("Inside at y =",y,"mm:",round(gap,2),"mm")
    bridge = frame.rotate((0,90,0)).slice(0).area()
    old = previous.rotate((0,90,0)).slice(0).area()
    print("Bridge centre",round(old,2),"to",round(bridge,2),"mm²")
    test("bridge section",bridge > old*1.3)
    # Continuous solid cores where the four arm screw holes used to be.
    for side in (-1,1):
        z = 9 if side>0 else 12.5
        core = BOX(*P.outer(side,59.4,61.65),14,21,z-2.15,z+2.15)
        filled("arm root "+str(side),move(toe(core,side),side))
    clear("closed lid",frame,lid)
    for k,m in boards.items():
        clear(k+" / body",m,frame)
        clear(k+" / cover",m,lid)
    for side,name in PODS:
        tf = P.pod_tf(side)
        sub, plug = boards["board_"+name], boards["plug_"+name]
        clear(name+" plug",sub,plug)
        b=(P.MIC if side>0 else P.SPK)["board"]
        # Slide a fully populated board with the mated JST toward the front.
        for dx,dz in product((-.2,0,.2),(0,.2)):
            for dy in np.arange(0,9.1,.5):
                assembled = (sub+plug).translate(tf[:,:3] @ [dx,dy,dz])
                clear(f"{name} slide {dx,dy,dz}",assembled,frame)
        # Entire opening is clear below the two boards, including the rear.
        w=WINDOW[side]-.02
        clear(name+" bottom",pod(BOX(-w,w,-.25,7,-25,b-.01),side),frame)
        for x in (-7.5,7.5):
            for dx,dy in product((-.25,.25),(-.2,.155)):
                cx=x+dx
                if side>0:
                    path=P.cyl("z",-30,b,.5,cx,P.BYC+1.95+dy)
                else:
                    path=P.cyl("z",-30,b-1.73,2.55,cx,P.BYC+dy)
                    path+=P.cyl("z",b+.8,b+1.3,.75,cx,P.BYC+dy)
                clear(f"{name} acoustic path {x,dx,dy}",pod(path,side),frame)
        for end in (-1,1):
            seat = BOX(*P.outer(end,w+.045,10.735),-.1,3.45,b-.64,b-.01)
            filled(f"{name} end shelf {end}",pod(seat,side))
            patch = BOX(*P.outer(end,11.3,12.65),3.6,4.,-20.48,-17.60)
            filled(f"{name} tape land {end}",pod(patch,side))
            strip=cad.tape(side,end,model.POD_OFFSET)
            clear(name+" tape",strip,sub+plug+frame)
            for dx,dz in product((-.25,.25),(0,.25)):
                edge=BOX(-11+dx,11+dx,4.11,4.19,b+dz,b+dz+.8)
                test(name+" tape coverage",(pod(edge,side)^strip).volume()/.08>1.5)

    axis = np.array([np.cos(np.deg2rad(cad.META["toe"])),np.sin(np.deg2rad(cad.META["toe"])),0])
    for d in np.arange(.5,25.1,.5):
        clear(f"board at {d}",boards["board_main"].translate(axis*d),frame)
        clear(f"lid at {d}",lid.translate(axis*d),frame)
        clear(f"lid vs electronics at {d}",lid.translate(axis*d),boards["board_main"])
    usb = BOX(H["usb_x"]-3.5,H["usb_x"]+3.5,H["by1"]+.8,H["by1"]+25,H["zc"]-5.25,H["zc"]+5.25)
    clear("USB overmould",move(toe(usb)),frame+lid)
    ball=P.Manifold.sphere(.65,20)
    for name, pts in wires(model).items():
        for i,(p,q) in enumerate(zip(pts,pts[1:])):
            gauge=cad.HULL([ball.translate(p),ball.translate(q)])
            clear(f"{name} wire {i} {p} to {q}",gauge,frame+lid)
        print(name, "sampled wire path",round(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(),1),"mm plus end bends")
    if errors:
        raise ValueError(f"{len(errors)} failures of {count}\n"+"\n".join(errors[:20]))
    print("PASS:",count,"nominal geometry checks.")


def verify_kit(kit=KIT, files=FILES):
    with ZipFile(kit) as archive:
        assert sorted(archive.namelist())==sorted(files)
        for name,path in files.items():
            assert archive.read(name)==path.read_bytes(), name
    print("PASS: archived files match sources.")


if __name__=="__main__":
    checks()
    if "--pack" in sys.argv:
        with ZipFile(KIT,"w",compression=ZIP_DEFLATED,compresslevel=9) as kit:
            for name,path in FILES.items():
                kit.write(path,name)
    verify_kit()
