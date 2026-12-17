# v2.1 frame (Wayfarer-style concept)

Printable parts for the v2 sonar glasses, built with manifold3d (venv: `v2/local/venv-cad`).
The front's outline is remapped from a Wayfarer-style reference frame STL to our size (50-22, 131 mm wide).
That reference model is **not included** here: the scripts take its path as an argument.

## Parts (`parts_v21/*.stl`, all PETG)

| File | What it is |
|---|---|
| `front.stl` | Frame front, 13.3 × 2.3 × 4.3 cm. Pod pockets open at the bottom, cable channels on the back, nose pads, arm lugs |
| `cap_mic.stl` | Mic pod floor: 0.6 mm open frame, the mics hear through their own PCB holes |
| `cap_speaker.stl` | Speaker pod floor: round 6.0 mm holes, trench for J1 + plug |
| `temple_left.stl`, `housing_lid.stl` | Left arm with the electronics housing, and its lid |
| `temple_right.stl` | Right arm |

The pod boards keep J1 and the cable plug. Each board drops in from below with the plug on. The cable is laid
into a bay and leaves through a notch at the pod's outer end. Each floor piece is held by 2 × M1.2×4 screws.

Key numbers: the frame is 42.8 mm tall (lens bottom raised 2.5 mm, pods 5.5 mm tall). The speaker faces sit
1.95 mm up from the outside surface, because J1 + plug (2.95 mm) are taller than the speakers (1.48 mm).

## Build

```sh
PY=../../local/venv-cad/bin/python
$PY parts_v21.py        <reference-frame.stl>   # parts_v21/*.stl + clash/watertight report
$PY render_parts_v21.py <reference-frame.stl>   # parts_v21_*.png
$PY glb_parts_v21.py                            # viewer_v21/glasses_v21.glb (+ base64 .txt)
```

Not test-printed yet.
