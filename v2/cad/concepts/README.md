# v2.8 reinforced frame

[Inspector](viewer_v28/index.html) · [Fit outline](print_v28/Fit-check.html) · [Print guide](print_v28/PRINT.md) · [Shop files](../Sonar-v2.8-print-shop.zip) · [Full kit](../Sonar-v2.8-reinforced.zip)

Run from the repository root with the prior v2.6 and v2.7 models and exports available. The viewer build also refreshes the actual-size fit sheet. The inspection meshes are simplified for display. The fit and wall checks read the full STL exports.

```sh
PY=v2/local/venv-cad/bin/python
C=v2/cad/concepts
"$PY" "$C/prototype_v28.py" &&
"$PY" "$C/viewer_v28.py" &&
"$PY" "$C/verify_v28.py" --walls --pack
```

The verifier checks assembled fit, board insertion, screw and cable gauges, arm cores and a matching brow section. The optional wall scan estimates area by sampling inward rays and rejecting glancing exits. The pack step labels both STLs with the revision and checks each archived file against its source.

# v2.7 ear fit and balance

[3D comparison](viewer_v27/index.html) · [Actual-size outline](print_v27/Fit-check.html) · [Print guide](print_v27/PRINT.md) · [Two-part kit](../Sonar-v2.7-ear-fit.zip)

Run from the repository root with v2.6's STLs and origin file present. The ear curves and lower rim transition are in `prototype_v27.py`. The mirrored corner profiles in `corner_v27.py` taper the outer walls above the tape lands. The viewer uses interpolated normals for curved surfaces. All fit checks use the exported STLs. The slots retain the v2.5 board positions at ±43.5 mm while the temples move outward 5 mm each. The viewer uses matched side projections of the two left arms. The old copy is offset along the viewing axis for comparison only. The guide and inspector dimensions describe this specific revision.

```sh
PY=v2/local/venv-cad/bin/python
C=v2/cad/concepts
"$PY" "$C/prototype_v27.py" &&
"$PY" "$C/fit_v27.py" &&
"$PY" "$C/viewer_v27.py" &&
"$PY" "$C/verify_v27.py" --pack
```

Run `verify_v27.py` without arguments to compare the archive with the source files. The verifier reuses the v2.6 clearance checks, then checks the translated slot shapes, board datums, cable bends, hook cross-sections, right-arm strip clearance, unchanged lid interfaces, plastic weight distribution and a simplified bending comparison. The latter assumes a uniform solid beam with a lateral load 110 mm back. It cannot predict actual grip.

# v2.6 one-piece frame

[3D inspector](viewer_v26/index.html) · [Fit and print guide](print_v26/PRINT.md) · [Two-part kit](../Sonar-v2.6-unibody.zip)

Rebuild using the checked-in v2.5 front and prior carrier geometry. The final command validates the exported parts and builds the archive. Omit `--pack` to verify the existing archive. The CAD environment uses NumPy, trimesh, manifold3d and Matplotlib.

```sh
PY=v2/local/venv-cad/bin/python
C=v2/cad/concepts
"$PY" "$C/prototype_v26.py" &&
"$PY" "$C/viewer_v26.py" &&
"$PY" "$C/verify_v26.py" --pack
```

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
