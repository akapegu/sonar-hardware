"""JLCPCB fabrication files for each board (plain python3; calls kicad-cli).

  python3 v2/pcb/fab.py            ->  v2/pcb/fab/<board>/ <board>_gerbers.zip, <board>_bom.csv, <board>_cpl.csv,
                                       <board>_assembly.pdf, <board>_top.png, <board>_bottom.png

BOM: JLC format (Comment, Designator, Footprint, LCSC Part #), fitted parts only (no DNP, no test pads).
     Panels: only the first board of each panel is assembled (ASSEMBLE_COPIES); the second stays a bare PCB.
CPL: JLC format (Designator, Mid X, Mid Y, Layer, Rotation), same parts, KiCad rotations plus JLC_ROT_FIX:
     check every IC / connector orientation in JLC's placement preview (see v2/pcb/ORDER.md).
"""
import csv
import math
import glob
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design as D  # noqa: E402

KC = os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
# parts that JLC buys through Global Sourcing (not in the LCSC library): manufacturer part numbers
MPN = {"SPH0641LU4H-1": "SPH0641LU4H-1 (Knowles)", "UA-C0503-3T": "UA-C0503-3T (USound)"}
# how many boards per panel get parts (decided 2026-12-09: one mic board and one speaker board are enough)
ASSEMBLE_COPIES = 1
# parts left out of JLC assembly and soldered by hand (decided 2026-12-10: JLC ships to India; the 4 mics
# and 4 speakers are bought from DigiKey and fitted by a local SMD rework shop). Without the mics both
# small panels can be Economic, and the speaker panel needs no low-temp paste.
HAND_SOLDER = {"mic": {"M1", "M2"}, "speaker": {"SP1", "SP2"}}
# JLC's 3D models use a different zero rotation for these footprints than KiCad does (seen in JLC's
# placement preview on 2026-12-09: the headers stood across the board and U1's pins ran top/bottom).
# Degrees added to KiCad's rotation (counter-clockwise, as in the CPL).
JLC_ROT_FIX = {D.HDR: -90, D.TSSOP20: -90}
# JLC centres its model on the CPL point, so the CPL must give the package centre. The mic footprint's
# origin is the acoustic port; the Knowles drawing (sec. 8) puts the port 1.040 mm from one end of the
# 3.50 mm body, i.e. the body centre is 0.71 mm from the port towards the pads. Footprint coordinates
# (x right, y down, before rotation). Seen in JLC's preview on 2026-12-09 (body shifted onto the port).
JLC_CENTRE = {D.MIC: (0.0, -(3.50 / 2 - 1.040))}


def run(*args):
    r = subprocess.run([KC, *args], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit("kicad-cli failed: " + " ".join(args))


def fab(name):
    pcb = os.path.join(HERE, name, name + ".kicad_pcb")
    out = os.path.join(HERE, "fab", name)
    gdir = os.path.join(out, "gerbers")
    os.makedirs(gdir, exist_ok=True)
    for f in glob.glob(os.path.join(gdir, "*")):
        os.remove(f)
    run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--no-x2", "-o", gdir + "/", pcb)
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
        "--generate-map", "--map-format", "gerberx2", "-o", gdir + "/", pcb)
    zpath = os.path.join(out, name + "_gerbers.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(os.path.join(gdir, "*"))):
            z.write(f, os.path.basename(f))

    # positions from KiCad (same origin and Y direction as the Gerbers)
    pos_csv = os.path.join(out, "_pos.csv")
    run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--exclude-dnp", "-o", pos_csv, pcb)
    pos = {}
    with open(pos_csv) as f:
        for row in csv.DictReader(f):
            pos[row["Ref"]] = row
    os.remove(pos_csv)

    parts = [(p, p.ref + suf) for _, _, suf in D.copies(name)[:ASSEMBLE_COPIES] for p in D.BOARDS[name]["parts"] if not p.dnp and p.fp != D.TP
             and p.ref not in HAND_SOLDER.get(name, ())]
    groups = {}
    for p, ref in parts:
        comment = MPN.get(p.value, p.value)
        key = (comment, p.fp.split(":")[1], p.lcsc)
        groups.setdefault(key, []).append(ref)
    with open(os.path.join(out, name + "_bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Quantity"])
        for (comment, fp, lcsc), refs in sorted(groups.items(), key=lambda kv: kv[1][0]):
            w.writerow([comment, ",".join(sorted(refs, key=lambda r: (r.split("_")[0].rstrip("0123456789B"), len(r), r))), fp, lcsc, len(refs)])
    with open(os.path.join(out, name + "_cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for p, ref in parts:
            r = pos.get(ref)
            if r is None:
                raise SystemExit(f"{name}: {ref} missing from position file")
            if r["Side"] != "top":
                raise SystemExit(f"{name}: {ref} is on the bottom")
            x, y = float(r["PosX"]), float(r["PosY"])
            if p.fp == D.HDR:      # KiCad origin is pin 1; JLC wants the body centre (pins run along +x at rot 90)
                assert p.rot == 90
                x += 6.5 * 2.54
            if p.fp in JLC_CENTRE:     # footprint y-down offset -> CPL (y up), rotated CCW by the footprint angle
                ox, oy = JLC_CENTRE[p.fp][0], -JLC_CENTRE[p.fp][1]
                t = math.radians(float(r["Rot"]))
                x += ox * math.cos(t) - oy * math.sin(t)
                y += ox * math.sin(t) + oy * math.cos(t)
            rot = (float(r["Rot"]) + JLC_ROT_FIX.get(p.fp, 0)) % 360
            w.writerow([ref, f"{x:.4f}mm", f"{y:.4f}mm", "Top", f"{rot:.0f}"])

    # assembly drawing (fab layers with references) and renders for the review
    run("pcb", "export", "pdf", "--layers", "F.Fab,F.Silkscreen,Edge.Cuts", "--mode-single", "--include-border-title",
        "-o", os.path.join(out, name + "_assembly_top.pdf"), pcb)
    if name == "main":
        run("pcb", "export", "pdf", "--layers", "B.Fab,Edge.Cuts", "--mode-single", "--mirror", "--include-border-title",
            "-o", os.path.join(out, name + "_assembly_bottom.pdf"), pcb)
    for side in ("top", "bottom"):
        run("pcb", "render", "--side", side, "--width", "1800", "--height", "700" if name == "main" else "1500",
            "--zoom", "2.6" if name == "main" else "1.0", "--quality", "high", "--background", "opaque",
            "-o", os.path.join(out, f"{name}_{side}.png"), pcb)
    print(f"{name}: {len(parts)} fitted parts in {len(groups)} BOM lines -> {out}")


if __name__ == "__main__":
    for b in (sys.argv[1:] or list(D.BOARDS)):
        fab(b)
