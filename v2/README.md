# Sonar Rig v2: build document

A wearable test rig for ultrasonic silent-speech sensing: 3D-printed glasses with 2 MEMS speakers and 2 MEMS mics built into the lower rims. A Teensy 4.0 sits in the temple housing and streams over USB. Every circuit comes assembled from JLCPCB; you plug in the Teensy and two cables.

**Status (2026-12-11):** boards laid out (2026-12-09) and ordered (2026-12-10); mics and speakers bought separately and fitted by hand. Frame: first test print on 2026-12-18; the v2.1 frame (section 10) fixes what it showed and is waiting for a re-print. Changes from the first draft are listed in [section 15](#15-review-changes-2026-12-08).

![v2 glasses, see-through: boards and cables inside the printed frame](../docs/media/glasses_xray.png)

| Section | |
|---|---|
| [1. System overview](#1-system-overview) | [9. Design checks and simulation](#9-design-checks-and-simulation) |
| [2. Key decisions](#2-key-decisions-and-why) | [10. Frame (3D print)](#10-frame-3d-print) |
| [3. Ordering](#3-ordering) | [11. Bring-up tests](#11-bring-up-tests-in-order) |
| [4. Board schematics](#4-board-schematics) | [12. Plan](#12-plan) |
| [5. Cables](#5-cables-and-connector-pinouts) | [13. Fallbacks and v3](#13-fallbacks-and-v3) |
| [6. Teensy pin map](#6-teensy-40-pin-map) | [14. Files and datasheets](#14-files-and-datasheets) |
| [7. Firmware changes](#7-firmware-changes) | [15. Review changes](#15-review-changes-2026-12-08) |
| [8. Mounting rules](#8-mounting-rules-from-the-datasheets) | |

---

## 1. System overview

```
 Laptop ── USB ── Teensy 4.0 (plugs into main board)
                    │ I2S2 (pins 2,3,4)            │ PDM (pin 21 clock, pins 8 + 6 data), 3.3 V
                    ▼                              ▼
   MAIN BOARD:  PCM5102A DAC ─► OPA4350 bridge driver ─► J2 ──4-pin cable──► SPEAKER BOARD (right rim)
                                                       J1 ──6-pin cable──► MIC BOARD (left rim)
```

| Item | Location | Made by |
|---|---|---|
| Main board (DAC + driver + Teensy socket) | left temple housing | JLC, normal PCBA |
| Mic board (2 × SPH0641LU4H-1) | left lower rim | JLC, normal PCBA |
| Speaker board (2 × UA-C0503-3T) | right lower rim | JLC, **separate PCBA with low-temp paste** |
| Teensy 4.0 | plugs into the main board | existing |
| JST-SH cables: 6-pin (mics), 4-pin (speakers) | through the frame grooves | buy ready-made |
| Frame (front, 2 arms, housing lid) | — | 3D-printed, PETG |

**Signal settings**
- Chirps **22–55 kHz** from the DAC at 192 kHz.
- 4 speaker-to-mic paths.
- Mics in ultrasonic mode with a **3.2 MHz** clock, each on its own data pin (as in v1).
- Raw PDM streams over USB, the same as v1.

---

## 2. Key decisions and why

| Decision | Choice | Why |
|---|---|---|
| Speaker | **USound UA-C0503-3T** (5 mm), not xMEMS | Rated to 80 kHz (xMEMS datasheet stops at 40 kHz). In stock with public datasheets. Round shape fits the rim. ~9 nF load (xMEMS ~24 nF). Datasheet baffle plot: 78–89 dB @ 10 cm across 20–55 kHz at 13.5 Vp + 10 V bias; deep dip near 62 kHz, so the band stops at 55 kHz |
| Mic | **SPH0641LU4H-1**, one data line per mic | Ultrasonic mode (3.072–4.8 MHz clock), response to 80 kHz. Same mic and same wiring as v1, so the v1 capture firmware carries over |
| Speaker amp | **OPA4350 op-amp bridge**, not the Tarvos chip | Tarvos is a 16-ball 2 × 2 mm WLCSP (ball-grid) with a built-in boost converter that needs an external inductor: too risky for a first board. The op-amp bridge is standard parts, simulated stable (section 9), ~4 Vp per speaker |
| Speaker DC bias | **None fitted; footprints for adding it later** | The datasheet allows driving without bias. See [Speaker bias](#speaker-bias-not-fitted-footprints-for-later) |
| Power | **USB from the laptop** via Teensy VIN | No battery for now. Draw is about 150 mA |
| Assembly | **3 JLC-assembled boards** | No hand soldering of circuits |
| Speaker soldering | **JLC low-temp paste, ≤ 200 °C peak** | Speakers are rated 200 °C max. JLC's normal oven runs hotter. The speaker's pads are underneath it, so it can't be hand-soldered onto a board |

---

## 3. Ordering

### 3a. JLCPCB (3 boards in one cart)

**Step-by-step ordering guide with every form setting: [pcb/ORDER.md](pcb/ORDER.md).** Files: `pcb/fab/<board>/` (Gerber zip, BOM, CPL).

| Order | Contents | Options |
|---|---|---|
| A1 | Main board, 66 × 20 mm, 1.6 mm | **Economic** PCBA, normal paste. All parts from the LCSC library; Teensy headers are through-hole (JLC solders them) |
| A2 | Mic panel: 2 mic boards (22 × 7 mm) in a 32 × 30 mm frame, 0.8 mm, LeadFree HASL; only the first board is assembled | **Economic** PCBA, **C1, C2, J1 only**. The mics (SPH0641LU4H-1, DigiKey) are fitted by hand afterwards (decided 2026-12-10) |
| B | Speaker panel: 2 speaker boards in a 32 × 30 mm frame, 0.8 mm, **LeadFree HASL**; only the first board is assembled | **Economic** PCBA, **J1 only**. The speakers (UA-C0503-3T, DigiKey) are fitted by hand afterwards with low-temp paste (decided 2026-12-10; the JLC low-temp paste option alone costs about USD 80) |

**Plan (decided 2026-12-10):** JLC assembles everything except the 4 mics and 4 speakers and ships to India; those are bought from DigiKey and hand-fitted by a local rework shop. Steps and DigiKey links: [pcb/ORDER.md](pcb/ORDER.md). An all-India alternative (local PCB house) is in [pcb/ORDER_INDIA.md](pcb/ORDER_INDIA.md); it was quoted higher and not chosen.

For US delivery to an individual, JLC ships DDP: it pre-collects the import duty with the order. The rate changes often and is a sizeable share of the order value, not a few dollars; see JLC's [US tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq) when ordering.

**Remark on the mic and speaker orders:** "MEMS parts: no washing, no ultrasonic cleaning, keep acoustic holes clean."

### 3b. Buy separately

| Item | Qty | Notes |
|---|---|---|
| JST-SH **6-pin** cable, 1.0 mm, 152 mm, **pin 1 to pin 1**: JST **A06SR06SR30K152B** | 2 (1 spare) | Mic cable. DigiKey / Mouser. **Not the …152A version**: DigiKey lists the A versions as "Reversed" |
| JST-SH **4-pin** cable, 1.0 mm, 305 mm, **pin 1 to pin 1**: JST **A04SR04SR30K305B** | 2 (1 spare) | Speaker cable. **Not …305A** ("Reversed"). Check every cable with a meter before first use (section 5) |
| Long micro-USB cable | 1 | Teensy to laptop |
| M2 countersunk self-tapping screws | 7 | 2 × M2×5 (left arm), 2 × M2×6 (right arm), 3 × M2×8 (housing lid) |
| PETG filament | — | Frame |
| Fine-tip soldering iron, solder, flux | 1 | Only for rework |
| USB current meter | 1 | Bring-up checks |

---

## 4. Board schematics

**Tool:** KiCad 10. The boards are generated by scripts from one netlist, [pcb/design.py](pcb/design.py): see [pcb/review.md](pcb/review.md) for how, and for the check of every board against the tables below.

**Drawings:** [schematics/index.html](schematics/index.html) (figures [1](schematics/fig1.svg)–[7](schematics/fig7.svg), regenerate with `python3 v2/schematics/draw.py`). They follow the tables below; if the two ever disagree, the tables win.

**Rework-friendly rules (all boards):**
- Use 0805 passives on the main board.
- **DNP** parts get a footprint on the board but JLC leaves them empty, so you can add them later.
- Every important signal gets a test pad.

### Board 1: Main board (Teensy 4.0 carrier)

#### Teensy socket
- **2 × 14-pin female headers**, 2.54 mm pitch, 15.24 mm (0.6") apart. They match Teensy 4.0's two edge rows.
- Ask JLC to solder them (through-hole assembly option), or have any shop do it.

| Teensy pin | Net |
|---|---|
| VIN (USB 5 V) | **+5V** |
| GND | **GND** |
| 3.3V | **+3V3** |
| 2 (OUT2) | **I2S_DIN** |
| 3 (LRCLK2) | **I2S_LRCK** |
| 4 (BCLK2) | **I2S_BCK** |
| 21 (BCLK1) | **PDM_CLK_RAW** |
| 8 (SAI1 RX_DATA0) | **PDM_DATA1** (mic 1) |
| 6 (SAI1 RX_DATA1) | **PDM_DATA2** (mic 2) |

Don't cut the VUSB–VIN pad. The board is powered over USB.

#### DAC: U1 = PCM5102APWR (TSSOP-20, JLC part C107671)

| Pin | Name | Connect to |
|---|---|---|
| 1 | CPVDD | +3V3_A, with C1 = 10 µF + C2 = 0.1 µF to GND |
| 2 | CAPP | C3 = 2.2 µF to pin 4 |
| 3 | CPGND | GND |
| 4 | CAPM | C3 (other end) |
| 5 | VNEG | C4 = 2.2 µF to GND |
| 6 | OUTL | R1 = 470 Ω → **DAC_L**; C5 = 2.2 nF from DAC_L to GND |
| 7 | OUTR | R2 = 470 Ω → **DAC_R**; C6 = 2.2 nF from DAC_R to GND |
| 8 | AVDD | +3V3_A, with C7 = 10 µF + C8 = 0.1 µF to GND |
| 9 | AGND | GND |
| 10 | DEMP | GND (de-emphasis off) |
| 11 | FLT | GND (normal filter) |
| 12 | SCK | GND (internal PLL from BCK) |
| 13 | BCK | I2S_BCK |
| 14 | DIN | I2S_DIN |
| 15 | LRCK | I2S_LRCK |
| 16 | FMT | GND (I2S format) |
| 17 | XSMT | R3 = 10 kΩ to +3V3 (un-muted) |
| 18 | LDOO | C9 = 1 µF + C10 = 0.1 µF to GND |
| 19 | DGND | GND |
| 20 | DVDD | +3V3, with C11 = 10 µF + C12 = 0.1 µF to GND |

**Clean analog supply:** +3V3 → FB1 (ferrite bead, 600 Ω @ 100 MHz, 0805) → **+3V3_A**.
- Put a 0 Ω **DNP** footprint in parallel with FB1, in case the bead causes trouble.

**Datasheet checks:**
- In PLL mode, keep SCK grounded. 192 kHz with BCK = 64·fs (12.288 MHz) is a supported mode.
- The 470 Ω / 2.2 nF output filter is TI's own layout example.
- Full-scale output is 2.1 Vrms, ground-centred, minimum load 1 kΩ. Our load is ~100 kΩ.

#### Speaker driver: U2 = OPA4350UA/2K5 (SOIC-14, LCSC C529551)

Pinout (out/−/+): A = 1/2/3, B = 7/6/5, C = 8/9/10, D = 14/13/12. V+ = pin 4, V− = pin 11.

**Supply and midpoint:**
- U2 pin 4 → +5V, with C13 = 10 µF + C14 = 0.1 µF right at the pin. Pin 11 → GND.
- **VMID:** R4 = 10 kΩ from +5V, R5 = 10 kΩ to GND, C15 = 10 µF from VMID to GND.

**Channel L (amps A and B) → speaker 1:**

| Ref | Value | From → To |
|---|---|---|
| C16 | 1 µF X7R, ≥ 16 V, 0805 (1 µF C0G is not practical in this size) | DAC_L → A+ (pin 3) |
| R6 | 100 kΩ | A+ → VMID |
| — | wire | A− (pin 2) → A out (pin 1): **buffer** |
| R7 | 10 kΩ | A out → B− (pin 6) |
| R8 | 10 kΩ | B− (pin 6) → B out (pin 7): **inverter** |
| — | wire | B+ (pin 5) → VMID |
| **R9** | **47 Ω** | A out → R9B → **SPK1+** |
| **R10** | **47 Ω** | B out → R10B → **SPK1−** |

**Channel R (amps C and D) → speaker 2:** same circuit, with C17, R11–R15, using pins 10/9/8 for C (buffer), and 13/14/12 for D (inverter, + input pin 12 to VMID). Outputs: **SPK2+** via R14 = 47 Ω → R14B, **SPK2−** via R15 = 47 Ω → R15B.

The two outputs of each bridge sit at the same DC level (VMID), so there is 0 V DC across each speaker. On a 5 V rail each bridge can reach at most about 10 Vp, below the speaker's 13.5 Vp maximum, so no firmware setting can overdrive the speakers.

**Spare footprints (for tuning):**

| Ref | Spot | Default | Use if… |
|---|---|---|---|
| R9B, R10B, R14B, R15B | in series with each 47 Ω, 0805 | **0 Ω fitted** | You need more isolation (fit 47–56 Ω), or you add the bias (fit 470 nF, see below) |
| C18, C19 | 10–22 pF across R8 / R13 | DNP | Inverter shows ringing |
| R16+C20, R17+C21 | across each speaker output pair (10 Ω + 10 nF, "Zobel") | DNP | Oscillation at the connector |
| R18, R19 | in series with DAC_L / DAC_R into C16/C17 | 0 Ω fitted | You want to attenuate the DAC (add a 2-resistor divider) |

#### Speaker bias (not fitted; footprints for later)

**What it is.** The speaker is a piezo MEMS part. Every number in its datasheet is measured with **+10 V DC** across it as well as the audio signal: the (+) pad sits 10 V above the (−) pad and the chirp swings around that. The datasheet says the speaker "can be driven without DC bias with minor impacts on the acoustic and electrical performance", but gives no figure for how much is lost. Our design drives it with no bias.

**What adding it would take.** Three things, all on the main board:
1. **A 10 V supply** (the datasheet's bias is 10 V DC; don't go higher). Nothing on the board is above 5 V, so this needs a small boost converter from +5V (for example TI TPS61040 / TLV61046A, SOT-23, with its inductor, diode and divider), followed by an RC filter (10 kΩ + 1 µF) so its switching noise doesn't reach the mics. The speaker draws almost no DC current, so the boost can be tiny.
2. **DC-blocking capacitors** between the op-amps and the speaker, so the op-amps (centred at 2.5 V) don't fight the 10 V bias. These go in the R9B/R10B/R14B/R15B spots: **470 nF, ≥ 25 V, X7R 0805**. Two in series per speaker give about 235 nF against the speaker's 9 nF, so the speaker still gets ~96% of the signal.
3. **Bias resistors:** **SPK+ → VBIAS** through 1 MΩ, and **SPK− → GND** through 1 MΩ, for each speaker (RB1–RB4, DNP).

With the bias fitted, speaker polarity matters ((+) must be the higher voltage), so the orientation mark on the speaker board must be right.

**Parts kit (file prepared 2026-12-10, not ordered yet; buy it if the speakers are too quiet at bring-up):** a DigiKey upload file for the whole kit, with spares, is in [pcb/bias_kit_digikey.csv](pcb/bias_kit_digikey.csv) (Customer Reference column = board position). To fit it (all on the main board's bottom side except the 470 nF): U3, L1, D1, RF1 (1 M), RF2 (140 k: 1.233 V × (1 + 1 M/140 k) = 10.0 V), C22, C23, RF, CF, RB1–RB4; then replace the 0 Ω R9B, R10B, R14B, R15B on the top side with 470 nF 50 V X7R. Check TP6 (VBIAS) reads 9.5–10.5 V before connecting the speakers, and fit the speakers with (+) on the narrow pad.

**Decision for v2:** no bias. Lay out the boost converter, RB1–RB4 and a VBIAS test pad as **DNP footprints**. If the output is too low at bring-up, fit them; no new board needed. Without the boost fitted the board is identical to the no-bias design.

#### Mic clock and data
- R20 = **33 Ω** from PDM_CLK_RAW → **PDM_CLK**, placed right at Teensy pin 21.
- **No series resistors on the data lines** (R21/R22 in the first draft were dropped at layout, 2026-12-09). The mic drives DATA, so a series resistor belongs at the mic, not at the Teensy end, and at 15 cm and 3.2 MHz the line is short enough not to need one.
- R20 = 33 Ω checked by simulation (section 9): with the Teensy pad's own ~25 Ω driver, edges at the mics stay under 3 ns, with no false clock edges.

#### Connectors (JST-SH 1.0 mm)

| Connector | Part | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|---|
| J1 Mic | SM06B-SRSS-TB | +3V3 | GND | PDM_CLK | GND | PDM_DATA1 | PDM_DATA2 |
| J2 Speaker | SM04B-SRSS-TB | SPK1+ | SPK1− | SPK2+ | SPK2− | — | — |

The ground between the clock and the data lines keeps the 3.2 MHz clock edges off the data wires.

#### Test pads (1 mm round pads)
+5V, +3V3, +3V3_A, GND (×2), VMID, VBIAS, DAC_L, DAC_R, A out, B out, C out, D out, I2S_BCK, PDM_CLK, PDM_DATA1, PDM_DATA2.

**Layout rules:**
- 2 layers with a solid GND pour on the bottom.
- DAC decoupling caps within 2 mm of their pins.
- U2 next to J2, with R9/R10/R14/R15 right at the op-amp outputs.
- Keep PDM_CLK away from DAC_L/DAC_R, and the (DNP) boost converter away from both.
- **As built: 66 × 20 mm**. The Teensy covers the left 36 mm (DAC under it, 8.5 mm clearance); the driver and connectors take the rest. Fitted parts are all on the top side (single-sided assembly). The bottom holds only the DNP parts (bias network, boost, Zobels) and the test pads.

---

### Board 2: Mic board (2 mics, left rim)
- **Size:** 22 × 7 mm, 0.8 mm thick, 2 layers. Delivered as a panel of 2 (7 mm is below JLC's 10 mm assembly minimum); snap off at the mouse bites.
- **Mic spacing:** 15 mm, centre to centre.

| Ref | Part | Notes |
|---|---|---|
| M1, M2 | SPH0641LU4H-1 | Knowles land pattern. Sound hole through the board under each port (~0.5 mm) |
| C1, C2 | 0.1 µF **C0G/NP0**, **1206** (GRM31C5C1H104JA01L, LCSC C97946) | VDD–GND within 1 mm of each mic. No X7R near the mic (datasheet). 100 nF C0G is not made in 0603 in the JLC library |
| — | SELECT | **M1 and M2 SELECT → GND** (each mic has its own data line, as in v1) |
| J1 | JST-SH 6-pin (SM06B-SRSS-TB) | 1 = VDD, 2 = GND, 3 = CLK, 4 = GND, 5 = DATA M1, 6 = DATA M2. Same order as the main board's J1 |

Test pads: CLK, DATA M1, DATA M2.

**JLC remark:** "MEMS microphones: no washing, no ultrasonic cleaning, keep acoustic holes free of paste and flux."

The mic is in JLC's stock as **C2879853** (5248 pcs, Extended, checked 2026-12-09; on 2026-12-08 LCSC still returned "Part not found"). If it runs out, use Global Sourcing (DigiKey).

---

### Board 3: Speaker board (2 speakers, right rim). Separate order with low-temp paste.
- **Size:** 22 × 7 mm, 0.8 mm thick, 2 layers, **ENIG** finish. Panel of 2, like the mic board.
- **Layout:** SP1 (speaker 1, SPK1±) is on the right as seen from the top with the connector at the top edge, SP2 on the left. That way J1 pins 1–2 reach SP1 without crossing.
- **Speaker spacing:** 15 mm, centre to centre.

| Ref | Part | Notes |
|---|---|---|
| SP1, SP2 | USound UA-C0503-3T | Pads per datasheet Figure 10: two arc pads between R1.50 and R2.22 mm. The smaller arc (1.5 mm wide) is (+), the bigger one (2.0 mm wide) is (−). Courtyard/silkscreen outline Ø4.85 mm (Figure 10) |
| — | Back-vent hole | One through-hole **> 1.2 mm** fully inside the 2.4 mm back opening. Use 1.5 mm |
| J1 | JST-SH 4-pin | 1 = SPK1+, 2 = SPK1−, 3 = SPK2+, 4 = SPK2−. Same order as the main board's J2 |

Silkscreen an orientation mark for each speaker over its (−) pad. The datasheet's marking page puts the mark on the speaker's lid over the (−) pad.

**JLC order:**
- Standard PCBA, ENIG, solder paste left on default (not "Medium Temp.", which runs at 210 ± 5 °C).
- PCBA remark: "**Please use LOW temperature solder paste (180 °C reflow). Do not use medium or high temperature paste. Parts are MEMS speakers: max 200 °C peak for ≤ 20 s, ≤ 120 s above 157 °C, ≤ 240 s from 25 °C to peak (USound datasheet). No washing, no ultrasonic cleaning, keep speaker openings clean.**"
- Low-temp paste is a JLC service (checked 2026-12-08). When ordering, ask their chat to confirm the profile stays within the limits above.

**After it arrives:** run a thin bead of glue around each speaker's outer edge. The datasheet requires an airtight seal between speaker and board, so the back vents only through the hole.

---

## 5. Cables and connector pinouts

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|
| Main J1 ↔ Mic board J1 (6-pin) | +3V3 | GND | PDM_CLK | GND | PDM_DATA1 | PDM_DATA2 |
| Main J2 ↔ Speaker board J1 (4-pin) | SPK1+ | SPK1− | SPK2+ | SPK2− | | |

- Cables must be straight-through (pin 1 to pin 1). Check with a meter before plugging in.
- Route both cables in the frame's back-face grooves:
  - mic cable along the left rim (about 12 cm);
  - speaker cable from the right rim, across the top rim, down to the left temple (about 25–30 cm).
- Leave a slack loop where a cable passes a joint.

---

## 6. Teensy 4.0 pin map

| Teensy pin | Use |
|---|---|
| VIN | +5 V from USB to the main board. **Don't cut the VUSB–VIN pad** |
| GND | GND |
| 3.3V | Mic power, DAC digital and analog (via ferrite) |
| 2 / 3 / 4 | I2S2 DIN / LRCK / BCK → DAC |
| 21 | PDM clock (via 33 Ω on the main board) |
| 8 | PDM data, mic 1 (SAI1 RX_DATA0) |
| 6 | PDM data, mic 2 (SAI1 RX_DATA1) |

All are edge pins on the Teensy 4.0 headers. Pins 21, 8 and 6 are the same as v1 (`v1/experiments/split_bands/split_bands.ino`).

---

## 7. Firmware changes

1. **Clocks from one audio PLL at 1228.8 MHz** (24 MHz × 51.2): SAI2 root ÷25 = 49.152 MHz, bit-clock DIV 1 (÷4) = 12.288 MHz for the DAC (192 kHz × 64); SAI1 root ÷24 = 51.2 MHz, DIV 7 (÷16) = 3.2 MHz for the mics, DIV 11 = 2.133 MHz for start-up. Both come from the same PLL, so playback and recording stay phase-locked. (921.6 MHz, in the first review, does not work: 12.288 MHz needs an odd total divide of 75, and the SAI bit-clock divider only divides by even numbers.)
2. **DAC on I2S2 at 192 kHz** (PCM5102A PLL mode, SCK grounded). The mics stay on SAI1, both data pins sampled on the same edge, as in v1.
3. **Mic clock 3.2 MHz**, not 3.072 MHz. 3.072 MHz is the bottom edge of the mic's ultrasonic range; 3.2 MHz is what v1 runs on these mics.
4. **Mic start-up:** run the clock at 2.4 MHz or below for at least 50 ms, then switch to 3.2 MHz. The datasheet says not to power up straight into ultrasonic mode (v1 uses 1.6 MHz).
5. **Chirp:** 22–55 kHz (20 kHz is audible to many people), amplitude at or below **0.7 of full scale**.
6. **Timing reference:** use the direct speaker-to-mic path in each frame as the reference.
7. **Data:** keep v1's raw-PDM USB streaming (2 × 3.2 Mbit/s = 800 kB/s) and decimate offline. v1 decimates to 100 kHz, which is too low for a 55 kHz band: decimate by 16 to **200 kHz** instead. Frame lengths and band filters in the analysis code change accordingly.
8. **Wake word + beep** (decided 2026-12-16): the glasses start idle with **no chirps**. The mics keep streaming, and the laptop low-passes them to 16 kHz audio and runs an ordinary voice keyword spotter for a spoken "activate" (the mics hear normal sound as well as ultrasound; they sit far closer to the wearer's mouth than to anyone else's, so a loudness threshold also rejects other people saying the word). On a hit the laptop sends a one-byte command over USB; the Teensy plays a short rising two-note chime at 4–8 kHz on both speakers, then starts the chirps. Going back to idle (a "stop" word or a timeout) stops the chirps and plays a falling chime. The Teensy only needs "start", "stop" and "play chime N" serial commands; all models live on the laptop. A silently mouthed wake word on the sonar itself can replace the spoken one later. These tweeters are rated 2–80 kHz. From the datasheet baffle curve (Figure 6: about 78 dB at 10 cm for 5–10 kHz at 13.5 Vp + 10 V bias), our ~4 Vp unbiased drive should give roughly 65 dB near the ear, which is clearly audible. Spoken words are not used: below 3 kHz the output falls about 12 dB per octave (1 kHz ≈ 30 dB here), so a voice would sound thin and quiet. Check the level at bring-up by playing 1, 3 and 6 kHz tones while wearing the glasses.

---

## 8. Mounting rules from the datasheets

**Speakers (UA-C0503-3T)**
- Reflow max 200 °C peak, which is why JLC uses low-temp paste.
- Back-vent hole > 1.2 mm fully inside the 2.4 mm back opening. The seal around it must be airtight: add a glue bead around each speaker's edge after delivery. The frame pocket must leave air behind the vent hole.
- The smaller pad is (+). The lid's orientation mark sits over the (−) pad.
- Handle with blunt curved tweezers from the sides only.

**Mics (SPH0641LU4H-1)**
- Bottom port: sound hole through the PCB under the port, with a clear path to the face.
- No Class-2 dielectrics (X7R) near the mic, so use **C0G** decoupling.
- No board wash.
- Clock: 48–52% duty cycle and edges under 3 ns in ultrasonic mode. The Teensy's I2S clock is a 50% divider.
- DATA output drives at most 140 pF. A 15–20 cm JST cable plus the Teensy pin is well under that.

**DAC (PCM5102A):** SCK tied to GND (internal PLL). FMT, FLT and DEMP low. XSMT high.

---

## 9. Design checks and simulation

| Check | Result |
|---|---|
| Drive per speaker | ≈ 3.9–4.2 Vp differential (datasheet max 13.5 Vp) |
| Op-amp current at 55 kHz | ≈ 12–14 mA peak (rated ±40 mA) |
| Slew needed | ≈ 0.8 V/µs (OPA4350: 22 V/µs) |
| Op-amp output swing | 0.46–4.54 V on a 5 V rail, so no clipping at 0.7 FS |
| Loss in the 47 Ω resistors | speaker gets 96–99% of the drive across 20–55 kHz |
| USB power | ≈ 155 mA (Teensy ~100, DAC ~32 at 192 kHz per TI's table, driver ~21 typical / 30 max, mics ~2). A port gives 500 mA |
| Data rate | 2 mics × 3.2 Mbit/s = 800 kB/s over USB, as in v1 |
| Acoustic level | ≈ 10 dB below the datasheet's 13.5 Vp curve (plus an unknown loss from running without bias), recovered by working at 2–3 cm instead of 10 cm |

### Simulation results (speaker driver, ngspice)

Model: OPA4350-like behaviour (38 MHz GBW, 22 V/µs slew, rail-to-rail output, open-loop output resistance 20–80 Ω), driving a 9 nF speaker in the bridge circuit above.

| Isolation resistor | Step overshoot | Peaking in frequency response | Verdict |
|---|---|---|---|
| 0 Ω | 42–56 %, rings for many cycles | +19 to +25 dB at 1.5–3 MHz | **Unstable, will likely oscillate** |
| 10 Ω | 3–8 % | none | marginal |
| 22 Ω | 1–3 % | none | OK |
| **47 Ω (chosen)** | **0.2–0.7 %** | **none** | **Stable, clean** |
| 100 Ω | ~0 % | none | stable, ~1 dB less at 55 kHz |

- **Chirp test (20→55 kHz, 0.7 FS):** about **4.0 Vp across each speaker**. Op-amp outputs stay inside 0.46–4.54 V, so no clipping. Peak output current is **11.6 mA** per amp (rated 40 mA).
- **Band flatness:** with 47 Ω, the driver loses only 0.24 dB from 30 kHz to 55 kHz. Adding the DAC's 470 Ω / 2.2 nF filter, the speaker voltage falls from 4.05 Vp at 20 kHz to about 3.75 Vp at 55 kHz (≈ 0.7 dB), visible in the chirp plot.

This model approximates TI's chip, so it's strong evidence but not proof. TI gives the open-loop output impedance only qualitatively (≈ 1 kΩ at low frequency, falling and turning capacitive at high frequency, datasheet section 7.3.6), so the model sweeps 20–80 Ω. Cross-check: with no isolation resistor the model gives 42–56 % overshoot into 9 nF, close to TI's Figure 21 (≈ 55–65 % at 5–10 nF), so it behaves like the real part where it matters; the spare footprints cover the case where the real chip differs. You can also run TI's own OPA4350 model in **TINA-TI** (free) using the same circuit.

![Driver simulation: step, frequency and chirp response](simulation/driver_sim.png)

### Extra checks for the PCB order (2026-12-09, `sim3.py`, `sim4.py`)

| Check | Result | Verdict |
|---|---|---|
| Speaker capacitance 7 / 9 / 11 nF (part spread) | 4.07 / 4.05 / 4.03 Vp across the speaker, 9.2 / 11.6 / 13.9 mA peak, op-amp outputs 0.46–4.54 V, step overshoot ≤ 0.9 % | OK at every value |
| Power-up (USB 0 → 5 V in 1 ms, DAC silent) | VMID rises slower at the buffer input than at the inverter, so the speaker sees a single slow pulse: peak 2.4 V at 70 ms, gone (< 50 mV) by 0.55 s | Harmless: sub-audio, far below the 13.5 Vp limit. Start chirping ≥ 1 s after power-up |
| Bias option (470 nF in R9B/R10B, 1 MΩ to 10 V / GND) | Signal at the speaker −0.3 dB across 22–55 kHz; the 10 V DC across the speaker settles in ≈ 1.1 s (90 %) | Fitting the bias later costs almost no signal |
| Mic clock line: Teensy pin → R20 → 75 mm board trace → 152 mm JST cable → 2 mics. Swept: pad driver 25–50 Ω, cable 100–150 Ω, load 8–20 pF, 1 ns source edge | R20 = 33 Ω with the Teensy pad's reset drive (~25 Ω, total ≈ 58 Ω): edges 1.1–2.2 ns, peak ≤ 4.6 V, low ≥ −1.3 V in the worst corner, no false clock edges, duty 50 %. With R20 = 0 Ω: 5.7 V peaks and false edges. With 47 Ω and a weak pad driver: edges up to 5 ns | Keep 33 Ω. Keep the pad drive strength at DSE 5–6 (21–30 Ω), not weaker. The mic's clock pin is rated −0.3 to +5.0 V; check the edges at the mic with a scope at bring-up |

![Extra checks: power-up, bias option, mic clock](simulation/sim3.png)

### How the simulation was done
- **Tool:** ngspice (free SPICE; the engine behind KiCad's simulator). Python scripts build each test circuit, run ngspice in batch mode and plot the results.
- **Circuit:** exactly the Board 1 driver: 5 V USB supply with decoupling; 10k/10k midpoint with 10 µF; DAC output filter (470 Ω / 2.2 nF); 1 µF input capacitor with 100 kΩ bias; buffer + inverter op-amps; two 47 Ω isolation resistors; the speaker as a **9 nF capacitor**, which is how a piezo MEMS speaker behaves electrically.
- **Op-amp model (behavioural, from datasheet numbers):** 38 MHz gain-bandwidth, 22 V/µs slew limit, 120 dB open-loop gain, outputs within 50 mV of the rails, and an open-loop output resistance swept over 20 / 40 / 80 Ω.
- **Tests:**
  1. **Chirp** (`sim1.py`): 20→55 kHz at 0.7 FS. Speaker voltage, op-amp current and output swing.
  2. **Step response** (`sim2.py`): 20 mV, 1 ns step into the buffer. A stable circuit settles; an unstable one rings.
  3. **Frequency response** (`sim2.py`): 1 kHz–100 MHz from input to speaker. A peak means low stability margin.
  - Tests 2 and 3 were repeated for isolation resistors of 0 / 10 / 22 / 47 / 100 Ω at each output resistance.
- **Not covered:** the real silicon, PCB parasitics, the DAC and Teensy (digital), and the acoustics. These are covered by the bring-up tests (section 11).
- **Re-running** (needs ngspice, numpy, matplotlib; last re-run 2026-12-09 on ngspice 47, all numbers above reproduced). `gen.py` sets `.option rshunt=1e12` and a `.nodeset`: without them ngspice 47 fails the DC solve and gives wrong results (e.g. 3.7 Vp and 44 mA in the chirp test).
  ```sh
  brew install ngspice
  python3 v2/simulation/sim1.py     # chirp numbers
  python3 v2/simulation/sim2.py     # stability sweep table
  python3 v2/simulation/plots.py    # driver_sim.png (run sim1.py first)
  ```

---

## 10. Frame (3D print)

| Assembled | Exploded |
|:---:|:---:|
| ![v2 glasses, assembled](../docs/media/glasses_hero.png) | ![v2 glasses, exploded](../docs/media/glasses_exploded.png) |

| Printed parts | Pods cut open |
|:---:|:---:|
| ![The four printed parts with their sizes](cad/concepts/parts_v21_sheet.png) | ![Mic and speaker pods cut through a hole, through the connector, and from above](cad/concepts/parts_v21_pods.png) |
| ![Frame from the wearer's side with the two cable channels coloured](cad/concepts/parts_v21_back.png) | ![Exploded drawings from above and below](cad/concepts/parts_v21_exploded.png) |

The renders are made by [render/render.sh](../render/render.sh); the drawings by `cad/concepts/render_parts_v21.py`.

This is the v2.1 frame, redone after the first test print (2026-12-18). That print slid off the head, its pods came out rough inside (their ceilings printed over supports), the right arm's hinge piece could not be fitted, and the cable exits were closed in.

- **Source:** [cad/concepts/parts_v21.py](cad/concepts/parts_v21.py) (Python + manifold3d). It takes a reference Wayfarer frame STL as its argument (not in the repo) and writes the parts to `cad/concepts/parts_v21/`. Then `export_print_v21.py` writes the print files to [cad/concepts/print_v21/](cad/concepts/print_v21/), turned to sit on the bed. The script checks that every part is one watertight piece and that no part touches a board or another part.
- **Frame size:** Wayfarer style, 48-20 lenses, **127 mm wide**. **Open frame, no lenses.** The arms don't fold, so no cable crosses a hinge, and both turn in by 1° for a light grip.
- **Pods (lower rims):** each pod is open at the back (the cheek side) and sticks out only 2.8 mm behind the frame. The board slides in from behind with its cable already plugged in; J1 and the plug sit at the open back, and the plug pokes out about 1 mm. **A strip of tape over each bare end of the board** (on the pod's solid end walls, not over the plug) holds it in. No covers, clips or small screws.
  - **Mic pod (left):** the board lies bare side down. Under each mic port is a 3 mm hole in the 1 mm bottom wall.
  - **Speaker pod (right):** the board is flipped, so the speakers and J1 hang under it. J1 sits in a window in the bottom wall, so each speaker face is only 1.57 mm from the outside, over a plain 6 mm hole. There is air over the speakers' back vents.
  - The pods sit 4.5 mm further from the nose than in the first draft, as in EchoSpeech, where the mic nearest the nose did worst.
  - Every inside face of a pod prints facing up, so no supports go inside the pods.
- **Corners:** the lower outer corners are a 6 mm round, and each pod's bottom follows it.
- **Cables:** every path is open end to end, because the JST cables have a plug on each end and can't be threaded. From the plug a cable rises behind its pod into an open groove along the pod's top-back edge, goes up the corner slot, along the channels on the back of the frame, and into the left housing through windows that open up to the lid joint.
- **Left arm and housing:** the arm is printed with the housing base (flat wall against the head, rails for the main board). The lid is thin over the main board and swells only over the Teensy; it has the USB opening, vents and a pinhole for the Teensy's button. 3 × M2×8 hold it.
- **Arms to frame:** the frame has a small lug behind each corner. The left housing fits over its lug with 2 × M2×5 from the head side. The right arm ends in one U that slides forward over its lug, with 2 × M2×6 from outside; the U runs smoothly into the arm.
- **Print:** PETG, 0.12 mm layers, 100% infill, 4 walls. Only the front needs supports (under its two curved-back ends). Settings and the order of steps are in [PRINT.md](cad/concepts/print_v21/PRINT.md).

| Part | File | Volume |
|---|---|---|
| Front with pods, cable channels, lugs, nose pads | `print_v21/1_front.stl` | 8.5 cm³ |
| Left arm + housing base | `print_v21/2_temple_left.stl` | 4.6 cm³ |
| Housing lid | `print_v21/3_housing_lid.stl` | 6.0 cm³ |
| Right arm | `print_v21/4_temple_right.stl` | 3.9 cm³ |

About 29 g of PETG printed solid, plus supports.

---

## 11. Bring-up tests (in order)

| # | Test | Pass if |
|---|---|---|
| 1 | Main board + Teensy on USB, no cables | 4.75–5.25 V at +5V, 3.3 V at +3V3, Teensy boots, USB current < 120 mA, nothing warm |
| 2 | Play a chirp. Probe DAC_L/R and A/B/C/D out with a scope (or at least measure current) | Clean signals, A and B opposite in phase, no ringing with no signal |
| 3 | Plug in the speaker board | Same waveforms, current rises only a few mA, op-amp at most warm |
| 4 | Plug in the mic board. Record with the speaker 3 cm from the mics | Chirp visible 22–55 kHz on both mics, each mic on its own pin, ones density ≈ 0.50 |
| 5 | Assemble in the frame and wear it | Lip and jaw motion visible in the echo profile; compare SNR with v1 |
| 6 | 30-minute streaming run | No dropped samples, nothing hot |

**If something's wrong:**
- Ringing or oscillation: fit 47–56 Ω in the R9B/R10B/R14B/R15B spots, or fit the Zobel network.
- Inverter ringing: fit 10–22 pF across R8/R13.
- Bad mic clock edges: change R20 (22–47 Ω) or the Teensy pad drive strength (DSE) in firmware.
- Output too low: fit the bias network (section 4).

---

## 12. Plan

| Step | Work |
|---|---|
| 1 | ~~Ask JLC support about low-temp paste~~ Done 2026-12-08: JLC offers it (180 ± 5 °C, Standard PCBA, ENIG OK, ≈ USD 80, via PCBA Remark). Optional: confirm in chat that the oven peak stays ≤ 200 °C |
| 2 | ~~Lay out the 3 boards~~ Done 2026-12-09 in KiCad, see `pcb/review.md` |
| 3 | Firmware changes (section 7); the mic half can be tested on the v1 rig |
| 4 | ~~Update the frame for the final board sizes~~ Done 2026-12-10. First test print 2026-12-18; v2.1 frame (`cad/concepts/parts_v21.py`) done 2026-12-19. Next: re-print and test-fit |
| 5 | ~~Place JLC orders A and B; order cables~~ Done 2026-12-10 |
| 6 | Bring-up tests 1–4, then assemble into the frame, tests 5–6, then data collection |

---

## 13. Fallbacks and v3

| Risk | Fallback |
|---|---|
| Speaker board assembly fails | The datasheet allows hand soldering to the speaker's pads (340 °C, 1–2 s, max 5 s): wire speakers directly, as on v1 |
| JLC can't do low-temp paste | Speaker board with spring (pogo) pins, which USound's own test setup uses: speakers drop in with no solder. Or a local shop reflows with SnBi paste at ≤ 200 °C |
| Driver unstable on real speakers | Use the spare footprints: 47–56 Ω extra isolation, Zobel, inverter caps |
| Output too low at 2–3 cm | Fit the DC bias network; raise to 1.0 FS (check for clipping); or move to Tarvos (13.5 Vp) in v3 |
| Mic edges or noise | Tune R20 or the pad drive strength, shorten the cable |
| Later: battery or wireless | Add LiPo + PowerBoost and cut VUSB–VIN, or a BLE bridge (sends echo profiles, not raw PDM) |

---

## 14. Files and datasheets

| Path | What |
|---|---|
| `README.md` | This document |
| `simulation/gen.py` | Builds the driver circuit and the op-amp model |
| `simulation/sim1.py` | Chirp test |
| `simulation/sim2.py` | Stability sweep (isolation resistor × output resistance) |
| `simulation/plots.py` | Makes `driver_sim.png` |
| `simulation/driver_sim.png` | Step, frequency and chirp plots |
| `simulation/sim3.py`, `sim3.png` | Speaker 7–11 nF, power-up, bias option, mic clock line |
| `simulation/sim4.py` | Mic clock line vs total source resistance |
| `pcb/design.py` | **The netlist**: every part, value, LCSC number, pad → net, position |
| `pcb/footprints.py`, `pcb/sonar.pretty/` | Speaker and mic footprints from the datasheet drawings |
| `pcb/build.py`, `pcb/route.sh` | Build each board in KiCad, autoroute (Freerouting), GND pours, DRC |
| `pcb/check.py` | Checks every pad on the finished boards against `design.py` |
| `pcb/fab.py`, `pcb/fab/` | JLC files: Gerber zip, BOM, CPL, assembly PDF, renders |
| `pcb/ORDER.md` | How to place the JLC order |
| `pcb/review.md` | Board review against this document |
| `cad/concepts/parts_v21.py` | **Current frame generator** (v2.1): front, both arms, housing lid, with the boards placed for the checks |
| `cad/concepts/print_v21/` | Print-ready STLs (turned to sit on the bed), `print_bed.png` and `PRINT.md` with the settings |
| `cad/concepts/parts_v21_*.png` | Drawings: printed parts, pods cut open, cable channels, exploded, sections |
| `cad/glasses_v2.py`, `cad/stl/`, `cad/glasses_v2.glb` | The first v2 frame (before the test print), kept for reference |
| `local/` | Git-ignored: vendor datasheet PDFs and private notes |

**Datasheets** (not stored in the repo):
- Speaker, USound UA-C0503-3T: [DigiKey listing](https://www.digikey.com/en/products/detail/usound-gmbh/UA-C0503-3T/24400155), [USound product page](https://usound.com/product/conamara-series-mems-speakers)
- Mic, Knowles SPH0641LU4H-1: [DigiKey listing](https://www.digikey.com/en/products/detail/knowles/SPH0641LU4H-1/5332438) (JLC stock C2879853, 5248 pcs on 2026-12-09)
- DAC, TI PCM5102A: [ti.com/product/PCM5102A](https://www.ti.com/product/PCM5102A)
- Op-amp, TI OPA4350: [ti.com/product/OPA4350](https://www.ti.com/product/OPA4350)
- Speaker amp (not used in v2), USound Tarvos 1.0 UC-P3010: from USound sales

---

## 15. Review changes (2026-12-08)

Changes from the first draft, after checking it against the datasheets and the v1 firmware:

| Change | Why |
|---|---|
| **Mics: one data line each (pins 8 and 6), both SELECT → GND; mic cable 4-pin → 6-pin** | The draft shared one data line (SELECT GND/VDD). The Teensy's SAI receiver samples all its data pins on the same clock edge, so it can't separate two mics on one wire without new capture code. v1 reads two pins on one edge (`split_bands.ino`), which is proven |
| **Mic clock 3.072 → 3.2 MHz**, from a 921.6 MHz audio PLL | 3.072 MHz is the minimum of ultrasonic mode; 3.2 MHz is verified on v1. (The 921.6 MHz PLL was wrong; replaced by 1228.8 MHz in the second check below) |
| **Chirp 20–55 → 22–55 kHz** | 20 kHz is audible to many people |
| **Speaker DC bias explained; footprints added (boost, 470 nF blocking caps, 1 MΩ bias resistors)** | Output without bias is unknown; this lets it be added without a new board |
| **Ask JLC about low-temp paste before laying out the speaker board** (answered 2026-12-08: yes, 180 ± 5 °C via PCBA Remark; medium temp is 210 °C, too hot) | The pogo-pin fallback is a different board; the speaker's pads are underneath it, so hand-soldering it to a board isn't possible |
| **CAD flagged as out of date** | Still models a Teensy 4.1, DAC module and battery |
| **Decimation to 200 kHz** | v1's 100 kHz can't carry a 55 kHz band |

**Second check (2026-12-08)**, every claim against the USound, Knowles and TI datasheets, the v1 firmware and the Teensy core:

| Change | Why |
|---|---|
| **Cables: JST …152B / …305B, not …A** | DigiKey lists the A versions as "Reversed" (pin 1 to pin N). A reversed mic cable would put 3.3 V on a data pin |
| **PLL 921.6 → 1228.8 MHz** | No divider setting gives the DAC's 12.288 MHz from 921.6 MHz (odd divide); 1228.8 MHz works with even divides for both |
| **Bias supply 12 V → 10 V** | The datasheet's bias is 10 V DC |
| **Medium-temp paste removed; low-temp via remark; reflow limits in the remark** | JLC's medium paste runs at 210 ± 5 °C, above 200 °C |
| **DAC current 20 → 32 mA, total ≈ 155 mA** | TI's supply-current table at 192 kHz |
| **C16 is X7R, speaker outline Ø4.85 mm, mic load ≤ 140 pF noted, Tarvos wording, tariff wording, sim output-impedance note** | Datasheet details |
| **Fallback: hand-soldered wire speakers** | The speaker datasheet documents hand soldering to its pads |

## 16. PCB layout changes (2026-12-09)

- Boards built in KiCad 10 from one netlist file, `pcb/design.py`; autorouted with Freerouting; DRC clean; every pad checked against the netlist (`pcb/check.py`). Review: [pcb/review.md](pcb/review.md).
- Main board is 66 × 20 mm (not ~36 × 18): the parts didn't fit under the Teensy on one side.
- R21/R22 (data-line resistors) and the mic board's R1 (clock resistor) dropped: series resistors only help at the driving end.
- Mic decoupling is 1206 C0G (LCSC C97946): 100 nF C0G is not in the JLC library in 0603.
- Mic and speaker boards ship as panels of 2 with rails, because 7 mm is below JLC's assembly minimum.
- Only the first board of each panel is assembled (BOM/CPL leave out the `_2` parts): 2 assembled mic boards and 2 speaker boards (one each to use, one spare), 4 mics and 4 speakers fitted by hand.
- 2026-12-10: JLC fits everything except the mics and speakers (both small panels Economic), shipped to India; mics and speakers from DigiKey, fitted by hand. Before that: speaker panel briefly full JLC assembly (Standard + about USD 80 low-temp paste), mic panel Standard (the mic is Standard-only at JLC).
- Speaker order must be **Standard** PCBA: JLC offers low-temp paste on Standard only.
- New simulations (section 9): speaker 7–11 nF, power-up, bias option, mic clock line. R20 stays 33 Ω.

