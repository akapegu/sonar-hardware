# Printing the sonar glasses frame (v2.1 fit revision, 2026-12-19)

A glasses frame in 4 parts. The STL files are **already turned the right way up and sit on the bed**: import them as they are, without auto-orienting or scaling. `print_bed.png` shows how each part sits on the bed. Red marks steep overhangs. Yellow marks bridges to inspect in the slicer.

| File | Lies on the bed | Footprint × height | Supports |
|---|---|---|---|
| `1_front.stl` | front face down | 127 × 43 mm, 22 mm tall | **Yes**, under the two curved-back ends only |
| `2_temple_left.stl` | head side down | 30 × 138 mm, 4.9 mm tall | No |
| `3_housing_lid.stl` | open side down | 26 × 87 mm, 17.8 mm tall | Check the roof spans and inside fillets in the slicer |
| `4_temple_right.stl` | head side down | 28 × 138 mm, 8 mm tall | No |

All 4 fit on one 220 × 220 mm bed. On a smaller printer (180 mm), use two plates: the front, then the arms and lid.

## Test the fit first

1. Print [mic_pod.stl](fit_tests/mic_pod.stl) and [speaker_pod.stl](fit_tests/speaker_pod.stl) at 100% in the supplied orientation. These two sections of the actual front total 2.74 cm³ before supports. Use the same material and settings as the final frame, with a brim and supports under the rising outer ends. Keep support out of the pockets.
2. Remove panel-tab remnants from the PCB edges before mounting the transducers. Try a spare bare board first. Then try each populated board with the cable attached. Slide it straight in from the cheek side. The mic components face up and the speakers face down. Stop if anything binds. Keep tape, adhesive and print debris away from the sound paths and rear vents.
3. Check the actual wires at the corner exits, then print the front and check the entire run. Use the new left arm **and** its matching lid. The housing is now 87 mm long. With the lid off, attach the left arm to the front, plug in the unpowered carrier, and lower it onto its rails from outside. Check all 28 solder tails clear the wall, the board sits flat and the USB plug seats fully. Leave slack at the connectors and keep wires clear of screw posts, vents and the lid seam. Never draw the housing closed with screws against resistance.
4. Confirm button alignment and check the fit on the face with power disconnected. Test the electronics off the head using the [bench procedure](../../../README.md#10-bring-up-tests-in-order).

## What changed since the first test print

- **Narrower:** 127 mm wide (was 133), so it doesn't slide off. Both arms also angle in by 1° for a light grip.
- **Pods open toward the cheek, not downward.** Every inside face of a pod now prints facing up, with no support, so the insides come out clean. **Don't put supports inside the pods.**
- **Pods are shallower and open at the back:** they stick out 2.8 mm behind the frame (was 6.9). The connector and its plug sit at the open back, and the plug pokes out about 1 mm. The speaker pod has a window under its connector, so the speakers sit 1.57 mm from the outside (was 2.37).
- **The pods sit 4.5 mm further from the nose,** as in the EchoSpeech paper (the mic nearest the nose did worst there).
- **No small pieces any more:** the pod covers and clips are gone. The slot holds each board up and down, and a strip of tape over each bare board end (on the pod's solid end walls, not over the plug) stops it sliding out the back.
- **Right arm is one piece:** it ends in a U that slides over the frame's lug and runs smoothly into the arm, with no edges. (In the earlier files its outer side was a separate loose piece.) It no longer needs support.
- **The lower outer corners are rounded** (6 mm round), and each pod's bottom follows that round.
- **Every cable path is open end to end:** from the plug the cable goes up behind the pod into an open groove along the pod's top-back edge, then up the corner slot, along the channels on the back of the frame, and into the left housing through windows that open up to the lid joint. The cables have a plug on each end, so they are pressed in from the side, never threaded.
- **Right arm:** the U slides forward over the frame's lug, 2 × M2×6 screws from outside. No hinge piece any more.

## Settings

- **Material:** PETG. PLA is fine for a quick fit test, but not for the final frame because PLA softens in a hot car.
- **Nozzle:** 0.4 mm. **Layer height:** 0.12 mm for everything.
- **Walls:** 4. **Infill:** 100%. The parts are small, and the screws cut their own threads, so they need solid plastic.
- **Wall generator:** Arachne / variable line width ON, because there are many 0.8 mm walls.
- **Elephant foot compensation:** about 0.15 mm. The 0.8 mm rim boards have 0.25 mm of vertical play in their slots.
- **Supports:** start with tree/organic, build plate only, threshold 45° for the curved ends. Keep supports out of the channels and pods. Check the lid roof in preview and use local support if the printer cannot bridge it cleanly.
- **Brim:** 3–5 mm on `1_front`, `2_temple_left` and `4_temple_right` (long, thin parts).
- **Seam:** aligned or rear.

Material needed: about 23 cm³ of parts, so roughly 33 g of PETG including supports.

## After printing

- Remove the supports and lightly sand the two ends of the front where they sat on supports.
- **No drilling needed. Leave every hole as printed.** They are sized for M2 self-tapping screws.
- **Fitting the arms:** if the glasses are still loose (or too tight), warm the middle of an arm with a hair dryer or dip it in hot (not boiling) water for 20 s, bend it gently, and hold it until it cools.
