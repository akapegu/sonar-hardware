"""Validate the released meshes and package those exact files, in mm."""
import sys
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import trimesh

import prototype_v28 as cad
from prototype_v28 import P, BOX, H, Y0, move, toe, pod, OUT, HERE, FRAME, LID
from verify_v26 import checks, verify_kit, wires

SHOP = HERE.parent / 'Sonar-v2.8-print-shop.zip'
FULL = HERE.parent / 'Sonar-v2.8-reinforced.zip'
# Use revision-specific names in the order so that cached uploads cannot
# be confused with v2.7. The local STL names follow the build convention.
PRINT_FILES = {'1_unibody_v28.stl': FRAME, '2_housing_lid_v28.stl': LID,
               'Shop-notes.txt': OUT / 'Shop-notes.txt'}
FILES = {**PRINT_FILES, 'PRINT.md': OUT / 'PRINT.md',
         'Sonar-v2.8.html': HERE / 'viewer_v28/index.html',
         'Fit-check.html': OUT / 'Fit-check.html'}


def loc(obj):
    return move(toe(obj))


def clear(part, solid):
    overlap = abs((part ^ solid).volume())
    assert overlap < .0001, (part.bounding_box(), overlap)


def case_checks(frame, lid, board):
    combined = frame + lid
    x, split = H['xi'], H['split']
    # Test shank, pilot, driver and countersink alignment independently.
    for y, z, direction in [(Y0+5, H['zlo']+3.6, -1),
                            (H['by1']+2.5, H['zc']-9.7, 1),
                            (H['by1']+2.5, H['zc']+9.5, 1)]:
        a = x if direction == 1 else x+P.H_THIN
        b = a+direction*8

        def gauge(start, end, radius):
            return loc(P.cyl('x', min(start,end), max(start,end), radius, y, z))

        clear(gauge(a-direction, split-.005*direction, 1.14), combined)
        clear(gauge(split+.005*direction, b+direction*.2, .84), combined)
        clear(gauge(a, b, 1), board)
        clear(gauge(a-direction*20, a-direction*.02, 2.05), combined)
        head = P.Manifold.cylinder(1.08, 1.98, .99, 40)
        clear(loc(head.rotate((0,90*direction,0)).translate((a,y,z))), combined)
        ring = gauge(split+direction*.03,b,1.89)-gauge(split,b+.1*direction,.89)
        assert (ring-combined).volume() < .0001

    # A 1.90 mm carrier gauge plus 1.94 mm solder tails on either row.
    clear(loc(BOX(H['mb0']+.01,H['mb1']+.31,H['by0']-.13,H['by1']+.13,
                  H['bz0']-.14,H['bz1']+.14)), combined)
    for z in (H['bz0']+2.38,H['bz0']+17.62):
        clear(loc(BOX(H['mb0']-1.94,H['mb0']-.01,H['ty0']+.16,
                      H['by1']-.16,z-1.1,z+1.1)), combined)
    clear(loc(BOX(H['t0']+1.6,H['t0']+4.1,H['ty0']+.4,H['by1']-.4,
                  H['zc']-8.35,H['zc']+8.35)), combined)


def route(points, radius=.77):
    bead = P.Manifold.sphere(radius, 28)
    return P.U(cad.HULL([bead.translate(a),bead.translate(b)])
               for a,b in zip(points,points[1:]))


def wiring(frame, lid, parts):
    # Example route from the slot on the rim, through both tray openings,
    # to the two headers. Neither service loops nor cable stiffness modeled.
    tails = {
        'mic': [(60.544,15.756,3),(62.3,17.1,2.9),(64.4,18.5,3.1),
                (65.15,19.45,4.6),(65.15,20.35,8.9),(64.93,21.65,10.2),
                (64.35,23.5,10.53),(H['mb1']+1.45,H['by1']-67.5,H['bz0']+14.7)],
        'speaker': [(60.785,15.95,14),(61.35,18.3,14),(61.33,21.75,13.8),
                    (61.1,23.54,12.35),(61.1,24.21,10),(61.1,24.4,2.1),
                    (61.7,24.4,.86),(63.25,24.4,.83),(64.35,25.35,.83),
                    (H['mb1']+1.45,H['by1']-67.5,H['bz0']+5)]}
    paths = []
    for side,name in cad.base.PODS:
        z = P.Z1-.6 if side==1 else P.SPK['board']+.8+P.SLOT_C+.7
        start = P.pod_tf(side) @ [side*9.35,P.YBACK-P.GROOVE_W/2,z,1]
        run = [start,(side*52.26,10.23,-15.75),(side*52.30,9.56,-15.05),
               (side*52.60,8.23,-14.24),(side*52.89,7.36,-13.69),
               (side*53.66,7.44,-12.95),*wires(cad)[name]]
        # Test the segments directly, avoiding a mesh union at each turn.
        for a,b in zip(run,run[1:]):
            clear(route([a,b]),frame)
            clear(route([a,b]),lid)
        tail = route(tails[name])
        clear(loc(tail),frame+lid)
        clear(loc(tail ^ BOX(55,75,0,24.78,-10,30)),parts['board_main'])
        paths.append(tail)
    clear(*paths)


def check_revision():
    checks(cad,lid_genus=28,gap_points=(30,60,100,110))
    frame,lid = cad.load()
    old,old_lid = cad.previous.load()
    parts = cad.boards()
    # Old cover remains usable with standard thickness boards.
    clear(frame,old_lid)
    case_checks(frame,lid,parts['board_main'])
    wiring(frame,lid,parts)

    for side,name in cad.base.PODS:
        b = (P.MIC if side>0 else P.SPK)['board']
        # The pocket still accepts a slightly oversize rectangular blank.
        clear(pod(BOX(-11.2,11.2,P.BYC-3.65,P.BYC+3.65,b+.025,b+1.175),side),frame)
        tf = P.pod_tf(side)[:,:3]
        obj = parts['board_'+name]+parts['plug_'+name]
        for dx in (-.279,0,.279):
            for dz in (-.009,.21,.448):
                for dy in np.linspace(0,11,23):
                    clear(obj.translate(tf @ [dx,dy,dz]),frame)
        for t in np.linspace(0,1,33):
            centre = cad.station(t)*[side,1,1]
            assert (P.Manifold.sphere(1.9,16).translate(centre)-frame).volume()<.0001

    # Compare the walls on the same section shown in the inspector.
    for solid in (old,frame):
        heights = [h.position[2] for h in solid.ray_cast((39,4.35,13),(39,4.35,25))]
        assert len(heights)==4
        walls = np.diff(heights)
        print('At x=39, y=4.35, lower wall / channel / upper wall', walls.round(3))
        if solid is frame:
            assert min(walls[0],walls[2])>1.44 and walls[1]>1.88
    for x in (-10.7,10.65):
        shelf = pod(BOX(x-.025,x+.025,-1,2,-21.95,-20.60),1)
        assert (shelf-frame).volume()<.0001
    print('PASS: 414 additional insertion poses, rails, arm cores, wire bends, lid and screw gauges.')


def scan(solid, density=32):
    # Sample inward surface normals. Reject glancing exits at adjacent
    # faces. This measures opposite walls, not local stress or vendor DFM.
    m = P.to_tm(solid)
    p,ids = trimesh.sample.sample_surface(m,int(m.area*density),seed=382)
    n = m.face_normals[ids]
    counts = np.zeros(4,dtype=int)
    for a,b,normal in zip(p-.00004*n,p-1.25*n,n):
        h = solid.ray_cast(a,b)
        if h and np.dot(h[0].normal,normal)<-.48:
            d = h[0].distance*(1.25-.00004)+.00004
            counts += np.less(d,[.5,.8,1,1.19])
    print(len(p),'samples, estimated mm² below 0.5 / 0.8 / 1 / 1.19 mm',counts/density)
    return counts/density


if __name__=='__main__':
    check_revision()
    if '--walls' in sys.argv:
        before = scan(cad.previous.load()[0])
        new,lid = cad.load()
        after = scan(new)
        assert after[2] < .01*before[2]
        print('Lid')
        scan(lid)
    if '--pack' in sys.argv:
        for target,files in ((SHOP,PRINT_FILES),(FULL,FILES)):
            with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=9) as kit:
                for name,path in files.items():
                    kit.write(path,name)
            verify_kit(target,files)
