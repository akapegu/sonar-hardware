"""Reuse the offline rig inspector and add an aligned side-by-side tip overlay."""
import prototype_v27 as cad
from prototype_v26 import BOX, HERE
from viewer_v26 import assembly, publish, add

DEST = HERE / "viewer_v27"


if __name__ == "__main__":
    frame = assembly(cad)
    previous = cad.base.load()[0]
    # The comparison is a side projection. Place the old model farther
    # from the camera to avoid z-fighting. No Y or Z offset.
    window = BOX(44,71,101,160,-25,21)
    add("oldTip",(previous ^ window).translate((-11,0,0)),"old",tol=.012)
    add("newTip",frame ^ window,"new",tol=.012)
    add("rightArm",frame ^ BOX(-75,-47,19,114,0,25),"frame",tol=.012)
    publish(frame, cad, DEST, "2.7", dict(
        INTRO="Rounded lower rims",
        OPTIONS='<option value="leftCurve">Mic corner</option><option value="rightCurve">Speaker corner</option><option value="tips">Compare ear bends</option><option value="balance">Right arm and balance</option>',
        COLOURS="""old:['var(--viz-series-2)','v2.6 · longer tip'],new:['var(--viz-series-1)','v2.7 · deeper bend'],""",
        CAMERAS="leftCurve:[44,8],rightCurve:[-44,8],tips:[58,22],balance:[-110,20],",
        GROUPS="leftCurve:'body lid lidFix mic micPlug micTape carrier teensy',rightCurve:'body speaker speakerPlug speakerTape',tips:'oldTip newTip',balance:'rightArm',",
        LABELS="tips:[['newTip','v2.7'],['oldTip','v2.6']],",
        NOTES="""
leftCurve:['Mic corner',[['Slot centre','43.5 mm from bridge'],['Mic opening','18.9 mm'],['Board','22 × 7 mm']],'The new rounded edge blends into the left arm. The slot and flat tape lands stay in place.'],
rightCurve:['Speaker corner',[['Slot centre','43.5 mm from bridge'],['Speaker opening','20.9 mm'],['Board','22 × 7 mm']],'The rear wall curves into the right rim above the support shelf. The wire groove remains open.'],
tips:['Ear bends',[['Rear reach','12.3 mm shorter'],['Lowest point','9.7 mm lower'],['Extra inward curve','2.5 mm per side'],['Gap near tips','116.7 mm']],'Left side aligns both profiles. The old arm sits 11 mm farther from the camera for this comparison only. Both new tips curve in equally.'],
balance:['Right arm',[['Flat area for a strip','50 × 10 mm'],['Added weight','None'],['Plastic only','Solid PETG'],['Left half','19.8 g'],['Right half','12.2 g'],['Difference','7.6 g']],'The flat outer face accepts a removable strip if needed. The assembled balance also depends on the electronics, tape and screws.'],
""",
        COVER="The new slots reduce lid volume by 17%.",
        SUMMARY="Select Mic corner or Speaker corner to inspect each curve. Both slots keep their v2.5 spacing.",
        ARM="3.36 mm at flat", AZ="53", EL="19", CAMERA="focus.value==='tips'?'side':'iso'"), inline_focus="leftCurve")
    alias = DEST/"inspector.html"
    if not alias.exists() and not alias.is_symlink():
        alias.symlink_to("index.html")
