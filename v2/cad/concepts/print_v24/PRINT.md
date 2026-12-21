# Sonar v2.4  |  Slim frame with rounded lower corners

Open **Sonar-v2.4.html** in a modern browser. Switch between Rounded and Original to compare the lower corners. Select Full rig under Inspect for X-ray, exploded and boards-only views. Drag to rotate, scroll or pinch to zoom, and use Shift-drag to pan.

## Geometry

The side walls curve inward earlier and meet the lower rims in a continuous sweep on both sides. At 18 mm below the frame origin, the overall width is 117.0 mm, down from 119.2 mm. The 127 mm front width and 21.8 mm depth are unchanged. There is no added front housing.

The mic PCB keeps the v2.3 orientation, with both components up, sound ports down and the plug toward the cheek. M1 stays on the nose side and M2 on the temple side. The speaker board remains face down. Both boards stay 43.5 mm either side of the bridge centre. The printed mic openings retain their 0.65 mm inset and front flare.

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

The exported front passed 298 nominal assembly checks, including sampled insertion paths, and all 16 board-edge retention positions. Eight additional checks passed a 0.70 mm diameter gauge through the printed openings around the 0.50 mm PCB ports at the extremes of slot play. Both outer pilots also passed a check for a 1.40 mm radius of surrounding stock before the 0.85 mm radius pilot is deducted. The CAD model uses simplified component and fastener envelopes. Actual wire bends, acoustic response, print tolerances, screw grip, comfort and fatigue remain unverified. The separation slider shows an exploded diagram, not an insertion simulation.
