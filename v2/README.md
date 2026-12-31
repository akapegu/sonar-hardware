# Sonar Rig v2: build document

A wearable test rig for ultrasonic silent-speech sensing: 3D-printed glasses with 2 MEMS speakers and 2 MEMS mics built into the lower rims. A Teensy 4.0 sits in the temple housing and streams over USB. JLCPCB assembles the carrier and the rim-board passives and connectors. The four transducers are fitted locally.

**Status (2026-12-21)** — Boards ordered on December 10. The [v2.5 slim frame](cad/README.md) passed digital fit checks and is being printed. [Download the four STLs, assembly guide and offline viewer](https://github.com/akapegu/sonar-hardware/raw/main/v2/cad/Sonar-v2.5-slim-frame.zip). The 33 Ω mic clock circuit needs a scope check before regular use. See [bench checkout](#10-bring-up-tests-in-order).

![V2.5 X-ray view of the boards, fasteners and cable channels](../docs/media/glasses_xray.png)

| Section | |
|---|---|
| [1. System overview](#1-system-overview) | [9. Design checks and simulation](#9-design-checks-and-simulation) |
| [2. Key decisions](#2-key-decisions-and-why) | [10. Bring-up tests](#10-bring-up-tests-in-order) |
| [3. Ordering](#3-ordering) | [11. Plan](#11-plan) |
| [4. Board schematics](#4-board-schematics) | [12. Fallbacks and v3](#12-fallbacks-and-v3) |
| [5. Cables](#5-cables-and-connector-pinouts) | [13. Files and datasheets](#13-files-and-datasheets) |
| [6. Teensy pin map](#6-teensy-40-pin-map) | [14. Review changes](#14-review-changes-2026-12-08) |
| [7. Firmware changes](#7-firmware-changes) | [15. PCB layout changes](#15-pcb-layout-changes-2026-12-09) |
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
| Mic board (2 × SPH0641LU4H-1) | left lower rim | JLC plus local mic fitting |
| Speaker board (2 × UA-C0503-3T) | right lower rim | JLC fits J1, local shop fits speakers with low-temperature paste |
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
| Assembly | Economic PCBA | Only the first board on each rim panel gets parts. Fit the transducers separately. |
| Speaker soldering | Local low-temperature reflow | Follow the [rework instructions](pcb/ORDER.md) and USound thermal profile. |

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
| JST-SH **6-pin** cable, 1.0 mm, 152 mm, **pin 1 to pin 1 between our boards**: JST **A06SR06SR30K152A** (DigiKey 455-3003-ND) | 2 (1 spare) | Mic cable. **Not …152B**: DigiKey lists it as standard, but on 31 Dec 2026 it tested as pin 1 to pin 6 between these boards ([BRINGUP.md](BRINGUP.md)). If …152A is out of stock (DigiKey, 31 Dec 2026: none until May 2027), the same reversed cable in 4 in (**A06SR06SR30K102A**) or 8 in (**A06SR06SR30K203A**) works; any length must end in **A**. Run `firmware/mic_wiring_check` before trusting any new cable |
| JST-SH **4-pin** cable, 1.0 mm, 305 mm: JST **A04SR04SR30K305B** (bought) | 2 (1 spare) | Speaker cable. Probably pin 1 to pin 4, like the 6-pin B (untested). Harmless for the speakers: channel 1 then drives speaker 2 with flipped polarity, so firmware swaps channels. For pin 1 to pin 1, buy …305A. Check every cable before first use (section 5) |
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

At idle the outputs should settle near VMID, with nearly zero differential DC. On a 5 V rail the ideal bridge spans −5 V to +5 V differential, or **5 V peak / 10 V peak-to-peak**. Real swing is smaller. Keep the 0.7 FS firmware ceiling and check clipping, ringing and acoustic output separately.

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
- R20 = 33 Ω is the fitted starting value. The [clock sweep](#9-design-checks-and-simulation) flags excursions outside the mic interface limits.

#### Connectors (JST-SH 1.0 mm)

| Connector | Part | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|---|
| J1 Mic | SM06B-SRSS-TB | +3V3 | GND | PDM_CLK | GND | PDM_DATA1 | PDM_DATA2 |
| J2 Speaker | SM04B-SRSS-TB | SPK1+ | SPK1− | SPK2+ | SPK2− | — | — |

The ground between the clock and the data lines keeps the 3.2 MHz clock edges off the data wires.

#### Test pads (1 mm round pads)
+5V, +3V3, +3V3_A, GND (×2), VMID, VBIAS, DAC_L, DAC_R, A out, B out, C out, D out, I2S_BCK, PDM_CLK, PDM_DATA1, PDM_DATA2.

**Layout rules:**
- Ground pours on both layers. Signal traces interrupt the bottom return plane on the ordered board. Check DAC noise with the mic clock active.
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

### Board 3: Speaker board (2 speakers, right rim)
- **Size:** 22 × 7 mm, 0.8 mm thick, 2 layers, **lead-free HASL** per the order guide. Panel of 2, like the mic board.
- **Layout:** SP1 (speaker 1, SPK1±) is on the right as seen from the top with the connector at the top edge, SP2 on the left. That way J1 pins 1–2 reach SP1 without crossing.
- **Speaker spacing:** 15 mm, centre to centre.

| Ref | Part | Notes |
|---|---|---|
| SP1, SP2 | USound UA-C0503-3T | Pads per datasheet Figure 10: two arc pads between R1.50 and R2.22 mm. The smaller arc (1.5 mm wide) is (+), the bigger one (2.0 mm wide) is (−). Allow Ø5.10 mm for the physical body (Figure 2). The land-pattern outline is smaller. |
| — | Back-vent hole | One through-hole **> 1.2 mm** fully inside the 2.4 mm back opening. Use 1.5 mm |
| J1 | JST-SH 4-pin | 1 = SPK1+, 2 = SPK1−, 3 = SPK2+, 4 = SPK2−. Same order as the main board's J2 |

Silkscreen an orientation mark for each speaker over its (−) pad. The datasheet's marking page puts the mark on the speaker's lid over the (−) pad.

**Assembly** — JLC fits J1 only on the first board of the panel. The local shop fits the speakers with low-temperature paste per [ORDER.md](pcb/ORDER.md). Seal the speaker-to-PCB interface around the rear opening without obstructing either port. Dry-fit again after sealing.

---

## 5. Cables and connector pinouts

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|
| Main J1 ↔ Mic board J1 (6-pin) | +3V3 | GND | PDM_CLK | GND | PDM_DATA1 | PDM_DATA2 |
| Main J2 ↔ Speaker board J1 (4-pin) | SPK1+ | SPK1− | SPK2+ | SPK2− | | |

- Cables must be straight-through (pin 1 to pin 1). Check with a meter before plugging in.
- Route both cables in the frame's back-face grooves:
  - mic cable along the left rim (about 7 cm plug to plug in `cad/glasses_v2.py`, so a 4 in / 102 mm cable fits);
  - speaker cable from the right rim, across the top rim, down to the left temple (about 23 cm in the model; the 305 mm cable fits).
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
4. **Mic start-up and wake** — Start at 2.133 MHz for 50 ms, then switch to 3.2 MHz. Repeat after sleep. The Knowles state diagram prohibits direct entry into ultrasonic mode from power-down or sleep. With both SELECT pins low, latch both data lines on the rising clock edge.
5. **Chirp:** 22–55 kHz (20 kHz is audible to many people), amplitude at or below **0.7 of full scale**.
6. **Timing reference:** use the direct speaker-to-mic path in each frame as the reference.
7. **Data:** keep v1's raw-PDM USB streaming (2 × 3.2 Mbit/s = 800 kB/s) and decimate offline. v1 decimates to 100 kHz, which is too low for a 55 kHz band: decimate by 16 to **200 kHz** instead. Frame lengths and band filters in the analysis code change accordingly.
8. **Wake word and chimes** — Start with playback muted. The laptop should filter and resample the mic stream to 16 kHz for a spoken “activate” detector, then request a rising 4–8 kHz two-note chime and start the chirps. Keep the models on the laptop and use one-byte USB commands for start, stop and chime selection. On stop or timeout, mute the chirps and play a falling chime. Test tones and chirps on a fixture first. Measure the actual audible and ultrasonic output at both ear positions and assess exposure before wear. The biased baffle response cannot establish the level on a head. See [Health Canada’s airborne ultrasound measurement guidance, Appendix 1](https://www.canada.ca/content/dam/hc-sc/documents/services/environmental-workplace-health/reports-publications/radiation/safety-code_24-securite-eng.pdf).
9. **Keep the two transmitters separable.** First test each alone. For a simultaneous 5 ms starting configuration, try non-overlapping 22–37 and 39–55 kHz sweeps. That gives 960 DAC samples and 1,000 decimated mic samples per chirp. Generate each correlation reference at the receive rate. Recalibrate the direct-path alignment and range crop before reusing models. Identical simultaneous sweeps would mix the two transmitters at each mic.

---

## 8. Mounting rules from the datasheets

**Speakers (UA-C0503-3T)**
- The local shop must use low-temperature paste and keep the speaker within its 200 °C peak reflow limit.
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
| USB power | ≈ 155 mA (Teensy ~100, DAC ~32 at 192 kHz per TI's table, driver ~21 typical / 30 max, mics ~2). Confirm the available USB current and measure the loaded draw |
| Data rate | 2 mics × 3.2 Mbit/s = 800 kB/s over USB, as in v1 |
| Acoustic level | Unknown until measured with the assembled frame and actual drive. Use instrumentation calibrated over the full band. |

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

### Extra checks updated for the build (2026-12-19, `sim3.py`, `sim4.py`)

| Check | Result | Verdict |
|---|---|---|
| Speaker capacitance 7 / 9 / 11 nF (part spread) | 4.05 / 4.04 / 4.02 Vp at 22–55 kHz across the speaker, 9.2 / 11.6 / 13.9 mA peak, op-amp outputs 0.46–4.54 V, step overshoot ≤ 0.9 % | OK at every value |
| Power-up (USB 0 → 5 V in 1 ms, DAC silent) | VMID rises slower at the buffer input than at the inverter, so the speaker sees a single slow pulse: peak 2.4 V at 70 ms, gone (< 50 mV) by 0.55 s | Keep playback muted for at least 1 s and check the real transient on the bench |
| Bias option (470 nF in R9B/R10B, 1 MΩ to 10 V / GND) | Signal at the speaker −0.3 dB across 22–55 kHz; the 10 V DC across the speaker settles in ≈ 1.1 s (90 %) | Fitting the bias later costs almost no signal |
| Mic clock at the mic board, 33 Ω fitted, pad model 25–50 Ω, cable 100–150 Ω, 8–20 pF load, 1 ns source edge | Across eight cases, −1.14 to +4.44 V, 1.14–3.28 ns rise and fall, 50% duty. No repeated logic crossings. | **Requires measurement.** A larger series resistor reduces ringing but 47 Ω reached 5.15 ns. None of 0, 22, 33 or 47 Ω met every limit across the sweep. |

The [updated sweep](simulation/sim3.py) checks both edges. The previous rising-edge minimum missed the negative excursion. These are unclamped transmission-line estimates, with idealized driver and cable parameters. They show a risk, not measured pin voltage. The Knowles SPH0641LU4H-1 Rev B sheets 2 and 4 specify a −0.3 to +5.0 V absolute clock range, a −0.3 to +3.6 V logic input range, 48–52% duty and a 3 ns maximum edge time. The simulation uses 10–90% edge times as a screening measure.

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
- **Not covered:** the real silicon, PCB parasitics, the DAC and Teensy (digital), and the acoustics. These are covered by the bring-up tests (section 10).
- **Re-running** (needs ngspice, numpy, matplotlib; last re-run 2026-12-09 on ngspice 47, all numbers above reproduced). `gen.py` sets `.option rshunt=1e12` and a `.nodeset`: without them ngspice 47 fails the DC solve and gives wrong results (e.g. 3.7 Vp and 44 mA in the chirp test).
  ```sh
  brew install ngspice
  python3 v2/simulation/sim1.py     # chirp numbers
  python3 v2/simulation/sim2.py     # stability sweep table
  python3 v2/simulation/plots.py    # driver_sim.png (run sim1.py first)
  python3 v2/simulation/sim3.py     # 22–55 kHz sweep, startup, bias and both clock edges
  ```

---

## 10. Bring-up tests (in order)

Use an off-head fixture. Remove USB power before changing cables or parts. The test pads are on the underside, so finish electrical checks before closing the housing. **TP1 on the mic board is clock. TP1 on the carrier is +5 V.**

| Step | Check | What to look for |
|---|---|---|
| 1. Unpowered | Inspect the small-board ports, seals, connector orientation and header rows. Meter each disconnected cable end-to-end and check adjacent pins for shorts. | Straight-through on every pin. Mic J1 pin 1 is supply, 2 and 4 ground. Speaker J1 carries two isolated output pairs. Check each unplugged speaker pair for roughly 7–11 nF at 1 kHz. |
| 2. Carrier only | Use a current-limited USB source, Teensy fitted, playback muted. Reference TP4 or TP17. Check TP1, TP2, TP3 and TP5 after settling. | USB rail, 3.3 V digital and analog rails, midpoint near half the USB rail. Compare current before and after enabling clocks. The estimated 155 mA is a running budget, not an idle trip threshold. Stop for rail collapse, unexpected current or heating. |
| 3. Digital clocks | Verify TP13 at 12.288 MHz and LRCK at U1 pin 15 at 192 kHz, with 64 bit clocks per stereo frame. Check TP14 at startup and in ultrasonic mode. | Correct startup sequence in section 7. Leave the speakers disconnected. |
| 4. Clock at cable end | Use a spare unpopulated mic board with a fitted connector and representative dummy load if available. Confirm again at **mic-board TP1** with the actual cable and mics, using a low-capacitance probe and short ground spring. | Review both edges against section 9. Stop for excursions beyond ratings or repeated crossings. Tune pad drive, cable or R20 one at a time and remeasure speed and voltage together. Check rising-edge capture on both data lines at carrier TP15/16. |
| 5. DAC and bridge | With the speaker cable removed, start with a low-level signal on one channel at a time. Inspect TP7/8, then TP9/10 and TP11/12. Repeat into a 7–11 nF dummy load per pair at the far end of the speaker cable. | Each bridge pair should swing in opposition about VMID. Check idle DC, startup, shutdown, clipping and high-frequency oscillation. TP9–12 are **before** the 47 Ω resistors. Measure across the load as well. |
| 6. Acoustic test | Attach real speakers with power off. Start low, one speaker at a time, then test both. Compare the four paths before and after installation. | Check for blocked ports, mechanical coupling, dropouts and crosstalk. Verify both chime and ultrasonic exposure before wearing. Check temperature and dropped samples over a 30-minute bench run. |

**Scope grounding** — Both speaker terminals are driven. Use a differential probe, or two matched channels with both ground clips on board GND and subtract CH2 from CH1. Never connect a grounded scope clip to a speaker terminal. See [Tektronix measurement guidance](https://download.tek.com/document/3AW_19134_2_MR_Letter.pdf).

**Design references** — [TI PCM5102A, pin functions and PLL clock table](https://www.ti.com/lit/ds/symlink/pcm5102a.pdf), [TI OPA4350, section 7.3.4](https://www.ti.com/lit/ds/symlink/opa4350.pdf), Knowles SPH0641LU4H-1 Rev B sheets 2–5 and 8–10, and USound Conamara UA-C0503-3T September 2024 pages 3–4, 8 and 10–11. The behavioral simulation does not establish stability on the assembled board.

---

## 11. Plan

### Current priority — validate ultrasound-only V2

Keep the current hardware unchanged while establishing the baseline. Complete and document these checks before integrating new sensors.

- [ ] Complete [bench checkout](#10-bring-up-tests-in-order), including the mic clock, both microphones, both speakers and stable USB capture.
- [ ] Verify fit and retention on the assembled v2.5 frame. Compare all four echo paths before and after mounting.
- [ ] Record silent commands, rest and head movement across sessions, removing and refitting the glasses between sessions.
- [ ] Save the firmware revision, capture settings and signal quality for each path. Report held-out session accuracy and hands-free false triggers so we can compare later builds against V2.

### Next phase — IMU and bone conduction

After V2 validation, add six-axis motion tracking and test a contact vibration sensor at the **nose pad** first. Evaluate the [ST LSM6DSV16BX](https://www.st.com/en/mems-and-sensors/lsm6dsv16bx.html) as a single-chip option. Check Teensy interface compatibility and synchronization before committing to a board design.

- Compare speakers off and on at rest to identify frame vibration from the chirps.
- Record whispers and fully silent mouthing separately. [NasoVoce](https://arxiv.org/abs/2603.10324) motivates the nose-pad placement for whispers. Whether it helps silent speech remains open.
- On the same held-out sessions, compare ultrasound alone, ultrasound plus IMU, and both plus vibration. If nose contact is inconsistent, compare placement near the ear.

### Build log

| Step | Work |
|---|---|
| 1 | ~~Ask JLC support about low-temp paste~~ Done 2026-12-08: JLC offers it (180 ± 5 °C, Standard PCBA, ENIG OK, ≈ USD 80, via PCBA Remark). Optional: confirm in chat that the oven peak stays ≤ 200 °C |
| 2 | ~~Lay out the 3 boards~~ Done 2026-12-09 in KiCad, see `pcb/review.md` |
| 3 | Firmware changes (section 7); the mic half can be tested on the v1 rig |
| 4 | [V2.5 frame](cad/README.md) in print. Check the board seats, tape retention, wiring and wearable fit on the physical assembly. |
| 5 | ~~Place JLC orders A and B; order cables~~ Done 2026-12-10 |
| 6 | Bench steps 1–5, then acoustic checks before and after installation, then data collection |

---

## 12. Fallbacks and v3

| Risk | Fallback |
|---|---|
| Speaker board assembly fails | The datasheet allows hand soldering to the speaker's pads (340 °C, 1–2 s, max 5 s): wire speakers directly, as on v1 |
| JLC can't do low-temp paste | Speaker board with spring (pogo) pins, which USound's own test setup uses: speakers drop in with no solder. Or a local shop reflows with SnBi paste at ≤ 200 °C |
| Driver unstable on real speakers | Use the spare footprints: 47–56 Ω extra isolation, Zobel, inverter caps |
| Output too low at 2–3 cm | Check ports, seals, placement and measured drive. Keep the 0.7 FS limit. Review the optional bias circuit separately before fitting it |
| Mic edges or noise | Tune R20 or the pad drive strength, shorten the cable |
| Later: battery or wireless | Add LiPo + PowerBoost and cut VUSB–VIN, or a BLE bridge (sends echo profiles, not raw PDM) |

---

## 13. Files and datasheets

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
| `cad/` | The frame: generator, drawings and print files, see [cad/README.md](cad/README.md) |
| `local/` | Git-ignored: vendor datasheet PDFs and private notes |

**Datasheets** (not stored in the repo):
- Speaker, USound UA-C0503-3T: [DigiKey listing](https://www.digikey.com/en/products/detail/usound-gmbh/UA-C0503-3T/24400155), [USound product page](https://usound.com/product/conamara-series-mems-speakers)
- Mic, Knowles SPH0641LU4H-1: [DigiKey listing](https://www.digikey.com/en/products/detail/knowles/SPH0641LU4H-1/5332438) (JLC stock C2879853, 5248 pcs on 2026-12-09)
- DAC, TI PCM5102A: [ti.com/product/PCM5102A](https://www.ti.com/product/PCM5102A)
- Op-amp, TI OPA4350: [ti.com/product/OPA4350](https://www.ti.com/product/OPA4350)
- Speaker amp (not used in v2), USound Tarvos 1.0 UC-P3010: from USound sales

---

## 14. Review changes (2026-12-08)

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
| **Cables: JST …152B / …305B, not …A** | DigiKey lists the A versions as "Reversed" (pin 1 to pin N). A reversed mic cable would put 3.3 V on a data pin. **Corrected 31 Dec 2026:** the …152B tested as pin 1 to pin 6 between these boards, so the mic cable is now …152A |
| **PLL 921.6 → 1228.8 MHz** | No divider setting gives the DAC's 12.288 MHz from 921.6 MHz (odd divide); 1228.8 MHz works with even divides for both |
| **Bias supply 12 V → 10 V** | The datasheet's bias is 10 V DC |
| **Medium-temp paste removed; low-temp via remark; reflow limits in the remark** | JLC's medium paste runs at 210 ± 5 °C, above 200 °C |
| **DAC current 20 → 32 mA, total ≈ 155 mA** | TI's supply-current table at 192 kHz |
| **C16 is X7R, speaker outline Ø4.85 mm, mic load ≤ 140 pF noted, Tarvos wording, tariff wording, sim output-impedance note** | Datasheet details |
| **Fallback: hand-soldered wire speakers** | The speaker datasheet documents hand soldering to its pads |

## 15. PCB layout changes (2026-12-09)

- Boards built in KiCad 10 from one netlist file, `pcb/design.py`; autorouted with Freerouting; DRC clean; every pad checked against the netlist (`pcb/check.py`). Review: [pcb/review.md](pcb/review.md).
- Main board is 66 × 20 mm (not ~36 × 18): the parts didn't fit under the Teensy on one side.
- R21/R22 (data-line resistors) and the mic board's R1 (clock resistor) dropped: series resistors only help at the driving end.
- Mic decoupling is 1206 C0G (LCSC C97946): 100 nF C0G is not in the JLC library in 0603.
- Mic and speaker boards ship as panels of 2 with rails, because 7 mm is below JLC's assembly minimum.
- Only the first board of each panel is assembled (BOM/CPL leave out the `_2` parts): 2 assembled mic boards and 2 speaker boards (one each to use, one spare), 4 mics and 4 speakers fitted by hand.
- 2026-12-10: JLC fits everything except the mics and speakers (both small panels Economic), shipped to India; mics and speakers from DigiKey, fitted by hand. Before that: speaker panel briefly full JLC assembly (Standard + about USD 80 low-temp paste), mic panel Standard (the mic is Standard-only at JLC).
- The earlier Standard PCBA requirement applied only to JLC fitting the speakers. The final order omits them.
- New simulations (section 9): speaker 7–11 nF, power-up, bias option, mic clock line. R20 stays 33 Ω.

