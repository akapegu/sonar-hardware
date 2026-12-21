# v2 PCB review (2026-12-09)

**2026-12-19 follow-up** — KiCad 10.0.8 and the netlist check passed again. The original review below predates the [final assembly plan](ORDER.md), [revised frame](../cad/README.md) and [updated clock check](../README.md#10-bring-up-tests-in-order). The order uses lead-free HASL and local transducer fitting. Treat the simulated clock undershoot as unresolved until measured.

What was built, how, what was checked, and what still needs a human look. The spec is `v2/README.md` section 4. Where the boards differ from it, the deviation is listed below and the README has been updated.

## How the boards are made

```
design.py ──► build.py place ──► Freerouting (autorouter) ──► build.py finish ──► DRC ──► check.py ──► fab.py
 netlist,      KiCad board:        all nets except one          GND pours both       kicad-cli   every pad   Gerbers, BOM,
 values,       outline, parts,     hand-locked clock route      layers, stitching                vs netlist  CPL, PDFs, renders
 LCSC, x/y     nets, rules                                      vias
```

- One file, [design.py](design.py), holds every part: value, footprint, LCSC number, DNP flag, pad → net map and position. Everything else is generated from it.
- Run `v2/pcb/route.sh main|mic|speaker`, then `check.py` and `fab.py` (tools: KiCad 10, Java and Freerouting 2.6 in `v2/local/tools/`).
- Freerouting is not deterministic, so a rerun gives a different (equally valid) routing. The committed `.kicad_pcb` files are what gets ordered.
- Custom footprints ([footprints.py](footprints.py)) for the speaker (two arc pads, vent hole) and the mic (5 pads, GND ring, port hole). Both are drawn from the datasheet land-pattern figures and were compared against them visually.

## Results

| Board | Size | Copper | DRC errors | Unconnected | check.py | Fitted parts / BOM lines |
|---|---|---|---|---|---|---|
| Main | 66 × 20 mm, 1.6 mm | 2 layers, GND pour both sides | 0 | 0 | 0 errors | 46 / 17 |
| Mic panel | 32 × 30 mm (2 boards of 22 × 7), 0.8 mm | 2 layers, GND pour both sides | 0 | 0 | 0 errors | 10 / 3 |
| Speaker panel | 32 × 30 mm (2 boards of 22 × 7), 0.8 mm | 2 layers (no GND net) | 0 | 0 | 0 errors | 6 / 2 |

The remaining DRC **warnings** are cosmetic: silkscreen clipped by pads or the board edge, which JLC trims automatically, and footprint-library-table notices.

`check.py` reloads each finished board and compares every pad's net with `design.py`. It also checks that no net has only one part on it, that DNP flags and board sides match, and that no fitted part is on the bottom (assembly is one-sided). Its Teensy header map, generated from the board:

| Header position (USB end = 1) | Teensy pin | Net |
|---|---|---|
| bottom row 1 | GND | GND |
| bottom row 4 / 5 / 6 | 2 / 3 / 4 | I2S_DIN / I2S_LRCK / I2S_BCK |
| bottom row 8 | 6 | PDM_DATA2 |
| bottom row 10 | 8 | PDM_DATA1 |
| top row 1 / 2 / 3 | VIN / GND / 3.3V | +5V / GND / +3V3 |
| top row 6 | 21 | PDM_CLK_RAW (→ R20 33 Ω → PDM_CLK) |

This matches README section 4 / 6. The row assignment itself (which physical row is GND, 0, 1 …) comes from the PJRC pinout card. The paper check in [ORDER.md](ORDER.md) confirms it against a real Teensy (done 2026-12-09: USB end and pin labels match).

## Board 1 (main) against the README

| README item | As built | |
|---|---|---|
| U1 PCM5102A pin table (20 pins, incl. DEMP/FLT/SCK/FMT to GND, XSMT pull-up) | Identical, pin by pin (`U1_NETS` in design.py) | ✓ |
| DAC decoupling "within 2 mm of their pins" | 100 nF caps: C2 1.06 mm, C8 0.57 mm, C10 0.75 mm, C12 0.90 mm; C3 (CAPP/CAPM) 0.58 mm. Bulk caps 0.9–4.1 mm | ✓ |
| DAC output filter 470 Ω / 2.2 nF C0G | R1/C5, R2/C6 | ✓ |
| FB1 ferrite + RFB1 0 Ω DNP in parallel | FB1 top; RFB1 on the bottom, same position, DNP | ✓ |
| U2 OPA4350 pinout, buffer + inverter per channel, VMID 10k/10k + 10 µF | Identical (`U2_NETS`); C14 100 nF 0.72 mm from pin 4 | ✓ |
| R9/R10/R14/R15 47 Ω "right at the op-amp outputs" | 0.75–0.85 mm from the output pins | ✓ |
| R9B/R10B/R14B/R15B 0 Ω fitted, R18/R19 0 Ω fitted | Yes | ✓ |
| C18/C19 22 pF DNP, Zobels R16+C20 / R17+C21 DNP | Yes. The Zobels are on the bottom side (DNP) | ✓ |
| Bias: RB1–RB4 1 MΩ DNP, boost (TPS61040 + 10 µH + diode + divider), RC filter, VBIAS test pad | All DNP, on the **bottom** under the USB end (boost) and next to the connectors (RB). Divider 1 M / 140 k → 10.0 V | ✓ (placement differs: bottom side) |
| R20 33 Ω at Teensy pin 21 | 3 mm from the pin | ✓ |
| R21 / R22 0 Ω on the data lines | **Removed**: the mic drives DATA, so a series resistor at the Teensy end does nothing | deviation |
| J1 mic / J2 speaker pinout | Identical. Both at the right edge, cable opening facing outward | ✓ |
| 17 test pads | TP1–TP17 on the bottom (the Teensy covers the top) | ✓ |
| "Keep PDM_CLK away from DAC_L/DAC_R" | Clock hand-routed along the top edge on the bottom layer and locked before autorouting. Closest approach to any analog net: 3.1 mm (to OUTR). The first autorouted version had 4.4 mm of clock running 0.75 mm from DAC_L; that was fixed | ✓ |
| "2 layers with a solid GND pour on the bottom" | GND poured on **both** layers with 50 stitching vias. The bottom pour is **not solid**: the autorouter put ≈ 650 mm of track on the bottom (≈ 590 mm on top), 105 vias | ⚠ see risk 1 |
| Board size "~36 × 18 mm" | **66 × 20 mm**. Under the Teensy there is room for the DAC section only, unless parts go on both sides (two-sided assembly costs more) | deviation |

## Boards 2 and 3 against the README

| Item | As built | |
|---|---|---|
| Mic pins: 1 DATA, 2 SELECT → GND, 3 GND (ring), 4 CLK, 5 VDD | Yes; M1 → DATA1, M2 → DATA2 | ✓ |
| 100 nF C0G within 1 mm of each mic | 0.81 mm (pad to pad). **1206** (C97946): 100 nF C0G isn't stocked smaller | ✓ (size differs) |
| Sound hole under each mic port | 0.5 mm non-plated hole at the port centre, inside the GND ring | ✓ |
| Mic clock R1 0 Ω | **Removed** (series R belongs at the source, which is R20) | deviation |
| 15 mm mic / speaker spacing | 3.5 mm and 18.5 mm on a 22 mm board | ✓ |
| Speaker pads: (+) narrow arc, (−) wide arc, Ø4.85 outline, mark over (−) | Pad 1 (+) → SPKxP, pad 2 (−) → SPKxN; silk circle Ø4.85; silk dot beside (−) | ✓ |
| Back-vent hole > 1.2 mm inside the 2.4 mm opening | 1.5 mm non-plated hole at the speaker centre | ✓ |
| Speaker board ENIG, low-temp paste | In ORDER.md (Standard PCBA + remark) | ✓ |
| Board 22 × 7 mm | Yes, delivered as a 2-up panel with rails, mouse bites, fiducials and tooling holes | ✓ |

On the speaker board **SP1 is on the right** (connector at the top) so that J1 pins 1–2 reach it without a crossing. Remember this when mounting: SP1 = SPK1 = DAC left channel.

## Simulations added for this order

See README section 9 ("Extra checks"):
- speaker 7–11 nF: fine at every value
- power-up: one slow 2.4 V pulse, harmless
- bias option: −0.3 dB
- mic clock over the real 75 mm + 152 mm path: R20 = 33 Ω keeps edges at the mics within 1.1–2.2 ns with the Teensy's default pad drive

## Risks and what a human should look at

1. **Autorouted layout.** It is complete and DRC-clean, but not what a careful hand layout would look like. Long signal runs on the bottom layer cut the bottom GND plane into pieces, and the return paths under the DAC are not ideal. For a prototype at these frequencies (≤ 12 MHz digital, ≤ 100 kHz analog) this is very likely fine. If you have time, open `main/main.kicad_pcb` in KiCad and tidy the DAC area (U1 to U2) by hand, then rerun DRC and `fab.py`.
2. **Rotations in JLC's placement preview.** The CPL file carries KiCad rotations. JLC's own footprints sometimes use a different zero (SOIC/TSSOP and connectors most often). [ORDER.md](ORDER.md) lists what each part must look like in the preview.
3. **Hand-made footprints** (mic, speaker). They are the parts most likely to be wrong, and they can't be reworked once reflowed. They follow the datasheet land patterns; compare `fab/mic/mic_top.png` and `fab/speaker/speaker_top.png` with the datasheet figures once more before paying.
4. **Teensy row orientation.** Resolved 2026-12-09: the user checked the USB end and pin labels against the PJRC card. Row spacing (15.24 mm, 2.54 mm pitch) is set by the design.
5. **Standard PCBA size for the speaker panel.** JLC lists 70 × 70 mm as the Standard minimum but says it adds rails to smaller boards. Our panel has rails; confirm in the order form or their chat.
6. **No KiCad schematic.** The netlist source is `design.py`. The human-readable schematic is the SVG set in `v2/schematics/`, and `check.py` replaces ERC for net integrity. If you want a real `.kicad_sch` (for editing in KiCad's schematic editor), it can be generated from `design.py` later; the PCB doesn't depend on it.
7. **Frame CAD (superseded by the fit revision).** The temple housing must fit 66 × 20 mm plus the Teensy on 8.5 mm sockets (≈ 15 mm total height). The rim pockets must fit 22 × 7 mm boards, and the frame must leave air behind the speaker vents and the mic holes.
8. **Mic clock overshoot.** In the worst simulated corner (stiff 25 Ω driver, 150 Ω cable, light 8 pF load) the clock at the mic peaks at 4.6 V and dips to −1.3 V, within the 5.0 V maximum but beyond the −0.3 V minimum (the model does not establish safe clamping). Look at it with a scope at bring-up; the fixes are R20 up to 47 Ω, or a weaker pad drive (DSE) in firmware.
