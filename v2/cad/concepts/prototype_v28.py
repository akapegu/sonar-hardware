"""MJF revision of the rounded Sonar frame, in mm in assembly coordinates."""
import numpy as np
from manifold3d import Mesh64, Manifold
import prototype_v27 as previous
from prototype_v27 import (base, H, P, BOX, HULL, HERE, Y0, ZH, move, toe,
                           POD_OFFSET, boards, lateral, station, balance)
from prototype_v26 import smooth

OUT = HERE / 'print_v28'
FRAME, LID = OUT/base.FRAME.name, OUT/base.LID.name


def rail_path():
    # X,Z centres along one half of the frame. Keep the old harness path,
    # but smooth the junctions before building parallel sides on both edges.
    control = [(0,13.0),(4,13.32),(8,13.67),(10,13.90),(12,14.16),
               (13,14.4),(14,14.68),(15,15.25),(16,15.8),(17,16.29),
               (20,17.48),(23,18.30),(26,18.87),(29,19.25),(32,19.49),
               (35,19.59),(38,19.56),(41,19.43),(44,19.18),(47,18.78),
               (50,18.08),(52,17.42),(54,16.38),(55,15.73),(56,14.91),
               (57,13.89),(58,12.62),(58.56,12),(58.92,11),(59.24,10),
               (59.45,9),(59.57,8),(59.59,7),(59.59,4),(59.58,2),
               (59.48,0),(59.24,-2),(58.85,-4),(58.27,-6),(57.44,-8),
               (56.30,-10)]
    path=np.array([(lateral(x,z),base.brow(z)) for x,z in control])
    path=np.vstack((path,[[55.22,-12],[53.66,-12.95],[52.60,-14.10],[51.84,-15.97]]))
    path=np.vstack((path[:0:-1]*[-1,1],path))
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    u=np.linspace(1.30,d[-1]-1.30,365)
    def filtered(a):
        dt=np.linspace(-3,3,41)
        return np.average(np.interp(u[:,None]+dt[None,:],d,a),axis=1,weights=np.exp(-.5*(dt/1.08)**2))
    x,z=map(filtered,path.T)
    ax,az=np.gradient(x),np.gradient(z)
    return x,z,-az/np.hypot(ax,az),ax/np.hypot(ax,az)


def loft(rings):
    # One closed mesh, with corresponding vertices along each section.
    n,k,_=rings.shape
    vertices=np.vstack((rings.reshape((-1,3)),rings[[0,-1]].mean(axis=1)))
    i=np.arange((n-1)*k)
    j=i+1-((i+1)%k==0)*k
    tris=np.vstack([np.c_[i,j,j+k],np.c_[i,j+k,i+k],
                    np.c_[j[:k],i[:k],np.full(k,n*k)],
                    np.c_[i[-k:]+k,j[-k:]+k,np.full(k,n*k+1)]])
    m=Manifold(Mesh64(vertices,tris.astype(np.uint64)))
    if m.volume()<0:
        m=Manifold(Mesh64(vertices,tris[:,::-1].astype(np.uint64)))
    assert m.volume()>0 and m.genus()==0
    return m


def rails():
    x,z,nx,nz=rail_path()
    # Rear-facing channel. Leave extra cross-section around the six-wire
    # side. Taper back into the wider, already flared channel at each bend.
    half=.95+.18*(x>0)*smooth((9-z)/5)
    taper=smooth((-z-4.2)/5.3)
    low=smooth((-z-10)/4)
    # The old diagonal stretch increases the channel width at the bend.
    # Ease the remaining extra width back out where the pod already supports it.
    swell=.65*taper*(1-low)
    depth=2.80-.18*(half>.99)
    def sweep(cutter):
        w=half+swell+(.23*taper if cutter else 1.46+.27*taper)
        front=depth+.63*taper+.72*low if cutter else .08+1.14*taper+1.16*low
        rear=6.10+2.9*taper if cutter else 5.56+.40*taper+.42*low
        pts=[]
        for a,b,r,angle in [(1,front,.30 if cutter else 1.27,-90),
                             (1,rear,.1 if cutter else .34,0),
                             (-1,rear,.1 if cutter else .34,90),
                             (-1,front,.30 if cutter else 1.27,180)]:
            for theta in np.deg2rad(np.linspace(angle,angle+90,5 if r<.5 else 9)):
                u=a*(w-r)+r*np.cos(theta)
                v=b+r*((1 if angle in (-90,180) else -1)+np.sin(theta))
                xx=x+u*nx
                yy=v+P.wrap(np.maximum(abs(xx)-5,0))
                if not cutter:
                    yy+=1.19*taper*smooth((59-abs(xx))/5)*smooth((v-4.0)/2.05)
                pts.append(np.column_stack((xx,yy,z+u*nz)))
        return loft(np.stack(pts,axis=1))
    main=sweep(False)
    groove=sweep(True)
    # No wire runs between the two tray entries. Close the redundant blind
    # branch there, leaving a full-height web behind the left shoulder.
    groove-=BOX(58,71,0,16,5.41,12.36)
    return main,groove


def brow(f):
    rail,groove=rails()
    # The v2.5 brow and bridge cuts crossed at a knife edge. Backfill the
    # old descending branch within the bridge before routing one new path.
    web=P.S.prism(P.CrossSection([np.array([[8,9.8],[10.6,9.8],[13,12.15],
                                               [14,13.18],[14,15],[8,15]])]),2.6,5.5)
    return (f+web+web.mirror((1,0,0))+rail)-groove


def pod(part,side):
    return base.pod(part,side,0)


def pockets(f):
    # Move the outer underside only. Keep the board seats, front face and
    # tape lands fixed. Deepen the mic end shelves by about half a mm.
    # A shallow tangent roundover removes fine corrugations in the old
    # lower fillet. Follow the wrap across the full front of each pocket.
    x=np.linspace(28,56,65)
    depth=P.wrap(x)-.797-.4*(1-smooth((x-28)/3))
    def section(z,d):
        return np.column_stack((x,depth+d,np.full_like(x,z)))
    profiles=[section(-20.23-t,.34*t*t) for t in np.linspace(0,1.4,25)]
    tool=loft(np.stack(profiles+[section(-21.63,-3),section(-20.23,-3)],axis=1))
    f-=tool+tool.mirror((1,0,0))
    seam=-20.611
    upper,lower=f.split_by_plane((0,0,1),seam)
    # The ear tips extend down past this plane as well. Only adjust the
    # solid below the microphone pocket, never the hook geometry.
    pieces=[]
    for slab in lower.decompose():
        x,y,*_=slab.bounding_box()
        if x>0 and y<12:
            slab=slab.scale((1,1,1.53)).translate((0,0,-.53*seam))
        pieces.append(slab)
    f=P.U([upper,*pieces])
    # Remove the thin unsupported fin between the top of the populated
    # microphone board and the wire. Leave a full-depth front rib instead.
    f-=pod(BOX(4.78,9.82,2.21,8,-17.72,-14.31),1)
    # Let the lead turn toward the brow without leaving a pointed tooth
    # where the sloping ramp meets the roof above either board.
    f-=pod(BOX(7.02,9.82,1.45,8,-17.72,-14.31),1)
    f-=pod(BOX(-10.48,-7.04,1.43,8,-17.37,-14.32),-1)
    # A rounded bridge over the JST sits below the lens opening.
    f+=pod(P.rbox(-7.01,6.33,-2.82,3.57,-16.24,-14.83,.53),1)
    f-=pod(BOX(-5.10,6.6,2.21,4.4,-17.55,-14.2),1)
    # A fillet under the outside corner bridges the front stop to the
    # thicker shelf. Machine the board clearance through it as one slot.
    f+=pod(P.rbox(10.02,12.48,-4.62,1.85,-21.95,-18.82,1.05),1)
    for side in (1,-1):
        b=(P.MIC if side>0 else P.SPK)['board']
        # Increase clearance at the ends of the slot for powder removal.
        f-=pod(BOX(-11.28,11.28,P.BYC-P.BH-.02,9,b-.01,b+1.25),side)
        # The old underside cut grazed the pod fillet. Finish the
        # knife edge back to a flat foot with radiused returns at each end.
        top=-21.825 if side>0 else -21.285
        foot=P.rbox(-9.72,9.72,-5.4,-1.4,-25,top,.85)
        f-=pod(foot,side)
    return f


def tray(f):
    xi=H['xi']
    # Recess the wire entries through the thin part of the front fillet.
    # Anchor their remaining ends into a thicker vertical plate.
    wall=BOX(xi+.03,xi+1.42,Y0+2.23,Y0+12.8,-4.65,16.95)
    for za,zb in ((H['zc']-7.9,H['zc']-.5),(H['zc']+6.3,H['zc']+11.7)):
        cut=BOX(xi-1,xi+2.5,Y0-.05,Y0+2.25,za-.015,zb+.015)
        f-=move(toe(cut))
    f-=move(toe(BOX(xi-1,xi+4.93,Y0-.04,Y0+2.29,12.09,16.01)))
    wall+=BOX(xi+3.54,xi+4.9,Y0+.002,Y0+2.86,4.54,7.4)
    # Square off the top of the front wire window inside the large
    # external fillet. Both cable openings stay accessible with the lid off.
    f-=move(toe(BOX(xi-.03,xi+5.02,Y0-.03,Y0+1.11,15.86,19)))
    wall+=BOX(xi+.04,xi+4.9,Y0+1.06,Y0+3.02,15.96,17.87)
    wall+=BOX(xi+.12,xi+1.33,Y0+11.5,H["by1"]-.03,-5.29,16.94)
    # Stiffen the return at the USB end between the two countersinks.
    wall+=BOX(xi+.12,xi+1.39,H['by1']-.06,Y0+84.91,-1.61,13.04)
    wall+=BOX(xi+1.34,xi+4.90,Y0+85.47,Y0+86.58,-1.61,13.04)
    # Extend wall and widen the edge rails, keeping 1.97 mm below the carrier.
    y0,y1=H['by0'],H['by1']
    for sign in (-1,1):
        def layer(a,b,xa,xb,ya,yb):
            za,zb=sorted([H['zc']+a*sign,H['zc']+b*sign])
            return BOX(xi+xa,xi+xb,ya,yb,za,zb)
        wall+=layer(8.76,10.04,.85,3.29,y0+.01,y1-.01)
        for y in (y0+6,y1-10):
            wall+=layer(10.27,11.62,.85,4.29,y+.01,y+3.99)
        wall+=layer(11.54,12.94,1.23,4.90,Y0+3,y1+.45)
        # Thicken the outside of the rear fastener bosses. The flat on
        # the board side leaves 0.32 mm to the end of the carrier.
        y=y1+2.5
        z=H['zc']+(-9.7 if sign<0 else 9.5)
        post=P.cyl("x",xi+1.15,xi+4.8999,2.45,y,z)
        post+=layer(9.62,11.93,1.16,4.8999,y1+.32,y+2.42)
        post^=BOX(xi,xi+5,y1+.32,y+2.46,-8,20)
        post+=layer(8.76,11.58,1.2,2.85,y1-.46,y1+.64)
        wall+=post-P.cyl("x",xi,xi+5,1.151,y,z)
    return f+move(toe(wall))


def frame():
    return tray(pockets(brow(previous.frame()))).with_precision(5e-7).remove_degenerates().simplify(.001)


def lid():
    # The board gap is set by the two ledges on the cover. Rebuild these
    # 0.2 mm farther out and thicken them away from the component envelope.
    cover=previous.lid()
    x,y0,y1=H['split'],H['by0']+9,H['by1']-1
    for sign in (-1,1):
        def rib(a,b,u,v):
            za,zb=sorted([H['zc']+a*sign,H['zc']+b*sign])
            return BOX(x+u,x+v,y0,y1,za,zb)
        cover-=rib(8.99,11.69,.18,.40)
        cover+=rib(9,11.86,.4,1.7)
    # Continue the leading wall across the two unused 0.2 mm recesses.
    # Cut one uninterrupted central relief for the solid arm shoulder.
    section=cover.rotate((0,90,0)).slice(-x-1.34)
    patch=section.extrude(1.08).rotate((0,-90,0)).translate((x+1.08,0,0))
    cover+=patch ^ BOX(x-.1,x+1.2,Y0-.1,Y0+1.52,-2.20,19)
    cover-=BOX(x-.1,x+.83,Y0-.1,Y0+1.65,5.65,12.26)
    # Brace the front countersink without reducing the head or pilot.
    y,z=Y0+5,H['zlo']+3.6
    out=H['xi']+P.H_THIN
    boss=P.cyl("x",x,out-1.13,2.53,y,z)
    boss+=BOX(x,out-1.17,y-2.44,y+2.44,z-2.51,z)
    cover+=boss-P.cyl("x",x-.05,out,1.15,y,z)
    return cover.with_precision(5e-7).remove_degenerates()


def load():
    return base.load(OUT)


if __name__=='__main__':
    body=frame()
    cover=lid()
    print('built',body.status(),body.volume(),body.genus(),body.bounding_box(),body.num_tri(),cover.genus())
    base.save(body,OUT,cover)
    f,l=load()
    print('reloaded', f.status(),f.genus(),f.volume(),l.genus(),l.volume(), 'interference', (f^l).volume())
    for name,m in boards().items():
        print(name, (f^m).volume(), (l^m).volume())
