"""Generate a paper fit check from the same reloaded STL meshes as the viewer."""
import prototype_v27 as cad
from prototype_v27 import BOX, OUT, base


def outline(mesh, side=False):
    # In side view XY of the rotated solid is -Z,Y. Swap for the paper view.
    if side:
        mesh = mesh.rotate((0,-90,0))
    paths = []
    for ring in mesh.project().simplify(.035).to_polygons():
        if side:
            ring = ring[:,::-1]
        paths.append("M"+" ".join(f"{x:.2f},{y:.2f}" for x,y in ring)+"Z")
    return " ".join(paths)


def build(cad=cad, revision="2.7"):
    body,lid = cad.load()
    old = base.load()[0]
    left = body.trim_by_plane((1,0,0),0)
    rear = old ^ BOX(40,80,107,160,-25,22)
    template = (cad.HERE/"viewer_v27/fit.html.in").read_text()
    for token,mesh,side in [("SIDE",left,True),("COVER",lid,True),("OLD",rear,True),
                            ("PLAN",body,False),("CASE",lid,False)]:
        template = template.replace("@"+token+"@",outline(mesh,side))
    (cad.OUT/"Fit-check.html").write_text(template.replace("v2.7", "v"+revision))


if __name__=="__main__":
    build()
