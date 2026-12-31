# Ordering the v2 boards in India (boards made and assembled locally, mics and speakers fitted by hand)

> **Not chosen (2026-12-10):** LionCircuits quoted ₹12,831.84 + GST + shipping for the main board alone (₹3,500 engineering, ₹1,840 assembly, ₹6,691.84 parts, ₹800 PCBs), more than JLC shipped to India. The plan is [ORDER.md](ORDER.md). Kept as a fallback.

In this route, an Indian PCB house makes and assembles the three boards **without** the 4 mics and 4 speakers. The mics and speakers are bought from DigiKey and soldered afterwards by a local SMD rework shop. The JLC route ([ORDER.md](ORDER.md)) remains the alternative.

All files are in `v2/pcb/fab_india/<board>/` (regenerate with `python3 v2/pcb/fab_india.py`):

| File | What it is |
|---|---|
| `<board>_gerbers.zip` | Gerbers + Excellon drill files. Same as the JLC set, minus JLC's order-number placeholder text |
| `<board>_bom.csv` | Bill of materials with manufacturer part numbers. Mics and speakers are listed as **DO NOT FIT** |
| `<board>_cpl.csv` | Pick-and-place (centroid) file: package centre in mm, KiCad / IPC-7351 rotation, all top side |
| `<board>_values.pdf` | Assembly drawing: every part labelled with its reference and value. Pads with no label stay empty |

## 1. Boards and assembly (Indian PCB house)

Candidates that take Gerber + BOM + pick-and-place uploads: LionCircuits, PCB Power, Zbotic, Indian Hobby Center. Get two quotes; ask each whether they can **source all parts** (turnkey). If they can't get the ICs or JST connectors, buy those from DigiKey India and send them as customer-supplied parts.

| | Main board | Mic panel | Speaker panel |
|---|---|---|---|
| Size | 66 × 20 mm | 32 × 30 mm (2 boards of 22 × 7 mm with rails and mouse bites) | 32 × 30 mm (same) |
| Layers | 2 | 2 | 2 |
| Thickness | 1.6 mm | **0.8 mm** (the mic's sound hole runs through the board) | 0.8 mm |
| Finish | Lead-free HASL or ENIG | Lead-free HASL or ENIG | Lead-free HASL or ENIG |
| PCB qty / assembled qty | 5 / 2 | 5 / 2 panels | 5 / 2 panels |
| Parts fitted by the assembler | 46 (all) | C1, C2, J1 (first board of the panel only) | J1 (first board only) |

Design rules (all boards): 0.15 mm minimum track and gap, 0.3 mm minimum hole, 0.5 mm minimum via, 0.3 mm copper to edge. These are standard capabilities; confirm 0.8 mm thickness when uploading.

**Notes for the assembler** (paste into the order remark):
- `Do not fit M1, M2 (mic panel) and SP1, SP2 (speaker panel): they are fitted later by hand. Only the first board of each mic/speaker panel is assembled; the second board stays bare. Unlabelled pads are intentionally empty (DNP).`
- `JT1, JT2 are through-hole 1x14 female sockets, 8.5 mm tall (the height matters: a chip sits under the module that plugs in).`
- `C5, C6 (2.2 nF) and the mic-board C1, C2 (100 nF 1206) must be C0G/NP0.`
- `Mic and speaker boards: keep the small holes under M1, M2, SP1, SP2 free of solder and flux.`

Orientation check before soldering (board drawn with the Teensy sockets on the left, as in `main_values.pdf`):
- **U1** (PCM5102A, TSSOP-20): pin 1 at the **lower-right** corner.
- **U2** (OPA4350, SOIC-14): pin 1 at the **lower-left** corner, next to the silkscreen triangle.
- **J1, J2**: cable opening towards the right-hand board edge.

## 2. Parts from DigiKey

| Part | MPN | Qty | Notes |
|---|---|---|---|
| MEMS microphone | Knowles **SPH0641LU4H-1** | 4 (+2 spare) | 2 per board, 2 boards |
| MEMS speaker | USound **UA-C0503-3T** (DigiKey 2000-UA-C0503-3T-ND) | 4 (+1 spare) | 2 per board, 2 boards. DigiKey India listed ₹996.41 each, 86 in stock (2026-12-10) |
| Low-temp solder paste | Sn42Bi58 (e.g. Chip Quik SMDLTLFP) | 1 syringe | for the speakers. Rework shops rarely stock it |
| Mic cable | JST **A06SR06SR30K152A** (6-pin, 152 mm) | 2 | not …152**B**: it tested as pin 1 to pin 6 between these boards (31 Dec 2026) |
| Speaker cable | JST **A04SR04SR30K305B** (4-pin, 305 mm) | 2 | probably pin 1 to pin 4 (untested); fine for speakers. …305**A** for pin 1 to pin 1 |
| Teensy 4.0 with male pins soldered | — | 1 | plugs into JT1/JT2 |

Spare mics and speakers cover a part lost or damaged during hand soldering.

## 3. Hand soldering the mics and speakers (rework shop)

Give the shop the bare-but-assembled mic and speaker boards, the parts, the paste, and these rules:

**Mics (M1, M2 on the mic board):**
- LGA part with pads underneath and a sound hole in the middle of the bottom. Hot air or preheater + hot air, normal lead-free solder (rated for a 260 °C reflow).
- Pin 1 dot: **lower-right** of each mic with the connector at the top of the board.
- Keep solder and flux out of the sound hole. **No washing, no ultrasonic cleaning.**

**Speakers (SP1, SP2 on the speaker board):**
- **Low-temp paste only** (Sn42Bi58, melts at 138 °C). Board **below 200 °C**; datasheet limits: peak ≤ 200 °C for ≤ 20 s, ≤ 120 s above 157 °C.
- **Narrow pad (+) on the left, wide rounded pad (−) on the right**, connector at the top. The silkscreen dot and the mark on the speaker's lid are the (−) side.
- Keep paste and flux off the 1.5 mm vent hole. No washing.
- Afterwards, a thin bead of glue around each speaker's edge (airtight seal; the back vents only through the hole).
- Do not use leaded solder near these joints (lead + bismuth gives a joint that melts near 96 °C).

**Checks after soldering (multimeter):** mic board J1: no short from pin 1 (VDD), 3 (CLK), 5, 6 (DATA) to GND (pins 2, 4) or to each other; each speaker ≈ 7–11 nF across its J1 pins, no short.
