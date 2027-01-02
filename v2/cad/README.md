# v2 frame

## v2.8 reinforced frame

[Print-shop ZIP](Sonar-v2.8-print-shop.zip) · [Full kit](Sonar-v2.8-reinforced.zip) · [3D inspector](concepts/viewer_v28/index.html) · [Fit and assembly guide](concepts/print_v28/PRINT.md)

Use the matching v2.8 frame and lid for MJF PA12-HP. Both retain the v2.7 fit around the head and the 87 mm slot spacing. The wire grooves, lower corners, board pockets and electronics housing have extra support. Choose **Inspect → Compare wire grooves** for matching brow sections. Check the new print-service heatmap before ordering. The physical fit and durability still need testing.

## v2.7 ear-fit prototype

[Compare the ear bends in 3D](concepts/viewer_v27/index.html) · [Life-size paper outline](concepts/print_v27/Fit-check.html) · [Print and balance guide](concepts/print_v27/PRINT.md) · [Two-part kit](Sonar-v2.7-ear-fit.zip)

The 137 mm frame width, nose pads and tray carry over from v2.6. The mic and speaker slots move 5 mm inward on each side, restoring the v2.5 spacing of 87 mm across the bridge. The outer corners now curve up from the board supports into the rims. Choose **Mic corner** or **Speaker corner** in the inspector for a close-up. Both tips finish 12.3 mm farther forward and 9.7 mm lower, with a gradual inward turn. A vented lid and a broader right arm reduce the difference in plastic weight. The right arm has a flat outer face for an optional removable strip. There is no added weight in the kit. Compare the outline with comfortable glasses before ordering. Loaded balance, ear fit and durability still need physical validation.

## v2.6 one-piece prototype

[Print kit](Sonar-v2.6-unibody.zip) · [3D inspector](concepts/viewer_v26/index.html) · [Fit and print guide](concepts/print_v26/PRINT.md)

The [137 mm frame](concepts/print_v26/1_unibody.stl) is 10 mm wider than v2.5 and includes both arms and the carrier tray. The [removable lid](concepts/print_v26/2_housing_lid.stl) is unchanged from v2.5. Both boards have open undersides and retain the cheek-side tape strips. The bridge and arm roots have extra material. Check the internal arm gap and cable reach before printing. This revision has been checked in CAD and awaits a physical fit and flex test.

## Print v2.5

[Download the complete print kit](https://github.com/akapegu/sonar-hardware/raw/main/v2/cad/Sonar-v2.5-slim-frame.zip) and follow the [assembly guide](concepts/print_v25/PRINT.md). Open `Sonar-v2.5.html` from the extracted ZIP in a browser. The orange tape markers are visual guides only.

The 127 mm frame has rounded lower corners, cheek-side plugs, and front-flared mic openings. Four tape strips retain the boards. The arms and lid use seven screws. The printed parts weigh about 29.5 g at a solid PETG density of 1.27 g/cm³. The left arm and lid account for about 14 g versus 5 g for the right arm, before electronics. Check balance with the USB cable supported.

| Part | Source in this repository |
|---|---|
| Rounded front | [1_front.stl](concepts/print_v25/1_front.stl) |
| Left arm and tray | [2_temple_left.stl](concepts/print_v21/2_temple_left.stl) |
| Lid | [3_housing_lid.stl](concepts/print_v21/3_housing_lid.stl) |
| Right arm | [4_temple_right.stl](concepts/print_v21/4_temple_right.stl) |

[Build and verification instructions](concepts/README.md) · [Standalone viewer source file](concepts/viewer_v25/index.html)

## Earlier revisions

**v2.4 slim frame** — [Compare the rounded corners with v2.3](concepts/viewer_v24/index.html) or see the [full-frame build](concepts/print_v24/PRINT.md). The lower corners taper earlier. Both plugs remain on the cheek side and the front profile stays slim.

**v2.3 full rig** — [Open the interactive assembly](concepts/viewer_v23/index.html) or see the [full-frame build](concepts/print_v23/PRINT.md). Both boards move 2 mm outward. The mic apertures move 0.65 mm away from the rear edge. Use the mic section to compare the opening shapes.

**v2.2 retention prototype** — [Print a test section and two buttons](concepts/print_v22/PRINT.md) to try mechanical retention on the existing PCBs. [Assembly views](concepts/print_v22/assembly.png) show the four new fasteners. Both the forward-flared and straight mic versions reuse the v2.1 arms and lid. The v2.1 build below remains available for comparison.

**2026-12-19 fit revision** — Start with the [two small pod prints](concepts/print_v21/fit_tests/) and [fit procedure](concepts/print_v21/PRINT.md). The main board and the ordered PCB files are unchanged. Use the revised tray and lid together.

## Fit checks

| Area | What changed |
|---|---|
| Mic pod | The original slot allowed 1.65 mm over the nominal board, enough for the mic but marginal for the [Murata 1206 capacitors](https://www.marutsu.co.jp/contents/shop/marutsu/datasheet/GRM31C5C1H104JA01L.pdf). It now gives 2.40 mm at the bottom of the slot. The model includes the offset mic body and 1.80 mm maximum capacitor height plus a 0.10 mm solder allowance. |
| Speaker pod | The land-pattern diameter had been used for the package. The new insertion path accommodates a 5.10 mm diameter, 1.63 mm thick speaker plus 0.10 mm solder. The nominal sound opening stays 6 mm. Check the seal bead separately. |
| Carrier | The [HCTL sockets](https://www.lcsc.com/product-detail/female-headers_hctl-pm254-1-14-z-8-5_C2897377.html) have a catalogued 3.2 mm pin length. The 1.6 mm PCB leaves about 1.6 mm of pin below it. Clearance grew from 1.2 to 2.1 mm. Guides locate the board and the lid allows 0.2 mm for thickness variation. |
| Main mic plug | The old mated plug envelope intersected the lug. The carrier, rear screw posts and USB opening moved back 5 mm. The housing is 87 mm long and retains its 22.7 mm maximum thickness. |
| Wiring | Reinforced the narrow sections of the rim and deepened the main grooves to 2.5 mm. A 1.5 mm disc can follow each main channel in the flat outline. Check the actual six-wire and four-wire bundles, bends and slack on the print. |

[check_fit.py](concepts/check_fit.py) loads the assembly STLs and the board placements from [design.py](../pcb/design.py). The 298 checks include sampled insertion paths, pocket offsets, acoustic clearance, rear vent space, arm and lid travel, and a 10.5 × 7 mm USB overmould gauge. These are rigid-body checks with nominal PCBs. Print shrinkage, manual placement, wiring, button location, solder fillets, optional underside parts and fit on the wearer still need physical checks.

## V2.5 assembly

| Assembled | Exploded |
|:---:|:---:|
| ![v2 glasses, assembled](../../docs/media/glasses_hero.png) | ![v2 glasses, exploded](../../docs/media/glasses_exploded.png) |

Rebuild these views from the v2.5 offline inspector using `render/render.sh --glasses-only` in the repository root. The renderer uses Chrome, Three.js from jsDelivr and Pillow.

## V2.1 assembly reference

| Printed parts | Pods cut open |
|:---:|:---:|
| ![The four printed parts with their sizes](concepts/parts_v21_sheet.png) | ![Mic and speaker pods cut through a hole, through the connector, and from above](concepts/parts_v21_pods.png) |
| ![Frame from the wearer's side with the two cable channels coloured](concepts/parts_v21_back.png) | ![Exploded drawings from above and below](concepts/parts_v21_exploded.png) |

The drawings use `concepts/render_parts_v21.py`.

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
| Front with pods, cable channels, lugs, nose pads | `print_v21/1_front.stl` | 8.3 cm³ |
| Left arm + housing base | `print_v21/2_temple_left.stl` | 5.1 cm³ |
| Housing lid | `print_v21/3_housing_lid.stl` | 5.9 cm³ |
| Right arm | `print_v21/4_temple_right.stl` | 3.9 cm³ |

About 29 g of PETG printed solid, plus supports.

## Files

| Path | What it is |
|---|---|
| [concepts/prototype_v25.py](concepts/prototype_v25.py) | Current rounded front and tape clearance checks |
| [concepts/parts_v21.py](concepts/parts_v21.py) | Base frame and arm generator (v2.1). Run with a reference Wayfarer STL as its argument |
| [concepts/export_print_v21.py](concepts/export_print_v21.py) | Writes [concepts/print_v21/](concepts/print_v21/): STLs turned to sit on the bed, `print_bed.png`, `PRINT.md` |
| [concepts/render_parts_v21.py](concepts/render_parts_v21.py) | The drawings `concepts/parts_v21_*.png` |
| [concepts/glb_parts_v21.py](concepts/glb_parts_v21.py) | The original v2.1 viewer model |
| `glasses_v2.py`, `stl/`, `glasses_v2.glb` | The first v2 frame (before the test print), kept for reference |
