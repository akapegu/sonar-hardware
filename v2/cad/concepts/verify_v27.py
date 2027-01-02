"""Check the actual v2.7 STLs in the same assembly coordinates as v2.6."""
from zipfile import ZipFile, ZIP_DEFLATED
import sys

import numpy as np

import prototype_v27 as cad
from prototype_v27 import HERE, FRAME, LID, OUT, BOX, H, Y0, P, base, right_arm
from verify_v26 import checks, verify_kit, wires

KIT = HERE.parent / "Sonar-v2.7-ear-fit.zip"
FILES = {FRAME.name: FRAME, LID.name: LID, "PRINT.md": OUT/"PRINT.md",
         "Sonar-v2.7.html": HERE/"viewer_v27/index.html",
         "Fit-check.html": OUT/"Fit-check.html"}


def compliance(body):
    # Geometric comparison only. Common modulus cancels for uniform solid
    # material. Unit lateral load at y=110 on an ideal straight cantilever.
    # Excludes the front, twisting, layer direction and human contact.
    arm = body.rotate((90,0,0))
    integral = 0
    for y in np.arange(23.5,110,1):
        sec, = [s for s in arm.slice(float(y)).decompose() if s.bounds()[2]<0]
        ring, = sec.to_polygons()
        x,z = (ring - ring.mean(axis=0)).T
        u,v = np.roll(x,1),np.roll(z,1)
        cross = u*z-x*v
        A = cross.sum()/2
        xc = ((x+u)*cross).sum()/(6*A)
        I = ((x*x+x*u+u*u)*cross).sum()/12-A*xc**2
        assert I>0
        integral += (110-y)**2/I
    return integral


def verify_inset(frame, wide):
    # Check the actual printed pockets, independently of the viewer.
    # Their ends, support lips and cutouts should be a rigid translation.
    reference = base.components()
    actual = cad.boards()
    assert abs(P.XM+cad.POD_OFFSET-43.5)<1e-6
    channels = wires(cad)
    ball = P.Manifold.sphere(.65,32)
    trim = cad.corner_trim()
    for side,name in base.PODS:
        # Up through the top of the tape, compare the entire pocket with
        # the untrimmed original. Only the upper outside wall tapers away.
        for height in (-17.55,-15.45):
            zone = BOX(*P.outer(side,28.,55.25),-10,16,-28,height)
            expected = wide.translate((-5*side,0,0)) ^ zone
            if height > -17.55:
                expected -= trim
            printed = frame ^ zone
            delta = (printed-expected).volume()+(expected-printed).volume()
            assert delta<.01, (name, height, "pocket difference in mm³", delta)
        # Clear the former square projection and retain a solid core across
        # the bend. These probes are in assembly coordinates.
        lip = BOX(*P.outer(side,58.7,59.2),10.75,12.0,-16.05,-15.45)
        core = BOX(*P.outer(side,56.0,57.6),5.4,8.2,-17.2,-14.7)
        assert (lip^frame).is_empty(), (name, "rear ledge")
        assert (core-frame).is_empty(), (name, "corner core")
        for prefix in ("board_", "plug_"):
            key = prefix+name
            assert np.allclose(actual[key].bounding_box(),reference[key].bounding_box(),atol=1e-5,rtol=0)
        # Join the cable envelope modelled with the JST plug to the first
        # station of the long wire gauge through the revised corner.
        z = P.Z1-.6 if side==1 else P.SPK["board"]+.8+P.SLOT_C+.7
        start = P.pod_tf(side) @ [side*9.35,P.YBACK-P.GROOVE_W/2,z,1]
        path = [start,(side*52.26,10.23,-15.75),(side*52.30,9.56,-15.05),
                (side*52.60,8.23,-14.24),(side*52.89,7.36,-13.69),
                (side*53.66,7.44,-12.95),channels[name][0]]
        for p,q in zip(path,path[1:]):
            gauge = cad.HULL([ball.translate(p),ball.translate(q)])
            assert abs((gauge^frame).volume())<.0001, (name,p,q)
        print(name,"matches v2.5 position, ramp",round(np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),1),"mm")


def verify_fit():
    checks(cad,lid_genus=28,gap_points=(30,60,100,110))
    frame, lid = cad.load()
    old, plain = base.load()
    verify_inset(frame,old)
    # Only the lower rim changes. Keep the whole brow and both shoulders.
    region = BOX(-90,90,-10,25,cad.SPLIT_Z+.05,30)
    assert ((old-frame)^region).volume()+((frame-old)^region).volume()<.01
    assert (lid-plain).volume()<.01
    assert abs((frame^plain).volume())<.001
    # Preserve the skin wall and the ledges that press on the board.
    protected = [BOX(61,65,12,101,-9,21),BOX(61,76,14.8,20.6,-7.2,-1.1),
                 BOX(61,83,94,101,-8,20),BOX(61,83,12,101,16,20)]
    for region in protected:
        assert ((plain-lid)^base.move(base.toe(region))).volume()<.01
    assert (plain.volume()-lid.volume())>980
    # A 50 x 10 mm strip seats against the outside face on the right.
    face = -H["xi"]-3.36
    assert (right_arm(BOX(face-4,face-.01,40,90,6.4,16.4))^frame).volume()<.001
    assert (right_arm(BOX(face+.01,face+.2,40,90,6.4,16.4))-frame).volume()<.001
    for side in (-1,1):
        for t in np.linspace(0,1,33):
            centre = cad.station(t)*[side,1,1]
            assert (P.Manifold.sphere(1.9,16).translate(centre)-frame).volume()<.0001
    # Compare ear ends separately so the bottom of the rims cannot confound Z.
    crop = BOX(-90,90,112,170,-30,30)
    b,a = [(m^crop).bounding_box() for m in (old,frame)]
    assert 12<b[4]-a[4]<13 and 9<b[2]-a[2]<10
    gap = 2*min(s.bounds()[0] for s in frame.slice(-18).decompose() if s.bounds()[0]>0 and s.bounds()[1]>115)
    assert 116<gap<118
    ratio = compliance(frame)/compliance(old)
    print("Tip gap at z=-18 mm",round(gap,2),"mm. Right-arm bending compliance ratio",round(ratio,3))
    assert .85<ratio<1.15
    halves,M = cad.balance([frame,lid])
    _,prior = cad.balance([old,plain])
    print("Solid PETG L/R grams",halves.round(2),"plastic lateral moment reduction",round(100*(1-M/prior),1),"%")
    assert M<.8*prior
    print("PASS: hook cores, gap, land, cover, flex comparison and balance.")


if __name__=="__main__":
    verify_fit()
    if "--pack" in sys.argv:
        with ZipFile(KIT,"w",compression=ZIP_DEFLATED,compresslevel=9) as kit:
            for name,path in FILES.items():
                kit.write(path,name)
    if "--geometry" not in sys.argv:
        verify_kit(KIT,FILES)
