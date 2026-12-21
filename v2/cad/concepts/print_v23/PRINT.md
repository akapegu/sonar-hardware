# Sonar v2.3  |  Full frame

Open **Sonar-v2.3.html** from the ZIP in a modern browser. The viewer works offline. Drag to rotate, scroll or pinch to zoom, and use Shift-drag to pan. The Inspect menu isolates assemblies and individual parts. Choose Mic cross-section to compare the three opening shapes with the same board position. The original profiles are aligned to the new board for comparison. Only the v2.3 front is included for printing.

## Geometry

Both lower board centres moved 2 mm toward the temples, from 41.5 to 43.5 mm either side of the bridge centre. The 15 mm spacing within each pair and the electronics are unchanged. Both pockets now follow the local rim at 8.76°. The lower corners support the outer screws and the cable channels meet the new pockets.

Each printed mic aperture moved 0.65 mm toward the front of its pocket, away from the thin cheek edge. The rear wall target grew from 0.85 to 1.20 mm before edge rounding. The outer lip flares toward the front. The microphone still listens through the underside. The 0.5 mm PCB ports remain at their original locations on the board.

The placement follows the general lower-rim arrangement in SoniSpeech, Figure 1 and §3.1. The offsets are design choices for this frame. Acoustic performance has not been measured.

## Parts for one complete frame

| File | Copies | Orientation |
|---|---:|---|
| 1_front.stl | 1 | Front face down |
| 2_temple_left.stl | 1 | Head side down |
| 3_housing_lid.stl | 1 | Open side down |
| 4_temple_right.stl | 1 | Head side down |
| 5_button_print_4x.stl | 4 | Flat face down, countersink up |

All files in the ZIP are oriented for slicing at 100% in mm. The repository reuses parts 2–4 from the v2.1 fit revision and part 5 from v2.2.

Use PETG, 0.4 mm nozzle, 0.12 mm layers, four walls, variable line width and solid infill. Support the curved front ends from the bed. Keep supports out of the pod pockets, small holes and grooves. Check the lid bridges in the slicer. The buttons print flat without supports.

Use eleven countersunk M2 self-tapping screws for plastic. Six are 5 mm long including the head (four retainers and two left arm screws), two are 6 mm (right arm), and three are 8 mm (lid). The buttons assume a 90° head, 3.8 mm in diameter.

## Assembly

1. With power disconnected, attach the left tray from the head side. Slide the right arm over its lug and fasten from outside.
2. Remove panel-tab remnants from both small PCBs. Connect each cable and slide the boards into the lower rim from the cheek side. Mic components face up and speakers face down. Route the wires up the outer corners, keeping slack at the plugs.
3. Place one printed button over each bare PCB end. Seat the screws gently by hand. Stop if a screw spins, a pilot wall cracks or the board binds. Check that neither board can slide past the buttons. The discs are stops and allow slight play.
4. Secure the wires along the open grooves. With the lid off, connect the carrier and lower it onto the tray rails. Check the header pins, USB plug and lid seam. The lid should close freely before tightening the three screws.
5. Check the unpowered fit, including cheek clearance when smiling. The buttons project about 1.7 mm beyond the pod wall. Verify the electronics on the bench before wearing.

## Verification limits

The exported front passed 298 nominal assembly checks, including sampled insertion paths, and all 16 board-edge retention positions. Eight additional checks passed a 0.70 mm diameter gauge through the printed openings around the 0.50 mm PCB ports at the extremes of slot play. The CAD model uses simplified component and fastener envelopes. Actual wire bends, acoustic response, print tolerances, screw grip, comfort and fatigue remain unverified. The separation slider shows an exploded diagram, not an insertion simulation.
