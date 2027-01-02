"""Build the inspection model and actual-size paper guide from the released STLs."""
import numpy as np
import prototype_v28 as cad
from prototype_v28 import BOX, HERE
from viewer_v26 import assembly, publish, add
from fit_v27 import build as fit_sheet

DEST = HERE / "viewer_v28"


if __name__ == "__main__":
    frame = assembly(cad)
    older = cad.base.load()[0]
    prior = cad.previous.load()[0]
    # Retain the side-view comparison. The display offset only affects depth.
    window = BOX(44,71,101,160,-25,21)
    add("oldTip",(older ^ window).translate((-11,0,0)),"old",tol=.012)
    add("newTip",frame ^ window,"new",tol=.012)
    add("rightArm",frame ^ BOX(-75,-47,19,114,0,25),"frame",tol=.012)
    # Both sections share the same physical station and viewing scale.
    # Separate them in the image plane, with the cheek opening on the right.
    for shell, name, material, y in [(prior,"oldRail","old",-4.4),(frame,"newRail","new",4.4)]:
        section = shell ^ BOX(38.1,39,-4,8,13,24)
        add(name,section.translate((0,y,0)),material,tol=.003)

    fit_sheet(cad,"2.8")
    publish(frame, cad, DEST, "2.8", dict(
        INTRO="Reinforced frame",
        OPTIONS='<option value="channel">Compare wire grooves</option><option value="leftCurve">Mic corner</option><option value="rightCurve">Speaker corner</option><option value="tips">Compare ear bends</option><option value="balance">Right arm and balance</option>',
        COLOURS="""old:['var(--viz-series-2)','Previous'],new:['var(--viz-series-1)','v2.8'],""",
        CAMERAS="channel:[90,0],leftCurve:[44,8],rightCurve:[-44,8],tips:[90,0],balance:[-110,20],",
        GROUPS="channel:'oldRail newRail',leftCurve:'body lid lidFix mic micPlug micTape carrier teensy',rightCurve:'body speaker speakerPlug speakerTape',tips:'oldTip newTip',balance:'rightArm',",
        LABELS="channel:[['oldRail','v2.7'],['newRail','v2.8']],tips:[['newTip','v2.8'],['oldTip','v2.6']],",
        NOTES="""
channel:['Brow cross-section',[['From centre','39 mm'],['Left · v2.7',''],['Upper wall','0.80 mm'],['Lower wall','0.86 mm'],['Right · v2.8',''],['Upper wall','1.46 mm'],['Lower wall','1.46 mm'],['New channel','1.90 mm']],'Matching sections through the brow at the same scale. Wall heights are measured 4.35 mm behind the assembly origin.'],
leftCurve:['Mic corner',[['Slot centre','43.5 mm from bridge'],['Mic opening','18.9 mm'],['Slot height','1.26 mm'],['Board','22 × 7 mm']],'Both end shelves are deeper. The wire turns above the board without a thin dividing fin.'],
rightCurve:['Speaker corner',[['Slot centre','43.5 mm from bridge'],['Speaker opening','20.9 mm'],['Slot height','1.26 mm'],['Board','22 × 7 mm']],'The rounded channel turns up into the thicker rim. Secure the rear edges with tape and keep both speaker vents clear.'],
tips:['Ear bends',[['Compared with','v2.6'],['Rear reach','12.3 mm shorter'],['Lowest point','9.7 mm lower'],['Inward curve','2.5 mm extra'],['Gap near tips','116.7 mm']],'The bend matches v2.7. The earlier v2.6 profile is offset in depth for this side view.'],
balance:['Right arm',[['Flat area for a strip','50 × 10 mm'],['Added weight','None'],['Both parts','26.61 cm³'],['Added plastic','1.43 cm³']],'Electronics still load the left side. Check balance with the USB cable supported before adding weight.'],
""",
        COVER="Wider ribs hold the carrier with 2 mm between the seating faces.",
        SUMMARY="Choose Compare wire grooves for the matching v2.7 and v2.8 cross-sections. Tape guides are for assembly only.",
        BRIDGE_AREA="54.5", PIN_SPACE="1.97", HEIGHT="44.66", SLOT_PLAY="0.46",
        ARM="3.36 mm at flat", AZ="30", EL="22", CAMERA="['tips','channel'].includes(focus.value)?'side':'iso'"),
        renderer_source=HERE/"viewer_v27/render.js")
    alias = DEST/"inspector.html"
    if not alias.exists() and not alias.is_symlink():
        alias.symlink_to("index.html")
