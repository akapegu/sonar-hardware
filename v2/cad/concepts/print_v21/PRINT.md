# Printing the sonar glasses frame (rev B)

A glasses frame in 6 parts. The STL files are **already turned the right way up and sit on the bed**: import them as they are, without auto-orienting or scaling. `print_bed.png` shows how each part sits on the bed. Red means it needs support. Yellow means a bridge that prints without support.

| File | Lies on the bed | Footprint × height | Supports |
|---|---|---|---|
| `1_front.stl` | front face down | 127 × 43 mm, 22 mm tall | **Yes**, under the two curved-back ends only |
| `2_clips_mic.stl` | flat, 2 small clips | 2 clips of 4.9 × 3.8 mm, 1.2 mm tall | No |
| `3_clips_speaker.stl` | flat, 2 small clips | 2 clips of 4.9 × 3.2 mm, 1.2 mm tall | No |
| `4_temple_left.stl` | head side down | 30 × 138 mm, 4 mm tall | No |
| `5_housing_lid.stl` | open side down | 26 × 82 mm, 19 mm tall | No (the inside roof bridges) |
| `6_temple_right.stl` | head side down | 28 × 137 mm, 8 mm tall | No |

All 6 fit on one 220 × 220 mm bed. On a smaller printer (180 mm), use two plates: the front and clips, then the arms and lid.

## What changed since the first test print

- **Narrower:** 127 mm wide (was 133), so it doesn't slide off. Both arms also angle in by 1° for a light grip.
- **Pods open toward the cheek, not downward.** Every inside face of a pod now prints facing up, with no support, so the insides come out clean. **Don't put supports inside the pods.**
- **Pods are shallower and open at the back:** they stick out 2.8 mm behind the frame (was 6.9). The connector and its plug sit at the open back, and the plug pokes out about 1 mm. The speaker pod has a window under its connector, so the speakers sit 1.57 mm from the outside (was 2.37).
- **The pods sit 4.5 mm further from the nose,** as in the EchoSpeech paper (the mic nearest the nose did worst there).
- **The small pieces are now 4 clips** (2 per pod, in `2_clips_mic` and `3_clips_speaker`): each one holds a bare end of the board, with one M1.2 screw. **They're optional:** the slot already holds the board up and down, so a strip of tape over each board end (not over the plug) does the same job.
- **Right arm is one piece:** it ends in a U that slides over the frame's lug and runs smoothly into the arm, with no edges. (In the earlier files its outer side was a separate loose piece.) It no longer needs support.
- **The lower outer corners are rounded** (6 mm round), and each pod's bottom follows that round.
- **Every cable path is open end to end:** from the plug the cable goes up behind the pod into an open groove along the pod's top-back edge, then up the corner slot, along the channels on the back of the frame, and into the left housing through windows that open up to the lid joint. The cables have a plug on each end, so they are pressed in from the side, never threaded.
- **Right arm:** the U slides forward over the frame's lug, 2 × M2×6 screws from outside. No hinge piece any more.

## Settings

- **Material:** PETG. PLA is fine for a quick fit test, but not for the final frame because PLA softens in a hot car.
- **Nozzle:** 0.4 mm. **Layer height:** 0.12 mm for everything.
- **Walls:** 4. **Infill:** 100%. The parts are small, and the screws cut their own threads, so they need solid plastic.
- **Wall generator:** Arachne / variable line width ON, because there are many 0.8 mm walls.
- **Elephant foot compensation:** about 0.15 mm. The boards slide into slots with 0.25 mm of play.
- **Supports:** tree/organic, **build plate only**, threshold 45°, for `1_front` only. Keep supports out of the channels and pods.
- **Brim:** 3–5 mm on `1_front`, `4_temple_left` and `6_temple_right` (long, thin parts).
- **Seam:** aligned or rear.

Material needed: about 23 cm³ of parts, so roughly 33 g of PETG including supports.

## After printing

- Remove the supports and lightly sand the two ends of the front where they sat on supports.
- **No drilling needed.** The 4 tiny holes in the back of the pods (one at each end of each pod) print a little small on purpose: the M1.2 screws cut their own thread when driven straight in with a small screwdriver. If one printed closed, open it with a sewing needle heated in a lighter flame.
- **Leave every other hole as printed.** They are sized for M2 self-tapping screws.
- **Fitting the arms:** if the glasses are still loose (or too tight), warm the middle of an arm with a hair dryer or dip it in hot (not boiling) water for 20 s, bend it gently, and hold it until it cools.
- Put the 4 clips in a bag; they're easy to lose.

## Order, if you want to test first

Print `1_front`, `2_clips_mic` and `3_clips_speaker` first. If you have the circuit boards, check that the mic and speaker boards, with their cables plugged in, slide into the two pods from behind and that the clips screw on over the board ends. Then print the rest.
