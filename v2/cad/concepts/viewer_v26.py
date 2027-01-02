"""Offline v2.6 inspection view. Display meshes use the reloaded print STLs."""
import base64
import gzip
import json
import sys
from pathlib import Path

import trimesh

import viewer_v23 as view
import prototype_v26 as base
from viewer_v23 import add, screw
from prototype_v26 import HERE, P, H, Y0, BOX, PODS, FRAME, EXTRA, move, toe
from prototype_v22 import components

DEST = HERE / "viewer_v26"


def assembly(model=base):
    frame, lid = model.load()
    models = model.boards()

    def pod(part, side):
        return base.pod(part,side,model.POD_OFFSET)

    add("body", frame, "frame", tol=.009)
    add("bridge", frame ^ BOX(-24,24,-4,11,-12,22), "frame", tol=.007)
    add("shoulder", frame ^ move(BOX(-67.5,-48.5,-1,45,-1,22),-1), "frame", tol=.007)
    add("tray", frame ^ move(BOX(52.5,68.5,10,117,-10,21)), "frame", tol=.01)
    add("lid", lid, "lid", (65,0,0))
    add("lower", frame ^ BOX(-74,74,-5,20,-23,-10.5), "frame",tol=.008)
    for y,z,direction in [(Y0+5,H["zlo"]+3.6,1),(H["by1"]+2.5,H["zc"]-9.7,-1),(H["by1"]+2.5,H["zc"]+9.5,-1)]:
        x = H["xi"]+(P.H_THIN if direction>0 else 0)
        bolt = screw(8).rotate((0,direction*90,0)).translate((x,y,z))
        add("lidFix",move(toe(bolt)),"metal",(82 if direction>0 else -13,0,0))
    for side,group in PODS:
        b = (P.MIC if side>0 else P.SPK)["board"]
        blank = BOX(-11,11,P.BYC-3.5,P.BYC+3.5,b,b+.8)
        packages = models["board_"+group] - pod(blank,side)
        if side>0:
            for x in (-7.5,7.5):
                blank -= P.cyl("z",b-.1,b+.9,.25,x,P.BYC+1.95)
        pcb=pod(blank,side)
        travel=(0,12,-6)
        add(group,pcb,"pcb",travel)
        add(group,packages,"sensor",travel)
        add(group+"Plug",models["plug_"+group],"plug",travel)
        for end in (-1,1):
            add(group+"Tape",base.tape(side,end,model.POD_OFFSET),"tape",(0,23,-11))
        add(group+"Shell", frame ^ pod(BOX(-16,16,-6,8,-25,-12),side),"frame",tol=.007)
        if side>0:
            cut = pod(BOX(7.48,7.52,-6,7,-23,-14),side)
            add("portCut",frame^cut,"frame",tol=.002)
            add("portBoard",pcb^cut,"pcb",(0,4,0))
            add("portMic",packages^cut,"sensor",(0,4,2))
    main = components()["board_main"]
    carrier = BOX(H["mb0"],H["mb1"],H["by0"],H["by1"],H["bz0"],H["bz1"])
    teensy = BOX(H["t0"],H["t0"]+1.6,H["ty0"],H["by1"],H["zc"]-8.89,H["zc"]+8.89)
    usb = main ^ BOX(H["t0"]+1.6,90,0,140,-30,30)
    add("carrier",move(toe(carrier)),"pcb",(26,0,0))
    add("teensy",move(toe(teensy)),"teensy",(43,0,0))
    add("teensy",move(toe(usb)),"metal",(43,0,0))
    for lo,hi,mat in [(50,H["mb0"],"gold"),(H["mb1"],H["t0"],"chip")]:
        add("carrier",move(toe(main ^ BOX(lo,hi,0,140,-30,30))),mat,(26,0,0))
    return frame


def inside_gap(frame, distance):
    y = frame.bounding_box()[1] + distance
    arms = frame.rotate((90,0,0)).slice(y).decompose()
    return min(a.bounds()[0] for a in arms if a.bounds()[0] > 0) - max(
        a.bounds()[2] for a in arms if a.bounds()[2] < 0)


def publish(frame, model, dest, revision, fields, inline_focus=None, renderer_source=None):
    src = (DEST/"inspector.html.in").read_text()
    src = src.replace("sonar26","sonar"+revision.replace(".","")).replace("s26","s"+revision.replace(".",""))
    src = src.replace("@REVISION@",revision)
    fields = dict(dict(BRIDGE_AREA="51.8", SLOT_PLAY="0.25", PIN_SPACE="2.1", HEIGHT="43.45"), **fields)
    for token, value in fields.items():
        src = src.replace("@"+token+"@",value)
    mesh = trimesh.load(model.FRAME)
    src = src.replace("@DEPTH@",f"{mesh.extents[1]:.1f}")
    src = src.replace("@VOLUME@", f"{mesh.volume/1000:.2f}")
    src = src.replace("@WIDTH@", f"{mesh.extents[0]:.0f}").replace("@EXTRA@", f"{2*EXTRA:g}")
    src = src.replace("@CENTRE@", f"{P.XM+model.POD_OFFSET:g}")
    for distance in (60,100):
        src = src.replace(f"@GAP{distance}@", f"{inside_gap(frame,distance):.1f}")
    renderer = renderer_source or dest/"render.js"
    if not renderer.is_file():
        renderer = view.DEST/"render.js"
    fragment = (src.replace("@RENDER@",renderer.read_text())
                   .replace("@MESHES@",json.dumps(view.objects,separators=(",",":")))
                   .replace("@DATA@",base64.b64encode(gzip.compress(view.blob,mtime=0)).decode()))
    shell = (view.DEST/"shell.html").read_text().replace("v2.3","v"+revision)
    shell = shell.replace("--blue:", "--viz-series-1:var(--green);--viz-series-2:var(--orange);--blue:")
    dest.mkdir(exist_ok=True)
    (dest/"index.html").write_text(shell.replace("@VIEW@",fragment))
    print(len(view.objects),"meshes,",len(fragment.encode()),"bytes")
    if "--inline" in sys.argv:
        fragment = fragment.replace("$('.details p').textContent=caption","$('.details p').textContent=''")
        if inline_focus:
            fragment = fragment.replace('restore(window.openai?.widgetState)',
                                        f"focus.value='{inline_focus}';aim({fields['CAMERA']});restore(window.openai?.widgetState)")
        assert len(fragment.encode())<1000000
        Path(sys.argv[sys.argv.index("--inline")+1]).write_text(fragment)


if __name__=="__main__":
    publish(assembly(), base, DEST, "2.6", dict(
        OPTIONS="", COLOURS="", CAMERAS="", NOTES="", GROUPS="", LABELS="",
        INTRO="One-piece frame", COVER="Six slots vent the enclosure.",
        SUMMARY="Open underside shows both boards from below. The frame, arms and circuit tray stay together in the exploded view.",
        ARM="4 mm behind joint", AZ="30", EL="22", CAMERA="'iso'"))
