# Ordering the v2 boards from JLCPCB

> **Plan (decided 2026-12-10):** JLC makes and assembles all three boards **except the 4 mics and 4 speakers**, and ships to India. The mics and speakers are bought from DigiKey and soldered by a local SMD rework shop (section "Hand-fitted parts" below). An all-India alternative (LionCircuits etc.) is in [ORDER_INDIA.md](ORDER_INDIA.md); it was quoted higher (about ₹15,000 for the main board alone) and not chosen.

Three boards, three items in one JLC cart. All files are in `v2/pcb/fab/<board>/`.

| Cart item | Upload (Gerber) | BOM | CPL (placement) | PCBA type |
|---|---|---|---|---|
| A1 Main board | `fab/main/main_gerbers.zip` | `main_bom.csv` | `main_cpl.csv` | Economic |
| A2 Mic panel | `fab/mic/mic_gerbers.zip` | `mic_bom.csv` | `mic_cpl.csv` | Economic, **C1, C2, J1 only** (mics by hand) |
| B Speaker panel | `fab/speaker/speaker_gerbers.zip` | `speaker_bom.csv` | `speaker_cpl.csv` | Economic, **J1 only** (speakers by hand) |

Each folder also has `*_top.png` / `*_bottom.png` renders and an assembly drawing PDF (part references), to compare with JLC's previews.

## Before you start: one paper check (5 minutes). Done 2026-12-09 (orientation and pin labels checked against the PJRC card, on screen)

Print `fab/main/main_assembly_top.pdf` at **100 %** (no "fit to page"). Lay your Teensy 4.0 on it, USB end at the "USB" mark and components facing up:
- the Teensy's 14 + 14 pins should sit on the two header rows;
- the row along the **bottom** of the drawing should be the Teensy's **GND, 0, 1, 2 … 12** row, and the top row **VIN, GND, 3.3V, 23 … 13**.

If the rows are swapped, stop: the board would be wired to the wrong Teensy pins. (The scripts were checked against the PJRC pinout card, but this is the one mistake that no software check can catch.)

## A1: Main board

**PCB settings**
- Base material FR-4, **2 layers**, size is read from the file (66 × 20 mm), PCB qty **5**
- Delivery format: Single PCB
- PCB thickness **1.6 mm**, colour green (any), surface finish **LeadFree HASL** (ENIG also fine). The form now defaults to **OSP**: change it
- Outer copper 1 oz. Leave via covering on the default (tented)
- Mark on PCB: leave on **Remove Mark** (on 2026-12-09 the form offered only Remove Mark or 2D barcode). The `JLCJLCJLCJLC` text on the bottom silkscreen is only cosmetic
- Dimensions: wait until the form reads **66 × 20 mm** after the upload finishes processing (it shows 100 × 100 until then); type it in if it doesn't update
- Leave everything else on the default

**PCB Assembly** (switch on)
- PCBA type **Economic**, assembly side **Top**, PCBA qty **2** (or 5; the boards are cheap, the parts mostly Basic)
- Tooling holes: "Added by JLCPCB"
- Confirm parts placement: **Yes** (an engineer checks rotations)
- Upload the BOM and CPL. All **17 BOM lines** should match an LCSC part (C-numbers are in the file). The two 1×14 headers (C2897377) are through-hole: JLC solders them, at an extra through-hole fee
- Parts on the bottom side of the files are **DNP** (bias option, boost, Zobels) and are not in the BOM. JLC must leave them empty; that is intended

**Placement preview: check these before confirming** (the CPL carries KiCad's rotations; JLC's library sometimes uses a different zero):
- **U1** (PCM5102A, TSSOP-20, under the Teensy): pin-1 dot at the **lower-right** corner of the chip, toward the board's bottom edge
- **U2** (OPA4350, SOIC-14): pin-1 dot at the **lower-left** corner
- **J1, J2** (JST-SH): the cable opening faces the **right-hand board edge**; the six (J1) or four (J2) small pins point left
- **JT1, JT2**: each header covers its row of 14 holes
- If a part sits rotated, rotate it in JLC's tool until its pads land on the board's pads and the pin-1 marks agree

## A2: Mic panel (2 mic boards in a frame, only the first one assembled; mics fitted by hand)

**PCB settings**
- 2 layers, size from the file (32 × 30 mm panel), PCB qty **5**
- Delivery format: **Panel by Customer**. Panel format 1 × 2 (it is one design repeated, not different designs). **Edge rails: none, already in the file** (5 mm rails with 3 fiducials and 4 tooling holes are drawn)
- Thickness **0.8 mm** (keep it: the sound hole is a tube as long as the board is thick), surface finish **LeadFree HASL**
- Mark on PCB: leave on **Remove Mark** (the `JLCJLCJLCJLC` text on the rail is cosmetic and is snapped off with it)

**PCB Assembly**
- PCBA type **Economic** (possible now that the mics are left out; on 2026-12-09 the mic C2879853 forced Standard), top side, PCBA qty **2** panels, Confirm Parts Placement **Yes**
- BOM/CPL: `mic_bom.csv` / `mic_cpl.csv` list **C1, C2** (100 nF C0G 1206, **C97946**) and **J1** (**C160405**), first board of the panel only. Set the BOM page to **Complete File**: C1/C2 qty 4, J1 qty 2. No mics in the BOM or the Parts Cart
- Preview check: J1's pins on its 6 pads, opening towards the board's top edge; C1, C2 next to the two empty mic footprints
- PCBA Remark: `M1, M2 are left empty on purpose (fitted later by hand). Keep the 0.5 mm holes under M1, M2 free of solder and flux.`

## B: Speaker panel (2 speaker boards in a frame, only the first one assembled; speakers fitted by hand)

**PCB settings**: as A2 (Panel by Customer 1 × 2, rails in the file, 0.8 mm, qty 5), surface finish **LeadFree HASL** (needed: the speakers go on with bismuth paste, which must not mix with lead), Remove Mark.

**PCB Assembly**
- PCBA type **Economic**, top side, PCBA qty **2** panels, Confirm Parts Placement **Yes**. No low-temp paste needed (J1 takes normal reflow)
- BOM/CPL: `speaker_bom.csv` / `speaker_cpl.csv` list **J1 only** (C160404, 4-pin JST). Set the BOM page to **Complete File**: J1 qty 2. No speakers in the BOM or the Parts Cart
- Preview check: J1's pins on its 4 pads, opening towards the board's top edge
- PCBA Remark: `SP1, SP2 are left empty on purpose (fitted later by hand). Keep the 1.5 mm holes under SP1, SP2 free of solder and flux.`

## Hand-fitted parts (rework shop, after the boards arrive)

Take the assembled mic and speaker boards, the parts and the paste to the shop with these rules:

**Mics (M1, M2 on the first mic board; SPH0641LU4H-1):**
- LGA part, pads underneath, bottom port offset 0.71 mm from the body centre. Hot air (or preheater + hot air), normal solder (rated for a 260 °C reflow).
- Align the PCB pin-1 dot with the **lower-right** pin of each mic, with the board's connector at the top. The mic's sound hole sits over the 0.5 mm hole in the board.
- Keep solder and flux out of the sound hole. **No washing, no ultrasonic cleaning.**
- From the datasheet (sections 12–13): peak 260 °C on the package, 20–40 s near the peak, 60–150 s above 217 °C, ramp up ≤ 3 °C/s. **At most 3 heat cycles per mic**, so at most 2 re-tries. No brushing, with or without solvent. Never poke anything into the sound hole (not even through the board's hole to clear flux), no compressed air over 30 psi into it, and no hot air or vacuum aimed at it from below. Pick the mic up by the middle of its lid only, at least 0.25 mm in from the edges. MSL 1: no baking needed.
- The same 138 °C low-temp paste as the speakers is fine here too, if the shop prefers one paste for both.

**Speakers (SP1, SP2 on the first speaker board; UA-C0503-3T):**
- **Low-temp paste only** (Chip Quik SMDLTLFP, Bi-Sn-Ag, melts at 138 °C). Board **below 200 °C**; datasheet limits: peak ≤ 200 °C for ≤ 20 s, ≤ 120 s above 157 °C.
- **Narrow pad (+) on the left, wide rounded pad (−) on the right**, connector at the top. The silkscreen dot and the mark on the speaker's lid are the (−) side.
- Keep paste and flux off the 1.5 mm vent hole. No washing. No leaded solder on these joints (lead + bismuth melts near 96 °C).
- Afterwards, a thin bead of glue around each speaker's edge (airtight seal; the back vents only through the hole).
- From the datasheet (handling and reflow pages): preheat 110–145 °C for at most 60 s, ramp up ≤ 3 °C/s, at most 240 s from room temperature to the peak. Low-temp paste melts at 138 °C, so a bottom preheater plus gentle, low-flow hot air from above is enough; the speaker never needs to get near 200 °C.
- Hold the speaker **from the sides with blunt, curved tweezers**: no sharp tweezers, don't bend it, never touch the MEMS chip through its back opening.
- The pads sit fully under the speaker (inside its 4.85 mm outline), so the datasheet's soldering-iron method (340 °C, 1–2 s on the pads) doesn't apply to this board: use paste and heat.
- Keep the glue off the speaker's top cover: the sound comes out there. The seal only has to close the gap between the speaker's underside and the board.

**Checks (multimeter):** mic board J1: no short from pin 1 (VDD), 3 (CLK), 5, 6 (DATA) to GND (pins 2, 4) or to each other. Speaker board J1: each speaker ≈ 7–11 nF across its pins (1–2, 3–4), no short.

The second (bare) board of each panel is a spare for practice or a second build.

## Shipping and timing

- Enter the **India** delivery address. Indian customs charges duty on arrival (third-party sources put it around 10 % basic duty + 18 % IGST on PCBs; the courier collects it).
- Rough timeline: no Global Sourcing wait. PCB + assembly ≈ 1 week, courier + customs ≈ 1 week. **Expect about 2 weeks.**

## Buy separately (DigiKey India; prices seen 2026-12-10)

| Item | Qty | DigiKey | Notes |
|---|---|---|---|
| Knowles **SPH0641LU4H-1** mic | 5 (4 + 1 spare) | [423-1402-1-ND](https://www.digikey.in/en/products/detail/knowles/SPH0641LU4H-1/423-1402-1-ND/5332430) | ₹344.30 each |
| USound **UA-C0503-3T** speaker | 7 (4 + 3 spare) | [2000-UA-C0503-3T-ND](https://www.digikey.in/en/products/detail/usound-gmbh/UA-C0503-3T/24400155) | ₹996.41 each |
| Chip Quik **SMDLTLFP** low-temp paste (15 g syringe) | not bought | [SMDLTLFP-ND](https://www.digikey.in/en/products/detail/chip-quik-inc/SMDLTLFP/2682721) | ₹1,492.28. The shop's own paste is used instead: it must be 138 °C Sn-Bi (Sn42Bi58), not 183 °C Sn63/Pb37 |
| JST **A06SR06SR30K152A** mic cable (6-pin, 152 mm, socket to socket) | 2 | 455-3003-ND | **Not** …152**B** (455-3015-ND): bought first, and it tested as pin 1 to pin 6 between these boards (see ../BRINGUP.md) |
| JST **A04SR04SR30K305B** speaker cable (4-pin, 305 mm, socket to socket) | 2 | 455-3018-ND | ₹163.73. Bought. Probably pin 1 to pin 4 (untested); fine for the speakers, firmware swaps channels. …305**A** for pin 1 to pin 1 |
| Teensy 4.0 **with male pins soldered** | 1 | — | plugs into the main board's sockets |
| Long micro-USB cable | 1 | — | |

## Final checklist before paying

- [x] Teensy row check done (2026-12-09: USB end and pin labels match the PJRC card; row spacing 15.24 mm by design)
- [ ] A1: 17 BOM lines matched; U1 / U2 / J1 / J2 orientation OK in the preview
- [ ] A2: **Economic** PCBA, Panel by Customer, 0.8 mm, LeadFree HASL; Complete File; BOM shows 2 lines (C1/C2 qty 4, J1 qty 2), **no mics**; remark added. The old Standard mic item is deleted from the cart
- [ ] B: **Economic** PCBA, Panel by Customer, 0.8 mm, **LeadFree HASL**; Complete File; BOM shows J1 only (qty 2), **no speakers**; remark added
- [ ] Delivery address is the **India** address
