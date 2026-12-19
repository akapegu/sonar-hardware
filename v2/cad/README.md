# v2 frame (3D print)

| Assembled | Exploded |
|:---:|:---:|
| ![v2 glasses, assembled](../../docs/media/glasses_hero.png) | ![v2 glasses, exploded](../../docs/media/glasses_exploded.png) |

| Printed parts | Pods cut open |
|:---:|:---:|
| ![The four printed parts with their sizes](concepts/parts_v21_sheet.png) | ![Mic and speaker pods cut through a hole, through the connector, and from above](concepts/parts_v21_pods.png) |
| ![Frame from the wearer's side with the two cable channels coloured](concepts/parts_v21_back.png) | ![Exploded drawings from above and below](concepts/parts_v21_exploded.png) |

The renders are made by [render/render.sh](../../render/render.sh); the drawings by `concepts/render_parts_v21.py`.

This is the v2.1 frame, redone after the first test print (2026-12-18). That print slid off the head, its pods came out rough inside (their ceilings printed over supports), the right arm's hinge piece could not be fitted, and the cable exits were closed in.

- **Source:** [concepts/parts_v21.py](concepts/parts_v21.py) (Python + manifold3d). It takes a reference Wayfarer frame STL as its argument (not in the repo) and writes the parts to `concepts/parts_v21/`. Then `export_print_v21.py` writes the print files to [concepts/print_v21/](concepts/print_v21/), turned to sit on the bed. The script checks that every part is one watertight piece and that no part touches a board or another part.
- **Frame size:** Wayfarer style, 48-20 lenses, **127 mm wide**. **Open frame, no lenses.** The arms don't fold, so no cable crosses a hinge, and both turn in by 1° for a light grip.
- **Pods (lower rims):** each pod is open at the back (the cheek side) and sticks out only 2.8 mm behind the frame. The board slides in from behind with its cable already plugged in; J1 and the plug sit at the open back, and the plug pokes out about 1 mm. **A strip of tape over each bare end of the board** (on the pod's solid end walls, not over the plug) holds it in. No covers, clips or small screws.
  - **Mic pod (left):** the board lies bare side down. Under each mic port is a 3 mm hole in the 1 mm bottom wall.
  - **Speaker pod (right):** the board is flipped, so the speakers and J1 hang under it. J1 sits in a window in the bottom wall, so each speaker face is only 1.57 mm from the outside, over a plain 6 mm hole. There is air over the speakers' back vents.
  - The pods sit 4.5 mm further from the nose than in the first draft, as in EchoSpeech, where the mic nearest the nose did worst.
  - Every inside face of a pod prints facing up, so no supports go inside the pods.
- **Corners:** the lower outer corners are a 6 mm round, and each pod's bottom follows it.
- **Cables:** every path is open end to end, because the JST cables have a plug on each end and can't be threaded. From the plug a cable rises behind its pod into an open groove along the pod's top-back edge, goes up the corner slot, along the channels on the back of the frame, and into the left housing through windows that open up to the lid joint.
- **Left arm and housing:** the arm is printed with the housing base (flat wall against the head, rails for the main board). The lid is thin over the main board and swells only over the Teensy; it has the USB opening, vents and a pinhole for the Teensy's button. 3 × M2×8 hold it.
- **Arms to frame:** the frame has a small lug behind each corner. The left housing fits over its lug with 2 × M2×5 from the head side. The right arm ends in one U that slides forward over its lug, with 2 × M2×6 from outside; the U runs smoothly into the arm.
- **Print:** PETG, 0.12 mm layers, 100% infill, 4 walls. Only the front needs supports (under its two curved-back ends). Settings and the order of steps are in [PRINT.md](concepts/print_v21/PRINT.md).

| Part | File | Volume |
|---|---|---|
| Front with pods, cable channels, lugs, nose pads | `print_v21/1_front.stl` | 8.5 cm³ |
| Left arm + housing base | `print_v21/2_temple_left.stl` | 4.6 cm³ |
| Housing lid | `print_v21/3_housing_lid.stl` | 6.0 cm³ |
| Right arm | `print_v21/4_temple_right.stl` | 3.9 cm³ |

About 29 g of PETG printed solid, plus supports.

## Files

| Path | What it is |
|---|---|
| [concepts/parts_v21.py](concepts/parts_v21.py) | **Current frame generator** (v2.1). Run with a reference Wayfarer STL as its argument |
| [concepts/export_print_v21.py](concepts/export_print_v21.py) | Writes [concepts/print_v21/](concepts/print_v21/): STLs turned to sit on the bed, `print_bed.png`, `PRINT.md` |
| [concepts/render_parts_v21.py](concepts/render_parts_v21.py) | The drawings `concepts/parts_v21_*.png` |
| [concepts/glb_parts_v21.py](concepts/glb_parts_v21.py) | The 3D model for the viewer and for `render/render.sh` |
| `glasses_v2.py`, `stl/`, `glasses_v2.glb` | The first v2 frame (before the test print), kept for reference |
