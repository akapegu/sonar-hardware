# Ordering the v2 boards from JLCPCB

Three boards, three items in one JLC cart. All files are in `v2/pcb/fab/<board>/`.

| Cart item | Upload (Gerber) | BOM | CPL (placement) | PCBA type |
|---|---|---|---|---|
| A1 Main board | `fab/main/main_gerbers.zip` | `main_bom.csv` | `main_cpl.csv` | Economic |
| A2 Mic panel | `fab/mic/mic_gerbers.zip` | `mic_bom.csv` | `mic_cpl.csv` | Economic |
| B Speaker panel | `fab/speaker/speaker_gerbers.zip` | `speaker_bom.csv` | `speaker_cpl.csv` | **Standard** (needed for low-temp paste) |

Each folder also has `*_top.png` / `*_bottom.png` renders and an assembly drawing PDF (part references), to compare with JLC's previews.

## Before you start: one paper check (5 minutes)

Print `fab/main/main_assembly_top.pdf` at **100 %** (no "fit to page"). Lay your Teensy 4.0 on it, USB end at the "USB" mark and components facing up:
- the Teensy's 14 + 14 pins should sit on the two header rows;
- the row along the **bottom** of the drawing should be the Teensy's **GND, 0, 1, 2 … 12** row, and the top row **VIN, GND, 3.3V, 23 … 13**.

If the rows are swapped, stop: the board would be wired to the wrong Teensy pins. (The scripts were checked against the PJRC pinout card, but this is the one mistake that no software check can catch.)

## A1: Main board

**PCB settings**
- Base material FR-4, **2 layers**, size is read from the file (66 × 20 mm), PCB qty **5**
- Delivery format: Single PCB
- PCB thickness **1.6 mm**, colour green (any), surface finish **HASL lead-free** (ENIG also fine)
- Outer copper 1 oz. Leave via covering on the default (tented)
- Mark on PCB / order number: **Specify a location**. There is a `JLCJLCJLCJLC` marker on the bottom silkscreen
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

## A2: Mic panel (2 mic boards in a frame)

**PCB settings**
- 2 layers, size from the file (32 × 30 mm panel), PCB qty **5**
- Delivery format: **Panel by Customer**. Panel format 1 × 2 (it is one design repeated, not different designs). **Edge rails: none, already in the file** (5 mm rails with 3 fiducials and 4 tooling holes are drawn)
- Thickness **0.8 mm**, surface finish **ENIG** (flat pads for the mic's LGA pads)
- Order number: Specify a location (`JLCJLCJLCJLC` on the top rail)

**PCB Assembly**
- Economic, top side, PCBA qty **2** panels (= 4 mic boards, 8 mics)
- BOM lines: C1/C2 100 nF C0G 1206 (**C97946**, Extended part), J1 (**C160405**), mics M1/M2 (**not in LCSC**, see Global Sourcing below)
- Preview check: each mic's sound-port hole (a 0.5 mm hole) sits **under the mic's port**; the pin-1 dot is on the **lower-right** of each mic with the connector at the top
- PCBA Remark: `MEMS microphones: no washing, no ultrasonic cleaning, keep the acoustic holes free of paste and flux.`

## B: Speaker panel (2 speaker boards in a frame), separate item because of the paste

**PCB settings**: as A2 (Panel by Customer, rails in the file, 0.8 mm, **ENIG**, qty 5).

**PCB Assembly**
- PCBA type **Standard**. JLC offers low-temperature paste on Standard PCBA only ([JLC help page](https://jlcpcb.com/help/article/medium-low-temperature-solder-paste-service), checked 2026-12-09). Standard lists 70 × 70 mm as its single-board minimum; smaller boards get edge rails. Our panel already has 5 mm rails. If the form still refuses the 32 × 30 mm panel, accept JLC adding rails, or ask their chat before paying
- Advanced options → Solder paste: **leave on the default**. Do **not** pick "Medium Temp." (its oven runs at 210 ± 5 °C, over the speaker's 200 °C)
- PCBA qty **2** panels (= 4 speaker boards, 8 speakers)
- BOM: J1 (**C160404**), speakers SP1/SP2 (**not in LCSC**, Global Sourcing)
- Preview check: each speaker's outline circle is centred on the 1.5 mm vent hole. The **narrow** pad (+) is on the **left** of each speaker and the wide rounded pad (−) on the right (connector at the top). The silkscreen dot marks (−)
- PCBA Remark (copy exactly):
  `Please use LOW temperature solder paste (180 °C reflow). Do not use medium or high temperature paste. Parts are MEMS speakers: max 200 °C peak for <= 20 s, <= 120 s above 157 °C, <= 240 s from 25 °C to peak (USound datasheet). No washing, no ultrasonic cleaning, keep speaker openings clean.`

## Global Sourcing (mic and speaker)

Neither is in the LCSC library, so JLC buys them from DigiKey / Mouser for you:
1. In the BOM step, the unmatched lines show as "not found". Choose **Global Sourcing** and search the manufacturer part number:
   - **SPH0641LU4H-1** (Knowles), qty 8 for the mic panel
   - **UA-C0503-3T** (USound), qty 8 for the speaker panel
   JLC may add a few for attrition.
2. The parts take **9–15 days** to reach JLC. The PCBA order waits for them, and the purchase is non-refundable.
3. **Cheaper option:** if 8 speakers cost too much, untick the second copy's parts (`SP1_2`, `SP2_2`, and likewise `M1_2`, `M2_2`) in JLC's BOM step. Only one board per panel is then assembled (2 boards in total), and the other stays bare.

## Shipping and timing

- Enter your US delivery address. JLC charges US import duty up front (DDP); the rate changes often, see their [US tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq).
- Rough timeline: Global Sourcing 9–15 days, then PCB + assembly ≈ 1 week, then shipping ≈ 1 week. **Expect about 3–4 weeks.**

## Buy separately (not from JLC)

| Item | Qty | Notes |
|---|---|---|
| JST **A06SR06SR30K152B** (6-pin, 152 mm, pin 1 to pin 1) | 2 | Mic cable. Not the …152**A** ("Reversed") |
| JST **A04SR04SR30K305B** (4-pin, 305 mm) | 2 | Speaker cable. Not …305**A** |
| Teensy 4.0 **with male pins soldered** | 1 | It plugs into the board's sockets |
| Long micro-USB cable | 1 | |

## Final checklist before paying

- [ ] Paper check of the Teensy rows done
- [ ] A1: 17 BOM lines matched; U1 / U2 / J1 / J2 orientation OK in the preview
- [ ] A2: Panel by Customer, 0.8 mm, ENIG; mics via Global Sourcing; remark added
- [ ] B: **Standard** PCBA, ENIG, paste left on default, **low-temp remark** added; speakers via Global Sourcing
- [ ] Delivery address is correct
