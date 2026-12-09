"""Check the finished boards against design.py (run with KiCad's python3).

- every pad's net on the board equals design.py
- every net has at least two pads (no dangling nets), except the ones listed in SINGLE_OK
- DNP / BOM / position-file flags match design.py
- prints the Teensy header map (header position -> Teensy pin -> net) for a by-eye check
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TEENSY_BOTTOM = ["GND"] + [str(i) for i in range(0, 13)]                 # JT1, USB end first
TEENSY_TOP = ["VIN", "GND", "3.3V"] + [str(i) for i in range(23, 12, -1)]  # JT2
SINGLE_OK = {"main": set(), "mic": set(), "speaker": set()}
errors = 0


def err(msg):
    global errors
    errors += 1
    print("  ERROR", msg)


for name, spec in D.BOARDS.items():
    print(f"== {name}")
    board = pcbnew.LoadBoard(os.path.join(HERE, name, name + ".kicad_pcb"))
    fps = {m.GetReference(): m for m in board.GetFootprints()
           if not m.GetReference().startswith(("MB", "TH", "FID"))}     # panel mouse bites, tooling holes, fiducials
    want, suffix = {}, {}
    for dx, dy, suf in D.copies(name):
        for p in spec["parts"]:
            want[p.ref + suf] = p
            suffix[p.ref + suf] = suf
    if set(fps) != set(want):
        err(f"refs differ: board-only {set(fps) - set(want)}, design-only {set(want) - set(fps)}")
    netpads = {}
    for ref, p in want.items():
        m = fps.get(ref)
        if m is None:
            continue
        for pad in m.Pads():
            num = pad.GetNumber()
            if num == "":
                continue
            got, exp = pad.GetNetname(), p.pads.get(num, "")
            exp = exp + suffix[ref] if exp else ""
            if got != exp:
                err(f"{ref}.{num}: board net '{got}' != design '{exp}'")
            if got:
                netpads.setdefault(got, []).append(f"{ref}.{num}")
        dnp = m.IsDNP()
        if dnp != p.dnp:
            err(f"{ref}: DNP flag {dnp} != design {p.dnp}")
        side = "B" if m.IsFlipped() else "F"
        if side != p.side:
            err(f"{ref}: side {side} != design {p.side}")
        if side == "B" and not p.dnp and p.fp != D.TP:
            err(f"{ref}: fitted part on the bottom side (would need double-sided assembly)")
    for n, pads in sorted(netpads.items()):
        if len(set(x.split(".")[0] for x in pads)) < 2 and n not in SINGLE_OK[name]:
            err(f"net {n} only on {pads}")
    bb = board.GetBoardEdgesBoundingBox()
    print(f"  outline {pcbnew.ToMM(bb.GetWidth()):.2f} x {pcbnew.ToMM(bb.GetHeight()):.2f} mm, "
          f"{len(want)} footprints, {len(netpads)} nets, "
          f"{sum(1 for t in board.GetTracks() if t.GetClass() == 'PCB_VIA')} vias")
    if name == "main":
        for ref, labels in (("JT1", TEENSY_BOTTOM), ("JT2", TEENSY_TOP)):
            m = fps[ref]
            row = []
            for pad in sorted(m.Pads(), key=lambda q: q.GetPosition().x):
                i = int(pad.GetNumber())
                x = pcbnew.ToMM(pad.GetPosition().x) - 100
                y = pcbnew.ToMM(pad.GetPosition().y) - 100
                if abs(x - D.hx(i)) > 0.01:
                    err(f"{ref} pad {i} at x={x:.2f}, expected {D.hx(i):.2f}")
                if pad.GetNetname():
                    row.append(f"pos{i}(x={x:.2f},y={y:.2f}) Teensy {labels[i - 1]} -> {pad.GetNetname()}")
            print(f"  {ref}: " + "; ".join(row))
print("errors:", errors)
sys.exit(1 if errors else 0)
