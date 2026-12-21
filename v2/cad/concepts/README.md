# v2.5 slim frame with taped boards

[Open the current 3D inspector](viewer_v25/index.html) or see [the full-frame build](print_v25/PRINT.md). Select Lower corner for the new cheek-side tape guides. Use [the v2.5 front](print_v25/1_front.stl) with parts 2–4 from [the v2.1 fit revision](print_v21/). There are four printed parts and seven screws.

[Download the complete v2.5 ZIP](https://github.com/akapegu/sonar-hardware/raw/main/v2/cad/Sonar-v2.5-slim-frame.zip). To check it without rebuilding the geometry, run `python3 v2/cad/concepts/verify_v25.py` from the repository root in a CAD environment with NumPy, trimesh, manifold3d and Matplotlib. This compares all six archive members with their sources and checks the exported geometry.

Rebuild from the repository root. Only the first command needs the reference frame.

```sh
v2/local/venv-cad/bin/python v2/cad/concepts/prototype_v25.py "$REF"
v2/local/venv-cad/bin/python v2/cad/concepts/viewer_v23.py --tape
```

# v2.4 slim frame

[Compare the rounded and original profiles](viewer_v24/index.html). The [full-frame build](print_v24/PRINT.md) keeps both v2.3 board orientations, the rear plugs and the original front depth. The only replacement print is [the front](print_v24/1_front.stl).

To rebuild from the repository root, supply the same reference frame used for v2.3. The viewer alone can be rebuilt without it.

```sh
v2/local/venv-cad/bin/python v2/cad/concepts/prototype_v24.py "$REF"
v2/local/venv-cad/bin/python v2/cad/concepts/viewer_v23.py --round
```

# v2.3 full rig and 3D inspector

Open [the offline 3D viewer](viewer_v23/index.html) to inspect the complete assembly or a single part. The [full-frame instructions](print_v23/PRINT.md) describe the 2 mm outward board shift, 0.65 mm mic aperture adjustment and fasteners. The [new front](print_v23/1_front.stl) fits the v2.1 arms and lid and the v2.2 buttons.

Run these commands from the repository root. Only the first requires the original reference frame. The second rebuilds the self-contained viewer from the exported geometry.

```sh
v2/local/venv-cad/bin/python v2/cad/concepts/prototype_v23.py "$REF"
v2/local/venv-cad/bin/python v2/cad/concepts/viewer_v23.py
```

# v2.2 retention prototype

The [print guide](print_v22/PRINT.md) covers both mic openings, the screw-on buttons and test sections. Rebuild from the checked-in v2.1 assembly meshes at the repository root with the following commands.

```sh
v2/local/venv-cad/bin/python v2/cad/concepts/prototype_v22.py
v2/local/venv-cad/bin/python v2/cad/concepts/render_v22.py
```

The generator reloads both new fronts from their print STLs and runs the assembly and retention checks. For the full build, reuse parts 2–4 from [print_v21](print_v21/).

# v2.1 frame build

The v2.1 frame has four printed pieces and rear-loading pods retained with tape. See the [fit review](../README.md) and [print instructions](print_v21/PRINT.md). Earlier shell concepts are retained for reference.

Run these commands from the repository root. The assembly check uses the committed STLs and works without the external reference model.

```sh
PY=v2/local/venv-cad/bin/python
C=v2/cad/concepts
"$PY" "$C/check_fit.py"
```

To regenerate, set `REF` to the original reference front STL. The CAD environment uses numpy, manifold3d, trimesh and matplotlib.

```sh
"$PY" "$C/parts_v21.py" "$REF" &&
"$PY" "$C/check_fit.py" &&
"$PY" "$C/export_print_v21.py" &&
"$PY" "$C/render_parts_v21.py" "$REF" &&
"$PY" "$C/glb_parts_v21.py"
```

Use the numbered files in [print_v21](print_v21/) for slicing. The files under `parts_v21` share the assembly coordinate system. The two optional fit tests come from the same front mesh.
