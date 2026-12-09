"""Build the three v2 boards from design.py with KiCad's pcbnew (run with KiCad's own python3).

  KP=~/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
  $KP v2/pcb/build.py place  main|mic|speaker     # board outline, parts, nets, rules  -> <b>/<b>_placed.kicad_pcb + .dsn
  $KP v2/pcb/build.py finish main|mic|speaker     # import Freerouting .ses, GND pours, stitching -> <b>/<b>.kicad_pcb

route.sh runs the whole chain (place, Freerouting, finish, DRC, fab outputs).
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FPROOT = os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
OX, OY = 100.0, 100.0          # board origin on the KiCad page
MM = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(MM(OX + x), MM(OY + y))


def load_fp(name):
    lib, fp = name.split(":")
    path = os.path.join(HERE, "sonar.pretty") if lib == "sonar" else os.path.join(FPROOT, lib + ".pretty")
    m = pcbnew.FootprintLoad(path, fp)
    if m is None:
        raise SystemExit("footprint not found: " + name)
    m.SetFPID(pcbnew.LIB_ID(lib, fp))
    return m


def net(board, name, cache):
    if not name:
        return None
    if name not in cache:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        cache[name] = ni
    return cache[name]


def outline(board, w, h, r=0.5):
    """Rectangle with rounded corners on Edge.Cuts."""
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
        board.Add(s)

    def arc(c, start, mid, end):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*start), P(*mid), P(*end))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
        board.Add(s)

    k = r * (1 - 0.7071067811865476)
    seg((r, 0), (w - r, 0)); seg((w, r), (w, h - r)); seg((w - r, h), (r, h)); seg((0, h - r), (0, r))
    arc(None, (w - r, 0), (w - k, k), (w, r))
    arc(None, (w, h - r), (w - k, h - k), (w - r, h))
    arc(None, (r, h), (k, h - k), (0, h - r))
    arc(None, (0, r), (k, k), (r, 0))


def _text(board, s, x, y, layer, size=0.8, thick=0.15, rot=0, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(thick))
    t.SetTextAngleDegrees(rot)
    t.SetMirrored(mirror)
    board.Add(t)


def rules(board, thick):
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(MM(thick))
    ds.m_TrackMinWidth = MM(0.15)
    ds.m_MinClearance = MM(0.15)
    ds.m_ViasMinSize = MM(0.5)
    ds.m_MinThroughDrill = MM(0.3)
    ds.m_ViasMinAnnularWidth = MM(0.1)
    ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_HoleToHoleMin = MM(0.25)
    ds.m_HoleClearance = MM(0.25)
    ds.m_SolderMaskMinWidth = MM(0)
    ds.m_MinSilkTextHeight = MM(0.6)
    ns = ds.m_NetSettings
    dflt = ns.GetDefaultNetclass()
    dflt.SetClearance(MM(0.2))
    dflt.SetTrackWidth(MM(0.2))
    dflt.SetViaDiameter(MM(0.6))
    dflt.SetViaDrill(MM(0.3))
    pwr = pcbnew.NETCLASS("Power")
    pwr.SetClearance(MM(0.2))
    pwr.SetTrackWidth(MM(0.4))
    pwr.SetViaDiameter(MM(0.6))
    pwr.SetViaDrill(MM(0.3))
    ns.SetNetclass("Power", pwr)
    for n in D.POWER_NETS:
        ns.SetNetclassPatternAssignment(n, "Power")
        ns.SetNetclassPatternAssignment(n + "_*", "Power")


def place(name):
    spec = D.BOARDS[name]
    out = os.path.join(HERE, name)
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, name + "_placed.kicad_pcb")
    board = pcbnew.NewBoard(fn)
    board.SetCopperLayerCount(2)
    rules(board, spec["thick"])
    if spec["panel"]:
        panel_frame(board, name)
    else:
        outline(board, spec["w"], spec["h"])
    nets = {}
    for (dx, dy, suf), p in [(c, p) for c in D.copies(name) for p in spec["parts"]]:
        m = load_fp(p.fp)
        m.SetReference(p.ref + suf)
        m.SetValue(p.value)
        board.Add(m)
        m.SetPosition(P(p.x + dx, p.y + dy))
        m.SetOrientationDegrees(p.rot)
        if p.side == "B":
            m.Flip(m.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        attrs = m.GetAttributes()
        if p.dnp:
            attrs |= pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES
        if p.fp == D.TP:
            attrs |= pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES
        m.SetAttributes(attrs)
        # references live on the fab layer (assembly drawing); silkscreen stays clean
        ref = m.Reference()
        ref.SetLayer(pcbnew.B_Fab if p.side == "B" else pcbnew.F_Fab)
        ref.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
        ref.SetTextThickness(MM(0.08))
        m.Value().SetVisible(False)
        pads_seen = set()
        for pad in m.Pads():
            num = pad.GetNumber()
            if num == "":
                continue
            if num not in p.pads:
                raise SystemExit(f"{name}: {p.ref} pad {num} has no net entry")
            pads_seen.add(num)
            n = net(board, p.pads[num] + suf if p.pads[num] else "", nets)
            if n is not None:
                pad.SetNet(n)
        missing = set(p.pads) - pads_seen
        if missing:
            raise SystemExit(f"{name}: {p.ref} net map names pads not in footprint: {missing}")
        m.SetLocked(False)
    if name == "main":
        fixed_routes(board, nets)
    for dx, dy, suf in D.copies(name):
        labels(board, name, spec, dx, dy)
        edge_keepout(board, spec["w"], spec["h"], dx, dy)
    for m in board.GetFootprints():          # solid (not thermal) pour connection on through-hole GND pins
        for pad in m.Pads():
            if pad.GetNetname().split("_")[0] == "GND" and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pcbnew.SaveBoard(fn, board)
    pcbnew.ExportSpecctraDSN(board, os.path.join(out, name + ".dsn"))
    print(f"{name}: {len(spec['parts'])} parts x {len(D.copies(name))} copies, {len(nets)} nets -> {fn}")


def fixed_routes(board, nets):
    """Hand route, locked before autorouting: PDM_CLK from R20 to J1 pin 3 along the top edge on the bottom layer,
    well away from the DAC outputs. It drops through the header row between Teensy positions 7 and 8."""
    clk = nets["PDM_CLK"]
    r20 = board.FindFootprintByReference("R20").FindPadByNumber("2").GetPosition()
    j1 = board.FindFootprintByReference("J1").FindPadByNumber("3").GetPosition()
    xr, yr = pcbnew.ToMM(r20.x) - OX, pcbnew.ToMM(r20.y) - OY
    xj, yj = pcbnew.ToMM(j1.x) - OX, pcbnew.ToMM(j1.y) - OY
    xg = (D.hx(7) + D.hx(8)) / 2          # gap between header pins 7 and 8
    xd = xj - 1.65                        # down-leg x, left of the J1 pads
    yt = 0.9                              # top-edge lane (edge keepout ends at 0.45, header pads start at 1.53)
    top = [((xr, yr), (xg, yr))]
    bot = [((xg, yr), (xg, yt)), ((xg, yt), (xd, yt)), ((xd, yt), (xd, yj))]
    top2 = [((xd, yj), (xj, yj))]
    for segs, layer in ((top, pcbnew.F_Cu), (bot, pcbnew.B_Cu), (top2, pcbnew.F_Cu)):
        for a, c in segs:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(P(*a)); t.SetEnd(P(*c))
            t.SetWidth(MM(0.2)); t.SetLayer(layer); t.SetNet(clk); t.SetLocked(True)
            board.Add(t)
    for x, y in ((xg, yr), (xd, yj)):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(P(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(clk); v.SetLocked(True)
        board.Add(v)


def labels(board, name, spec, dx=0.0, dy=0.0):
    w, h = spec["w"], spec["h"]
    F, B = pcbnew.F_SilkS, pcbnew.B_SilkS

    def text(board, s, x, y, *a, **k):
        _text(board, s, x + dx, y + dy, *a, **k)
    if name == "main":
        text(board, "SONAR v2 MAIN", 55.0, 10.0, B, 0.7, 0.14, rot=90, mirror=True)
        text(board, "JLCJLCJLCJLC", 45.0, 7.3, B, 0.8, 0.15, mirror=True)      # JLC order-number location
        text(board, "USB", 1.6, 10.0, F, 0.8, 0.15, rot=90)
        text(board, "SPK", w - 3.5, 5.0, B, 0.8, 0.15, rot=90, mirror=True)
        text(board, "MIC", w - 3.5, 14.7, B, 0.8, 0.15, rot=90, mirror=True)
        for p in spec["parts"]:
            if p.fp == D.TP:
                lab = p.value.replace("PDM_", "").replace("I2S_", "").replace("DATA", "D")
                text(board, lab, p.x, p.y + 1.15, B, 0.6, 0.12, mirror=True)
    elif name == "mic":
        text(board, "MIC v2", 11.0, 6.45, B, 0.6, 0.12, mirror=True)
        text(board, "M1", 3.5, 0.75, F, 0.6, 0.12)
        text(board, "M2", 18.5, 0.75, F, 0.6, 0.12)
        for p in spec["parts"]:
            if p.fp == D.TP:
                text(board, p.value.replace("DATA", "D"), p.x, p.y + 1.1, B, 0.6, 0.12, mirror=True)
    elif name == "speaker":
        text(board, "SPK v2", 11.0, 6.45, B, 0.6, 0.12, mirror=True)
        text(board, "SP2", 7.0, 6.3, F, 0.6, 0.12)
        text(board, "SP1", 15.0, 6.3, F, 0.6, 0.12)


def edge_keepout(board, w, h, dx=0.0, dy=0.0, d=0.45):
    """No tracks or vias within d of the board edge (both layers), so the autorouter keeps copper-to-edge >= 0.3 mm."""
    for (x0, y0, x1, y1) in [(0, 0, w, d), (0, h - d, w, h), (0, 0, d, h), (w - d, 0, w, h)]:
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowZoneFills(False)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(ls)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            ol.Append(MM(OX + x + dx), MM(OY + y + dy))
        board.Add(z)


def rect_poly(x0, y0, x1, y1):
    s = pcbnew.SHAPE_POLY_SET()
    s.NewOutline()
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        s.Append(MM(OX + x), MM(OY + y))
    return s


def npth(board, ref, x, y, d):
    m = pcbnew.FOOTPRINT(board)
    m.SetReference(ref)
    m.Reference().SetVisible(False)
    m.Value().SetVisible(False)
    pad = pcbnew.PAD(m)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I(MM(d), MM(d)))
    pad.SetDrillSize(pcbnew.VECTOR2I(MM(d), MM(d)))
    pad.SetLayerSet(pad.UnplatedHoleMask())
    m.Add(pad)
    m.SetPosition(P(x, y))
    m.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
    board.Add(m)


def panel_frame(board, name):
    """Frame + boards + mouse-bite tabs as one Edge.Cuts region; fiducials and tooling holes on the rails."""
    spec, pn = D.BOARDS[name], D.PANEL
    W, H = D.fab_size(name)
    w, h = spec["w"], spec["h"]
    outline(board, W, H, r=1.0)
    win = rect_poly(pn["side"], pn["rail"], W - pn["side"], H - pn["rail"])
    k = 0
    for dx, dy, suf in D.copies(name):
        win.BooleanSubtract(rect_poly(dx, dy, dx + w, dy + h))
        ym = dy + h / 2
        for x0, x1 in ((pn["side"], dx), (dx + w, W - pn["side"])):
            win.BooleanSubtract(rect_poly(x0, ym - pn["tab"] / 2, x1, ym + pn["tab"] / 2))
        for xe in (dx, dx + w):          # mouse bites on the board edge line
            for j in range(5):
                k += 1
                npth(board, f"MB{k}", xe, ym - 1.8 + 0.9 * j, 0.6)
    for i in range(win.OutlineCount()):
        ol = win.Outline(i)
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_POLY)
        sp = pcbnew.SHAPE_POLY_SET()
        sp.AddOutline(ol)
        sh.SetPolyShape(sp)
        sh.SetFilled(False)
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetWidth(MM(0.1))
        board.Add(sh)
    for i, (x, y) in enumerate([(2.5, 2.5), (W - 2.5, 2.5), (2.5, H - 2.5), (W - 2.5, H - 2.5)]):
        npth(board, f"TH{i + 1}", x, y, 1.152)
    for i, (x, y) in enumerate([(7.0, 2.5), (W - 7.0, 2.5), (7.0, H - 2.5)]):
        m = load_fp("Fiducial:Fiducial_1mm_Mask2mm")
        m.SetReference(f"FID{i + 1}")
        m.Reference().SetVisible(False)
        m.SetPosition(P(x, y))
        board.Add(m)
    _text(board, "SONAR v2 " + name.upper(), W / 2 + 2, H - 2.5, pcbnew.F_SilkS, 0.8, 0.15)
    _text(board, "JLCJLCJLCJLC", W / 2, 2.5, pcbnew.F_SilkS, 0.8, 0.15)      # JLC order-number location


def zone(board, netname, layer, w, h, dx=0.0, dy=0.0, inset=0.0):
    nets = board.GetNetsByName()
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(nets[netname])
    z.SetLocalClearance(MM(0.25))
    z.SetMinThickness(MM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.25))
    z.SetThermalReliefSpokeWidth(MM(0.3))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in [(inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset)]:
        ol.Append(MM(OX + x + dx), MM(OY + y + dy))
    board.Add(z)
    return z


def stitch(board, w, h, dx=0.0, dy=0.0, gname="GND", pitch=2.0):
    """GND vias on a grid wherever both pours are solid around the spot (checked after a fill)."""
    gnd = board.GetNetsByName()[gname]
    zones = [z for z in board.Zones() if z.GetNetname() == gname and not z.GetIsRuleArea()]
    added = 0
    holes = [v.GetPosition() for v in board.GetTracks() if v.GetClass() == "PCB_VIA"]
    holes += [p.GetPosition() for p in board.GetPads() if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)]
    r = MM(0.3 + 0.25)          # via radius + margin that must be inside both fills
    y = 0.9
    while y < h - 0.8:
        x = 0.9
        while x < w - 0.8:
            c = P(x + dx, y + dy)
            ok = all((c.x - hp.x) ** 2 + (c.y - hp.y) ** 2 > MM(1.2) ** 2 for hp in holes)
            for z in zones if ok else []:
                fill = z.GetFilledPolysList(z.GetLayer())
                for ox, oy in [(0, 0), (r, 0), (-r, 0), (0, r), (0, -r)]:
                    if not fill.Contains(pcbnew.VECTOR2I(c.x + ox, c.y + oy)):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(c)
                v.SetWidth(MM(0.6))
                v.SetDrill(MM(0.3))
                v.SetNet(gnd)
                board.Add(v)
                holes.append(c)
                added += 1
            x += pitch
        y += pitch
    return added


def finish(name):
    spec = D.BOARDS[name]
    out = os.path.join(HERE, name)
    board = pcbnew.LoadBoard(os.path.join(out, name + "_placed.kicad_pcb"))
    ses = os.path.join(out, name + ".ses")
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise SystemExit("SES import failed: " + ses)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK" and t.GetWidth() < MM(0.15):   # autorouter necks between fine-pitch pads
            t.SetWidth(MM(0.15))
    nets = board.GetNetsByName()
    cps = [c for c in D.copies(name) if "GND" + c[2] in nets]
    if cps:
        zs = []
        for dx, dy, suf in cps:
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                z = zone(board, "GND" + suf, layer, spec["w"], spec["h"], dx, dy)
                if spec["panel"]:     # 0.8 mm small boards: solid pad connections (no starved thermals on 1 mm pitch)
                    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
                zs.append(z)
        filler = pcbnew.ZONE_FILLER(board)
        filler.Fill(board.Zones())
        n = sum(stitch(board, spec["w"], spec["h"], dx, dy, "GND" + suf, pitch=1.27) for dx, dy, suf in cps)
        for z in zs:
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        filler.Fill(board.Zones())
        print(f"{name}: {n} stitching vias")
    if name == "main":       # Teensy pin names on the fab layer (assembly drawing), for the paper check in ORDER.md
        for i in range(1, 15):
            bot = (["GND"] + [str(k) for k in range(0, 13)])[i - 1]
            top = (["VIN", "GND", "3V3"] + [str(k) for k in range(23, 12, -1)])[i - 1]
            _text(board, bot, D.hx(i), D.ROW_B + 1.75, pcbnew.F_Fab, 0.6, 0.1)
            _text(board, top, D.hx(i), D.ROW_T - 1.75, pcbnew.F_Fab, 0.6, 0.1)
        _text(board, "Teensy 4.0, components up, USB here", 9.0, 3.9, pcbnew.F_Fab, 0.6, 0.1)
    fn = os.path.join(out, name + ".kicad_pcb")
    pcbnew.SaveBoard(fn, board)
    print("saved", fn)


if __name__ == "__main__":
    cmd, which = sys.argv[1], sys.argv[2]
    {"place": place, "finish": finish}[cmd](which)
