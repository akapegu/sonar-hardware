"""Fabrication + assembly files for an Indian PCB house (generic formats, not JLC-specific).

  python3 v2/pcb/fab_india.py      ->  v2/pcb/fab_india/<board>/
        <board>_gerbers.zip      Gerbers + Excellon drill, without JLC's order-number placeholder text
        <board>_bom.csv          manufacturer part numbers; mics and speakers listed as DO NOT FIT
        <board>_cpl.csv          pick-and-place (centroid): package centre, KiCad / IPC-7351 rotation, mm
        <board>_values.pdf       assembly drawing: every part labelled "ref value", scaled to the page

Decided 2026-12-10: boards made and assembled in India; the 4 mics and 4 speakers are bought from
DigiKey and soldered afterwards by hand (hot air / low-temp paste). See ORDER_INDIA.md.
Only the first board of each mic / speaker panel is assembled (same as the JLC files).
"""
import csv
import glob
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design as D  # noqa: E402
from fab import KC, LAYERS, ASSEMBLE_COPIES  # noqa: E402

# fitted later by hand, not by the assembler
FIT_LATER = {"mic": {"M1", "M2"}, "speaker": {"SP1", "SP2"}}

# LCSC number -> (manufacturer, MPN, description). From the JLC parts database (v2/local/tools/jlc.sqlite3,
# synced 2026-12-09). Passives: any equivalent with the same value, size, voltage and dielectric is fine.
PARTS = {
    "C49678": ("YAGEO", "CC0805KRX7R9BB104", "Capacitor 100 nF 50 V X7R 10% 0805"),
    "C15850": ("Samsung", "CL21A106KAYNNNE", "Capacitor 10 uF 25 V X5R 10% 0805"),
    "C377773": ("Samsung", "CL21A225KBQNNNE", "Capacitor 2.2 uF 50 V X5R 10% 0805"),
    "C28260": ("Samsung", "CL21C222JBFNNNE", "Capacitor 2.2 nF 50 V C0G 5% 0805 (must be C0G/NP0)"),
    "C28323": ("Samsung", "CL21B105KBFNNNE", "Capacitor 1 uF 50 V X7R 10% 0805"),
    "C97946": ("Murata", "GRM31C5C1H104JA01L", "Capacitor 100 nF 50 V C0G 5% 1206 (must be C0G/NP0, not X7R)"),
    "C1017": ("Sunlord", "GZ2012D601TF", "Ferrite bead 600 ohm @ 100 MHz 0805"),
    "C17477": ("UNI-ROYAL", "0805W8F0000T5E", "Resistor 0 ohm 0805"),
    "C17634": ("UNI-ROYAL", "0805W8F330JT5E", "Resistor 33 ohm 1% 0805"),
    "C17714": ("UNI-ROYAL", "0805W8F470JT5E", "Resistor 47 ohm 1% 0805"),
    "C17710": ("UNI-ROYAL", "0805W8F4700T5E", "Resistor 470 ohm 1% 0805"),
    "C17414": ("UNI-ROYAL", "0805W8F1002T5E", "Resistor 10 kohm 1% 0805"),
    "C149504": ("UNI-ROYAL", "0805W8F1003T5E", "Resistor 100 kohm 1% 0805"),
    "C160405": ("JST", "SM06B-SRSS-TB(LF)(SN)", "JST-SH 6-pin 1.0 mm right-angle SMD header (exact part)"),
    "C160404": ("JST", "SM04B-SRSS-TB(LF)(SN)", "JST-SH 4-pin 1.0 mm right-angle SMD header (exact part)"),
    "C2897377": ("HCTL", "PM254-1-14-Z-8.5",
                 "Female header 1x14 2.54 mm, 8.5 mm tall, through-hole (any 8.5 mm-tall 1x14 socket; height matters)"),
    "C107671": ("Texas Instruments", "PCM5102APWR", "Audio DAC, TSSOP-20 (exact part)"),
    "C529551": ("Texas Instruments", "OPA4350UA/2K5", "Quad op-amp, SOIC-14 (exact part; OPA4350UA also fine)"),
}
LATER = {
    "SPH0641LU4H-1": ("Knowles", "SPH0641LU4H-1", "MEMS microphone (bottom port). DO NOT FIT: fitted later by hand"),
    "UA-C0503-3T": ("USound", "UA-C0503-3T", "MEMS speaker. DO NOT FIT: fitted later by hand (low-temp paste)"),
}
# centroid = package centre (footprint coords, y down). Header origin is pin 1 (pins along footprint +y); mic origin is the acoustic port.
CENTRE_SHIFT = {D.HDR: (0.0, 6.5 * 2.54), D.MIC: (0.0, -(3.50 / 2 - 1.040))}


def run(*args):
    r = subprocess.run([KC, *args], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit("kicad-cli failed: " + " ".join(args))


def drop_sexpr(text, head):
    """Remove every balanced s-expression that starts with `head`."""
    while (i := text.find(head)) >= 0:
        depth, j = 0, i
        while True:
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            j += 1
            if depth == 0:
                break
        text = text[:i] + text[j:]
    return text


def value_labels(text, later):
    """Reference text on F.Fab -> 'REF VALUE' (or 'REF fit later')."""
    parts = re.split(r"(?=\n\t\(footprint )", text)
    out = []
    for blk in parts:
        m = re.search(r'\(property "Reference" "([^"]+)"', blk)
        v = re.search(r'\(property "Value" "([^"]*)"', blk)
        if m and v and blk.lstrip().startswith("(footprint"):
            ref = m.group(1)
            val = "FIT LATER" if ref.split("_")[0] in later else v.group(1).replace("Teensy 4.0 header 1x14 8.5mm", "1x14 socket 8.5mm")
            blk = blk.replace(f'(property "Reference" "{ref}"', f'(property "Reference" "{ref} {val}"', 1)
        out.append(blk)
    return "".join(out)


def fab(name):
    src = os.path.join(HERE, name, name + ".kicad_pcb")
    out = os.path.join(HERE, "fab_india", name)
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp()
    try:
        text = open(src).read()
        text = drop_sexpr(text, '(gr_text "JLCJLCJLCJLC"')
        assert "JLCJLC" not in text
        pcb = os.path.join(tmp, name + ".kicad_pcb")
        open(pcb, "w").write(text)

        gdir = os.path.join(tmp, "gerbers")
        os.makedirs(gdir)
        run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--no-x2", "-o", gdir + "/", pcb)
        run("pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
            "--generate-map", "--map-format", "gerberx2", "-o", gdir + "/", pcb)
        with zipfile.ZipFile(os.path.join(out, name + "_gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(glob.glob(os.path.join(gdir, "*"))):
                z.write(f, os.path.basename(f))

        pos_csv = os.path.join(tmp, "pos.csv")
        run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--exclude-dnp", "-o", pos_csv, pcb)
        pos = {r["Ref"]: r for r in csv.DictReader(open(pos_csv))}

        later = FIT_LATER.get(name, set())
        parts = [(p, p.ref + suf) for _, _, suf in D.copies(name)[:ASSEMBLE_COPIES]
                 for p in D.BOARDS[name]["parts"] if not p.dnp and p.fp != D.TP]

        groups = {}
        for p, ref in parts:
            if p.ref in later:
                mfr, mpn, desc = LATER[p.value]
                key = (1, p.value, mfr, mpn, desc, "DO NOT FIT")
            else:
                mfr, mpn, desc = PARTS[p.lcsc]
                key = (0, p.value, mfr, mpn, desc, "Fit")
            groups.setdefault(key, (p.fp.split(":")[1], []))[1].append(ref)
        order = lambda r: (r.split("_")[0].rstrip("0123456789B"), len(r), r)  # noqa: E731
        with open(os.path.join(out, name + "_bom.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Item", "Designator", "Qty", "Value", "Description", "Footprint", "Manufacturer", "MPN", "Fit"])
            for i, (key, (fp, refs)) in enumerate(sorted(groups.items(), key=lambda kv: (kv[0][0], order(kv[1][1][0]))), 1):
                _, val, mfr, mpn, desc, fit = key
                w.writerow([i, ",".join(sorted(refs, key=order)), len(refs), val, desc, fp, mfr, mpn, fit])

        with open(os.path.join(out, name + "_cpl.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Designator", "Value", "Footprint", "Mid X (mm)", "Mid Y (mm)", "Rotation", "Layer", "Fit"])
            for p, ref in parts:
                r = pos[ref]
                assert r["Side"] == "top", ref
                x, y, rot = float(r["PosX"]), float(r["PosY"]), float(r["Rot"])
                if p.fp in CENTRE_SHIFT:     # footprint offset (y down) -> board (y up), rotated CCW by rot
                    ox, oy = CENTRE_SHIFT[p.fp][0], -CENTRE_SHIFT[p.fp][1]
                    t = math.radians(rot)
                    x += ox * math.cos(t) - oy * math.sin(t)
                    y += ox * math.sin(t) + oy * math.cos(t)
                w.writerow([ref, p.value, p.fp.split(":")[1], f"{x:.4f}", f"{y:.4f}", f"{rot:.0f}", "Top",
                            "DO NOT FIT" if p.ref in later else "Fit"])

        vpcb = os.path.join(tmp, name + "_values.kicad_pcb")
        # one label per part: drop the footprints' own ${REFERENCE} fab texts, keep the (renamed) Reference property
        open(vpcb, "w").write(drop_sexpr(value_labels(text, later), '(fp_text user "${REFERENCE}"'))
        run("pcb", "export", "pdf", "--layers", "F.Fab,Edge.Cuts", "--mode-single", "--include-border-title",
            "--scale", "0", "--sketch-pads-on-fab-layers", "--exclude-value", "--hide-DNP-footprints-on-fab-layers",
            "--black-and-white", "-o", os.path.join(out, name + "_values.pdf"), vpcb)
        n_fit = sum(p.ref not in later for p, _ in parts)
        print(f"{name}: {n_fit} parts to fit, {len(parts) - n_fit} fitted later -> {out}")
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    for b in (sys.argv[1:] or list(D.BOARDS)):
        fab(b)
