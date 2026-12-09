# Ordering the v2 boards from JLCPCB

Three boards, three items in one JLC cart. All files are in `v2/pcb/fab/<board>/`.

| Cart item | Upload (Gerber) | BOM | CPL (placement) | PCBA type |
|---|---|---|---|---|
| A1 Main board | `fab/main/main_gerbers.zip` | `main_bom.csv` | `main_cpl.csv` | Economic |
| A2 Mic panel | `fab/mic/mic_gerbers.zip` | `mic_bom.csv` | `mic_cpl.csv` | Standard |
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

## A2: Mic panel (2 mic boards in a frame, only the first one assembled)

**PCB settings**
- 2 layers, size from the file (32 × 30 mm panel), PCB qty **5**
- Delivery format: **Panel by Customer**. Panel format 1 × 2 (it is one design repeated, not different designs). **Edge rails: none, already in the file** (5 mm rails with 3 fiducials and 4 tooling holes are drawn)
- Thickness **0.8 mm** (keep it: the sound hole is a tube as long as the board is thick), surface finish **LeadFree HASL** (chosen 2026-12-09 to save the $17 ENIG charge; the mic pads are 0.73 × 0.52 mm at 0.82 mm pitch, fine on HASL). Economic is not possible: JLC lists the mic C2879853 as Standard-only
- Mark on PCB: leave on **Remove Mark** (the `JLCJLCJLCJLC` text on the rail is cosmetic and is snapped off with it)

**PCB Assembly**
- **Standard** PCBA (decided 2026-12-09: the mic C2879853 is Standard-only at JLC), top side, edge rails **Added by JLCPCB** (Standard enlarges small boards to 70 × 70 mm), PCBA qty **2** panels (JLC's minimum). Solder paste stays on the default (high temp; the mic takes 260 °C). Board Cleaning **No**. The BOM/CPL place parts on the **first board of each panel only** (M1, M2, C1, C2, J1); the second board (`_2` parts) is left bare. Result: **2 assembled mic boards (1 to use, 1 spare), 4 mics**, plus 2 bare boards
- BOM lines: C1/C2 100 nF C0G 1206 (**C97946**, Extended part), J1 (**C160405**), mics M1/M2 (**C2879853**, in JLC stock since 2026-12-09)
- Preview check: each mic's sound-port hole (a 0.5 mm hole) sits **under the mic's port**; the pin-1 dot is on the **lower-right** of each mic with the connector at the top
- PCBA Remark: `MEMS microphones: no washing, no ultrasonic cleaning, keep the acoustic holes free of paste and flux.`

## B: Speaker panel (2 speaker boards in a frame): JLC fits J1 only, speakers by hand

Decided 2026-12-09: JLC soldering the speakers needs Standard PCBA plus low-temp paste (≈ USD 200 for this panel with the speakers). Instead JLC fits only the connector on Economic, and the speakers are reflowed by hand later (see "Speakers: hand reflow" below).

**PCB settings**: as A2 (Panel by Customer 1 × 2, rails in the file, 0.8 mm, qty 5), surface finish **LeadFree HASL**, Remove Mark.

**PCB Assembly**
- PCBA type **Economic**, top side, PCBA qty **2**, Confirm Parts Placement **Yes**, Nitrogen reflow either, no remark needed
- BOM/CPL: `speaker_bom.csv` / `speaker_cpl.csv` list **J1 only** (C160404, 4-pin JST). Set the BOM page to **Complete File**: J1 qty 2
- Do **not** buy the speakers through JLC. If an old copy of the BOM shows SP1/SP2, choose "Do not place"
- Preview check: J1's pins sit on the 4 pads, opening towards the board's top edge

### Speakers: hand reflow (after the boards arrive)

The UA-C0503-3T has its two pads underneath, so it needs reflow, not an iron. USound limits (datasheet): **peak ≤ 200 °C for ≤ 20 s, ≤ 120 s above 157 °C, ≤ 240 s from 25 °C to peak.**
1. Paste: low-temperature Sn42Bi58 solder paste (melts at 138 °C), e.g. Chip Quik SMDLTLFP. A small dab on each of the two pads; **keep paste and flux off the 1.5 mm vent hole**.
2. Place the speaker inside the silkscreen circle: **narrow pad (+) on the left, wide rounded pad (−) on the right** with J1 at the top; the silkscreen dot marks (−), and so does the mark on the speaker's lid.
3. Hot plate at about **165–175 °C**, checked with a thermocouple on the board (cheap plates overshoot). Put the board on, watch the paste turn shiny (about 30–60 s), take it off at once. J1's normal solder (217 °C) does not remelt.
4. No washing, no ultrasonic cleaning. Check with a meter: each speaker ≈ 7–11 nF (section 9), no short between its pins.
5. Practise on the spare bare board first. 4 speakers = 2 boards' worth.

## Parts JLC does not stock

- Mic: in JLC stock as **C2879853** (5248 pcs, Extended, 2026-12-09), already in the BOM. If it shows unmatched, search `SPH0641LU4H-1` and pick C2879853 (not C9900008308). Qty **4** (2 per assembled board × 2 panels). JLC lists it as Standard-only, which is why the mic panel is Standard.
- Speaker: **not** bought through JLC any more (see B). On 2026-12-09 JLC's Global Sourcing offered DigiKey 2000-UA-C0503-3T-ND at $54.89 for 4.
- Only one board per panel is assembled. The `_2` parts are left out of the BOM and CPL files, so there is nothing to untick. If JLC asks why the second board has pads but no parts, answer that it is intentionally left bare.

## Shipping and timing

- Enter your US delivery address. JLC charges US import duty up front (DDP); the rate changes often, see their [US tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq).
- Rough timeline: no Global Sourcing wait any more; PCB + assembly ≈ 1 week, then shipping ≈ 1 week. **Expect about 2 weeks.**

## Buy separately (not from JLC)

| Item | Qty | Notes |
|---|---|---|
| JST **A06SR06SR30K152B** (6-pin, 152 mm, pin 1 to pin 1) | 2 | Mic cable. Not the …152**A** ("Reversed") |
| JST **A04SR04SR30K305B** (4-pin, 305 mm) | 2 | Speaker cable. Not …305**A** |
| Teensy 4.0 **with male pins soldered** | 1 | It plugs into the board's sockets |
| Long micro-USB cable | 1 | |
| USound **UA-C0503-3T** speaker (DigiKey 2000-UA-C0503-3T-ND) | 4 | 2 per board; hand reflow (section B) |
| Low-temp solder paste Sn42Bi58 (e.g. Chip Quik SMDLTLFP) | 1 syringe | for the speakers |
| Small hot plate + thermocouple | 1 | if you don't have one; keep the board under 200 °C |

## Final checklist before paying

- [x] Teensy row check done (2026-12-09: USB end and pin labels match the PJRC card; row spacing 15.24 mm by design)
- [ ] A1: 17 BOM lines matched; U1 / U2 / J1 / J2 orientation OK in the preview
- [ ] A2: **Standard** PCBA, Panel by Customer, 0.8 mm, LeadFree HASL; BOM/CPL set to **Complete File**; mics C2879853 (qty 4); remark added; BOM shows 3 lines, 5 parts (no `_2`)
- [ ] B: **Economic** PCBA, LeadFree HASL, Complete File, BOM shows **J1 only** (qty 2); no speakers in the JLC Parts Cart
- [ ] Delivery address is correct
