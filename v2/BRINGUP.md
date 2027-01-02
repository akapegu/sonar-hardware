# v2 bring-up log

Results of the bring-up tests in [README.md §10](README.md), newest last. Each entry records what was tested, the result, and anything that changed the plan.

## Status

| Step | State |
|---|---|
| Boards fitted (mics and speakers on 2 mic boards and 2 speaker boards) | Done by a rework shop; meter checks not yet done |
| Teensy talks to the computer over USB | **Pass** (new Teensy, 31 Dec 2026) |
| Main board: 5 V and 3.3 V to GND, unpowered | Skipped (no meter yet) |
| Main board with Teensy, mic boards unplugged | **Pass**: Teensy stays connected, no USB over-current (31 Dec 2026) |
| Mic test (M1, M2 on each mic board) | **Board 1: Pass**, both mics stream clean PDM at 3.2 MHz through a hand-crossed cable (31 Dec 2026). **Board 2:** mic 1 passes, mic 2 (DATA2) reads all 0s |
| Speaker test (low level, one speaker at a time, off-head) | **Pass (audible)**: both channels play 3 kHz and a 3–20 kHz sweep with the DAC at 192 kHz (31 Dec 2026); 22–55 kHz chirps play without underruns. **Ultrasonic pass** with the new M2 (4 cm, 70% FS): 40–60 dB per 1 kHz band over 22–55 kHz on both channels, above 15 dB to about 90 kHz. Not yet done: which physical speaker is which channel, absolute SPL (estimated 82–94 dB ±10 dB at 4 cm) |

## Log

### 23 Dec 2026: the first Teensy had no USB

The Teensy 4.0 used on v1 ran its program (LED blinking) but never appeared on the computer. That held in every setup tried:
- on the main board, and on its own;
- with two different micro-USB cables;
- through a hub, and directly through a USB-C adapter that worked with a phone.

The computer's system log showed no connection attempt at all. Pressing the program button gave the red LED's "no USB" blink pattern.

A photo of the underside, compared with PJRC's [bottom parts drawing](https://www.pjrc.com/teensy/parts_placement_teensy40_bottom.png), shows two capacitors missing next to pins 6–7:
- **C29:** 10 µF, on the input to the chip's internal power supply.
- **C17:** 0.22 µF, on the 3.3 V supply.

The ferrite L3 next to them also looks shifted. Both header rows carry burnt flux, which points to heat or force when the board came off the v1 build. That is the likely cause, not the v2 board. The board had already failed on its own, and the v2 main board has not been powered yet.

The old Teensy is kept as a spare, to be repaired by fitting the two capacitors at C29 and C17 (size to match the pads) and reflowing L3.

Lessons for the new Teensy:
- Buy it with headers already fitted, or solder them fast with low heat.
- Remove it from the socket by rocking it out by its edges. Never lever it out from underneath, where the small parts are.

### 31 Dec 2026: new Teensy connects

A new Teensy 4.0 enumerated straight away, using the same computer, cable and adapter that failed with the old one. This confirms the old Teensy was at fault.

| Check | Result |
|---|---|
| USB device | `Teensyduino RawHID`, vendor 0x16C0 (PJRC), factory Blink program |
| `arduino-cli board list` | `usb:1100000`, Teensy 4.0, `teensy:avr:teensy40` |

Next steps:
1. With the Teensy out and USB unplugged, measure the main board's resistance from 5 V to GND and from 3.3 V to GND.
2. Check the mic boards across C1/C2.
3. Fit the Teensy, with the mic boards unplugged, and check the rails.
4. Run the mic test.

### 31 Dec 2026: Teensy on the main board

No meter was available, so the unpowered resistance check was skipped. Instead the power-up was short and watched: the Teensy was fitted to the main board with the mic and speaker cables unplugged, then USB connected.

| Check | Result |
|---|---|
| Teensy seen by the computer | Yes, `Teensyduino RawHID` on `usb:1100000` |
| Stays connected | 15 of 15 checks over 30 s |
| USB over-current messages in the system log | None |

The rails were not measured (no meter). The 5 V, 3.3 V and A3V3 test pads, and the 5 V to 3.3 V check, are still to do once a meter is available.

### 31 Dec 2026: first mic test, data lines stuck

One mic board was connected (USB unplugged first), then `v1/firmware/mic_capture` was uploaded. Its pins match v2: clock on 21, data on 8 and 6, and the DAC pins 2/3/4 held low. The capture used `v1/tools/mic_capture.py` for 6 s.

| Check | Result |
|---|---|
| USB stream | 2343 packets, none missing, no dropped words, no FIFO errors |
| Clock | 3200 kHz, 200,000 words/s per mic as expected |
| Mic 1 (pin 8) | All 0s (ones density 0.000), 100% stuck words |
| Mic 2 (pin 6) | All 1s (ones density 1.000), 100% stuck words |

Neither mic is driving its data line. The board files were checked: mic board J1 pins 1–6 are VDD, GND, CLK, GND, DATA1, DATA2, and main board J1 matches. The main board sockets put DATA1 on Teensy pin 8, DATA2 on pin 6, CLK on 21 through R20, +5V on VIN and +3V3 on 3.3V. The design is consistent, so the suspects are physical:
1. The Teensy seated rotated or offset in its socket. It runs from its own USB either way, so showing up on the computer does not prove it is seated correctly.
2. A reversed cable. That would put the mic board's ground on pin 8 (reads 0) and its supply on pin 6 (reads 1), which matches the result.
3. No 3.3 V at the mic board, or mics damaged in rework.

USB was left unplugged until the seating and cable are checked.

### 31 Dec 2026: wiring check says the mic cable is reversed

The Teensy was confirmed seated correctly by eye. [`firmware/mic_wiring_check`](firmware/mic_wiring_check/mic_wiring_check.ino) was then uploaded. It holds the mic clock (pin 21) steady, LOW then HIGH, and reads both data pins with the Teensy's weak pull-down and pull-up. With no clock the mics sleep and release their data lines, so on correct wiring both lines should simply follow the pull.

| Clock | Pull | DATA1 (pin 8) | DATA2 (pin 6) |
|---|---|---|---|
| LOW | down | 0 | 1 |
| LOW | up | 0 | 1 |
| HIGH | down | 0 | 1 |
| HIGH | up | 0 | 1 |

Both lines are held, not floating: DATA1 low and DATA2 high, whatever the pull. This is what a reversed (pin 1 to pin 6) cable gives:
- DATA2 lands on the mic board's VDD, fed through a mic's data pin from the main board's 3.3 V.
- DATA1 lands on the mic board's ground. That ground is now on the clock line, but a mic's protection diode holds it near 0 V.

Correct wiring with dead or unpowered mics would leave both lines floating. So the cable, not the boards, is the first thing to fix.

Next steps:
1. Read the part number on the cable's bag. The README calls for JST A06SR06SR30K152B (pin 1 to pin 1).
2. If that is what arrived, the README's A/B note is wrong; correct it.
3. Then fit a straight-through cable, or move the six wires on one plug into mirrored positions.

The mics were powered through the reversed cable for about two minutes with the clock running, so they may be damaged. The next mic test will tell.

### 31 Dec 2026: cable confirmed reversed

The DigiKey order history shows the mic cable bought was **455-3015-ND, JST A06SR06SR30K152B**, the part the README specified. DigiKey lists it as standard; its …152A twin (455-3003-ND) is the one listed as "Reversed".

Laid flat with both plugs free, both plugs show their contact windows on the same side. For a flat cable whose plugs point in opposite directions, that means pin 1 goes to pin 6. The electrical check above and this look agree: **this …152B is pin 1 to pin 6 between our two boards.** The README and order lists now call for the …152A and say to run `firmware/mic_wiring_check` on any new cable.

The 4-pin speaker cables are the matching …305B, so they are probably pin 1 to pin 4 as well (untested). That is harmless for the speakers, which have no DC bias: channel 1 then drives speaker 2 with flipped polarity, and the firmware can swap channels.

### 31 Dec 2026: re-pinning attempt

An attempt to swap the wires on one plug of the reversed cable pulled one wire out without its crimp contact. That plug is now unusable without new SH contacts and a crimper. The second …152B cable is untouched.

The mic test now waits for a straight-through JST SH 6-pin cable (…152A), or for the two boards to be wired directly, pin 1 to pin 1. Run `firmware/mic_wiring_check` before powering the mics through any new cable.

### 31 Dec 2026: speakers beep on both channels

Setup: mic cable unplugged, speaker board on its 4-pin …305B cable, board on the table at arm's length. [`firmware/speaker_beep`](firmware/speaker_beep/speaker_beep.ino) was uploaded. It drives the PCM5102A on I2S2 (pins 2/3/4) at 44.1 kHz through the Teensy Audio library and plays one 0.8 s 3 kHz beep per command. It is silent at start-up, refuses to play in the first 1.5 s, and is capped at 35% of full scale.

| Beep | Heard (listener ~30 cm away) |
|---|---|
| Channel 1, 3% | No |
| Channel 1, 6%, 12%, 25% | Yes (beeps not counted separately) |
| Channel 2, 12% and 25% | Yes, both |

So the DAC, both bridge channels, the speaker cable and both speakers pass at audible frequencies. Not yet checked:
- which physical speaker each channel drives (the …305B is probably pin 1 to pin 4, which swaps them);
- the ultrasonic output (22–55 kHz), which needs the mics or a measurement mic.

### 31 Dec 2026: DAC at 192 kHz, sweep and chirps

[`firmware/chirp_192k`](firmware/chirp_192k/chirp_192k.ino) drives SAI2 directly with the README section 7 clocks: PLL4 1228.8 MHz, SAI2 root /25 = 49.152 MHz, BCLK 12.288 MHz, 2 x 32-bit I2S words per frame, 192 kHz. Same safety as speaker_beep: silent at start-up, 1.5 s settle, cap 35% FS (compile-time), 50 ms fade-in, 20 ms fade-out, one channel per command, each sound stops by itself. Setup unchanged: mic cable unplugged, speaker board on the table.

| Command | Result |
|---|---|
| `T13`: 3 kHz tone, ch 1, 25% | Heard; 0 underruns |
| `S13`, `S23`: linear 3 to 20 kHz over 2 s, 25% | Both heard, rising then fading at the top of hearing; 0 underruns |
| `C13`, `C23`: back-to-back 5 ms 22 to 55 kHz chirps for 2 s, 25% | Nothing heard (as expected); 0 underruns; output level unmeasured |

So the DAC runs at 192 kHz and both channels pass the audible band. Whether the 22–55 kHz band reaches the air waits for the mics.

### 31 Dec 2026: hand-crossed mic cable, mics pass

The second …152B cable was cut in the middle and rejoined crossed: one half flipped over, then each wire twisted to its partner and taped separately. That gives 1↔6, 2↔5, 3↔4, the same as a …152A.

| Step | Result |
|---|---|
| `firmware/mic_wiring_check`, board 1 | DATA1 and DATA2 both FLOATING (follow the pull): no longer reversed |
| `v1/firmware/mic_capture`, board 1, first try | Both mics all 0s; the board was later found not fully plugged in |
| Same, board 2 (never powered through the reversed cable) | Mic 1 ok (ones density 0.500, 0% stuck); mic 2 all 0s |
| Same, board 2, after redoing the DATA2 join | Unchanged: mic 1 ok, mic 2 all 0s |
| Same, board 1 re-seated | **PASS**: both mics ones density 0.500, 0% stuck, RMS −73 and −72 dBFS; 2343 packets, none missing, 3200 kHz |

So the board 1 mics survived the minutes on the reversed cable, and the crossed cable carries all six lines (board 1 mic 2 streams through the same DATA2 wire). Board 2 mic 2 is a fault on that board: the mic, its solder joints, or the connector seating. It has not been inspected yet.

### 31 Dec 2026: frequency range, speaker to mic

[`firmware/sweep_measure`](firmware/sweep_measure/sweep_measure.ino) plays a linear 10 to 95 kHz sweep over 4 s at 25% FS (DAC at 192 kHz) on one channel while both mics record at 3.2 MHz. [`tools/sweep_measure.py`](tools/sweep_measure.py) compares each 1 kHz band as the sweep passes it with the silence median in that band (about 5 dB means nothing). Mic board 1, hand-crossed cable, boards about 15 cm apart.

The first two runs had the mic board lying flat, its sound holes facing the ceiling or the table: weak signal on mic 1 only. Third run, mic board standing with its back (port side) facing the speakers:

| Path | 10–17 kHz | 18–37 kHz | 38–57 kHz | 60–95 kHz |
|---|---|---|---|---|
| Speaker ch 1 → mic 1 | 10–15 dB | noise | 11–18 dB | noise |
| Speaker ch 2 → mic 1 | 7–13 dB | noise | **18–25 dB** (16 dB at 57 kHz) | noise |
| Either speaker → mic 2 | noise | noise | noise | noise |

- The sweep lands at the right frequency and time, so the DAC really runs at 192 kHz.
- **Upper limit with this setup: about 57 kHz.** The signal falls about 3 dB per kHz above 55 kHz, much faster than the mic noise floor rises (about 0.6 dB per kHz), so it is a real roll-off, not just noise.
- The 18–37 kHz gap is from one mic and one placement; it needs checking on the glasses before changing the chirp band (now 22–55 kHz).
- Mic 2 streams normally (ones density 0.500) but hears nothing, not even the audible part. Suspect a blocked sound hole (flux or paste from hand fitting) or a damaged mic.

A repeat on board 1 matched: mic 1 at 17–20 dB from 40 to 58 kHz on both speakers, about 10 dB at 60 kHz, nothing at 65 kHz and above; mic 2 nothing.

Board 2, same placement: mic 1 hears the same band but about 10 dB weaker (13 dB at 40 kHz, 6–9 dB at 45–55 kHz, nothing at 20–37 kHz or 60 kHz and above). Mic 2 reads all 0s, as before. Next: inspect the sound holes on both boards (flux or paste), and use board 1 for now.

Board 1 again, boards **4 cm apart** (close to the glasses geometry), level **35% FS** (the sketch cap):

| Path | 18–23 kHz | 24–34 kHz | 35–37 kHz | 38–58 kHz | 59–66 kHz | 67–90 kHz |
|---|---|---|---|---|---|---|
| Speaker ch 1 → mic 1 | 10–16 dB | 3–15 dB (dip at 31–34) | 13–18 dB | **21–29 dB** | 13–16 dB | ≤ 12 dB, mostly noise |
| Speaker ch 2 → mic 1 | 13–18 dB | 6–15 dB (dip at 27–29) | 14–16 dB | **20–29 dB** | 11–16 dB | ≤ 13 dB, mostly noise |

So at glasses distance the whole planned 22–55 kHz band reaches the mic, the strongest part is 38–58 kHz, and the usable top is about 65 kHz. These are 1 kHz / 10 ms band figures; a matched filter over a 5 ms, 15 kHz-wide chirp adds roughly 19 dB of processing gain, so the weaker 24–34 kHz stretch should still be usable. Mic 2 still hears nothing.

A repeat at 4 cm then failed: the DAC transmitter had stalled after the previous run (sweep frequency stuck at 10 kHz, the ch 2 sweep refused as busy, so no sound). The SAI2 refill interrupt had stopped. `sweep_measure` now enables the FIFO-error interrupt, resets the TX FIFO on an underrun, runs a 20 ms watchdog in `loop()`, and reports DAC underruns in the packet header; the tool warns if the sweep frequency never advances. After uploading the fix, the repeat ran with 0 DAC underruns and matched (median SNR, mic 1, ch 1 / ch 2): 18–23 kHz 13 / 19 dB, 24–34 kHz 8 / 12 dB, 35–37 kHz 10 / 10 dB, **38–58 kHz 22 / 22 dB**, 59–66 kHz 12 / 7 dB, 67–90 kHz 9 / 6 dB. Mic 2 still nothing.

The same stall could hit `chirp_192k`, which has the old FEF handling; port the fix before using it for long runs.

### 70% FS (31 Dec)

`sweep_measure` now allows 50% and 70% FS (levels 5 and 6); 0.7 FS is the README section 7 ceiling, where the simulation shows no op-amp clipping. Board 1, 4 cm, standing up, plain side to the speakers, level 6 (70%). Clean stream: 0 missing packets, 0 mic FIFO errors, 0 DAC underruns.

| Path | 10–24 kHz | 25–34 kHz | 35–37 kHz | 38–57 kHz | 58–64 kHz | 65–94 kHz |
|---|---|---|---|---|---|---|
| Speaker ch 1 → mic 1 | 15–30 dB | 5–20 dB (dip at 31–33) | 15–24 dB | **26–35 dB** | 19–24 dB | 8–15 dB |
| Speaker ch 2 → mic 1 | 14–29 dB | 11–15 dB | 22–30 dB | **23–40 dB** | 9–21 dB | 3–16 dB |
| Speaker ch 1 → mic 2 | noise | noise | noise | 10–16 dB only at 43–53 kHz | noise | noise |
| Speaker ch 2 → mic 2 | noise | noise | noise | 12–20 dB only at 42–53 kHz | noise | noise |

- Mic 1 gained the expected ~6 dB over 35%; the whole 22–55 kHz band is now above 15 dB on channel 2, and on channel 1 except the 31–33 kHz dip.
- Mic 2 is **not dead acoustically**: at the strongest frequencies it picks up the sweep at the right time, but about 20–25 dB below mic 1, and nothing in the audible range. (First reading; see the follow-up below, which rules out a simple blockage.)

### Board 1 mic 2: diagnosis (31 Dec)

Four more 70% runs on board 1 (same 4 cm setup, all with 0 missing packets, 0 FIFO errors, 0 DAC underruns) repeat the result: mic 1 at 25–38 dB over 38–56 kHz, mic 2 only 8–20 dB at 44–54 kHz and nothing elsewhere.

**Which physical mic is "mic 2" (DATA2).** In `pcb/design.py`, M1 (DATA1) sits at x = 3.5 mm and M2 (DATA2) at x = 18.5 mm; the test pads run TP1 CLK (x = 9), TP2 DATA1 (x = 11), TP3 DATA2 (x = 13). So on the plain side, the sound hole next to the **D2** pad is M2 and the one next to **CLK** is M1. Checked with paper pressed over each hole during a sweep:

| Covered | Mic 1, 38–56 kHz | Mic 2 |
|---|---|---|
| Nothing | 25–38 dB | faint, 44–54 kHz |
| Hole by CLK | **11–21 dB** (about 15 dB lower; 10–14 kHz unchanged, as expected for paper) | unchanged |
| Hole by D2 | 26–36 dB (unaffected) | slightly lower at 44–50 kHz |

So the cable's DATA1 and DATA2 wires are not swapped, and the faulty mic is the one behind the hole on the D2 side.

**Not the wiring.** Mic 2 sends clean PDM: ones density 0.500, audio-band noise floor the same as mic 1 (about −88 dB). A bad data wire or a timing fault gives all 0s or bit errors with a far higher noise floor. The clock and power wires are shared with mic 1, which works.

**Frequency-dependent loss.** Comparing mic 2 against mic 1 with the cross-spectrum over the sweep (Welch, 8192-point segments, 4 kHz bands, four runs) gives mic 2 / mic 1:

| kHz | 8–36 | 40–48 | 48–56 |
|---|---|---|---|
| Mic 2 relative to mic 1 | below −35 dB (same as silence, not detected) | about −25 to −30 dB | **about −18 to −22 dB** (coherence 0.3–0.4) |

The loss is much larger at low frequencies. A partly blocked port would lose the highs first, so this points to a leak in the mic itself (a damaged membrane or package, which equalises pressure and removes low frequencies), or to a sealed port with mic 2 picking up only structure-borne vibration (consistent with covering its hole changing little). Neither can be cleaned: the SPH0641LU4H-1 datasheet forbids washing or brushing after reflow, ultrasonic cleaning, inserting anything in the port, vacuum over the port, and air over 30 psi.

**Decision:** replace board 1 M2 (the D2-side hole) with the one spare mic at a local microsoldering shop: low heat, short time, port aligned over the board hole, thin paste kept out of the hole, no-clean flux, no washing, no ultrasonic bath, no compressed air. Board 2 (M1 about 10 dB weak, M2 all 0s) stays the backup; ask for M2's joints to be reflowed. Re-test with `tools/sweep_measure.py -l 6` afterwards.

The proper mic cable will be ordered after the repair: JST A06SR06SR30K102A (4 in, DigiKey 455-3643-ND), since the …152A is out of stock until May 2027 and the modelled route is about 7 cm. Until then the hand-crossed …152B is in use.

### Board 1 after the M2 swap (31 Dec, evening)

A local microsoldering shop replaced board 1 M2 with the spare mic. Same setup (4 cm, standing, plain side to the speakers, 70% FS), clean stream (0 missing, 0 FIFO errors, 0 DAC underruns):

| kHz | 10–20 | 22–36 | 38–56 | 58–70 | top band over 15 dB |
|---|---|---|---|---|---|
| New M2, ch 1 / ch 2 | **51–66 / 54–60 dB** | 31–54 / 45–51 dB | **41–48 / 44–60 dB** | 33–39 / 26–45 dB | 94 / 90 kHz |
| M1, ch 1 / ch 2 | 21–30 / 17–26 dB | 7–19 / 17–23 dB | 25–32 / 21–36 dB | 10–22 / 8–20 dB | 66 / 82 kHz |

Silence floors match (both ones density 0.500, same noise PSD in every band), so the difference is sensitivity. The new M2 is about **30–40 dB louder than M1 at 10–20 kHz and 15–20 dB louder at 38–56 kHz**. Two mics of the same model 15 mm apart on one board should agree within a few dB. M1's own figures are unchanged from every earlier run, so M1 was never a healthy reference: it shows the same shape of loss as the old M2 (worst at low frequencies), only milder. The first hand fitting most likely damaged both board 1 mics.

Consequences:
- With a healthy mic, the speaker-to-mic path at 4 cm and 70% FS gives 40–60 dB per 1 kHz band over the whole 22–55 kHz chirp band and stays above 15 dB up to about 90 kHz. The earlier band limits (about 65 kHz top, the 24–34 kHz dip) were limits of M1, not of the speakers.
- M1 should be replaced too. No spare mics are left: order more SPH0641LU4H-1 and use the same shop and process that fitted the new M2.

### Sonar mode on the glasses (31 Dec)

The boards are now fitted in the printed frame: speaker board in the right rim pod, mic board (board 1, new M2) in the left rim pod with the sound holes open through notches in the pod, main board and Teensy in the left temple housing, hand-crossed mic cable taped along the rim. Speakers and mics are now about 7 cm apart, across the bridge.

[`firmware/sonar_v2`](firmware/sonar_v2/sonar_v2.ino) plays 5 ms linear chirps back to back on both speakers at once (channel 1: 22–37 kHz, channel 2: 39–55 kHz; README section 7 item 9) while both mics stream; commands `S<lvl>` / `A<lvl>` / `B<lvl>` / `X`, same safety as `sweep_measure` (silent until commanded and whenever the port is closed, 70% cap, fades). [`tools/sonar_capture.py`](tools/sonar_capture.py) decimates the PDM by 16 to 200 kHz (1000 samples per chirp), matched-filters each mic with each band's chirp (four paths), aligns on the direct peak, and plots the echo profile and the change between chirps over 0–48 cm of extra path. On a synthetic signal the two bands are separated by about 37 dB.

Glasses on the table, clean streams (0 missing packets, 0 FIFO errors, 0 DAC underruns):

| Level | spk1→mic1 | spk1→mic2 | spk2→mic1 | spk2→mic2 |
|---|---|---|---|---|
| 12% FS, direct-path SNR | 2 dB | 25 dB | 11 dB | 31 dB |
| 25% FS, direct-path SNR | 3 dB | 30 dB | 15 dB | 35 dB |

At 25%, a hand waved 10–20 cm in front of the glasses shows clearly as moving echoes in both mic 2 paths (and faintly in spk2→mic1), and the profiles go still when the hand is withdrawn. Mic 1 (still the badly fitted original) gives almost nothing in the lower band. Next: worn test (still, then mouth open/close), then replace M1.

Worn, 25% FS, glasses on the head (no discomfort or audible sound reported):

- Uncued run (still, then mouth open/close about 4 times): compared with a still baseline (chirps averaged over 50 ms), the mic 2 paths rise from −34 / −28 dB (still) to −24 / −19 dB (median while moving), with peaks at about 4.3, 6, 8 and 10 s. The chirp-to-chirp view alone is noise-limited (about −24 to −30 dB), because mouth movement is slow and its echoes are weak.
- Cued run (`--cues open,close --cue-every 2 --still 3`, the Mac says "open"/"close" every 2 s): the change relative to the start drifts upward (the glasses or head shifted), so a drift-free measure was used: change of the 50 ms-averaged profile over 0.3 s, 3–30 cm extra path. **All six cues are followed by a movement peak 1.0–1.6 s later in both mic 2 paths** (speaker 1: 6.6, 8.3, 10.3, 12.3, 14.3, 16.0 s; speaker 2: 6.6, 8.0, 10.4, 12.1, 14.3, 15.9 s, for cues at 5, 7, 9, 11, 13, 15 s), 6–10 dB above the still level. The ~1.3 s lag is the `say` start-up plus reaction and movement time. Two smaller peaks in the "still" period (about 1.6 and 2.7 s) are the start-up edge and settling.

So mouth opening and closing is detectable on the glasses with one good mic at 25% FS. Limits: only two of four paths work (M1), slow drift from the glasses moving, and the cue timing is approximate. Next: replace M1, try 35–50% FS, and record cued sessions for a first classifier.

Worn, cued, **70% FS** (same protocol; no discomfort reported). Direct-path SNR: spk1→mic1 10 dB, spk1→mic2 35 dB, spk2→mic1 16 dB, spk2→mic2 39 dB. With [`tools/sonar_events.py`](tools/sonar_events.py) (change of the 50 ms-averaged profile over 0.3 s, 3–30 cm extra path), spk1→mic2 sits flat at about −38 dB during the 3 s still period, then shows bursts **up to 20–25 dB above it** about 1 s after each "open" cue, lasting through the following "close", with quiet gaps before the next "open" (about 8.5–9.8 s and 12.5–13.8 s). spk2→mic2 shows the same bursts, 4–17 dB above still. The mic 1 paths show nothing useful. Compared with 25% FS (peaks 6–10 dB above still), 70% gives much cleaner mouth-movement events.

### Live echo picture (31 Dec)

[`tools/live_server.py`](tools/live_server.py) + [`tools/live.html`](tools/live.html): the v2 version of v1's signals page. `python v2/tools/live_server.py`, open http://localhost:8780, Enter starts/stops the chirps (level 12–70%). It streams the same processing as `sonar_capture.py` (200 kHz, complex matched filter per band, direct-peak frame grid found over the first second, 0–27 cm crop, 20 ms average, |now| − |50 ms ago|) and draws the last 6 s for all four paths in red/blue. Offline replay of a 17 s capture runs about 12× faster than real time and reproduces the direct-path SNRs. Works live on the glasses. Silent until Enter; stops on Enter, if the page stops polling for 3 s, or when the server exits.

### First digit check (31 Dec)

One sitting, glasses on throughout, 50% FS: three blocks of 20 cued digits (`sonar_capture.py --words digits --reps 2 --cue-every 2.5 --still 3`; the Mac says a digit, the wearer mouths it silently). All streams clean. [`tools/build_words.py`](tools/build_words.py) cuts one clip per cue (0.2–2.4 s after the cue, 4 paths × 160 bins × 440 frames, v1's enhanced feature: |20 ms average now| − |50 ms earlier|, scaled per path per block). [`tools/train_words.py`](tools/train_words.py) trains v1's model (ResNet-18 with one input channel per path) on RunPod, leaving one block out (40 training clips, 4 per digit), 60 epochs, vote of 3 seeds:

| Paths | Block 1 | Block 2 | Block 3 | Mean (chance 10%) |
|---|---|---|---|---|
| All four | 30% | 50% | 40% | 40.0% |
| Mic 2 only (spk1→mic2, spk2→mic2) | 55% | 50% | 40% | **48.3%** |

Results in [`results/quick_all4.json`](results/quick_all4.json) and [`results/quick_mic2.json`](results/quick_mic2.json). Dropping the faulty M1 helps. For scale: v1's first digit result (90%) trained on 150 clips; this is 40, with one working mic, and no re-wear between blocks. The digits are clearly separable above chance; more sessions and the M1 replacement are the obvious next steps.

### Board 1 M1 re-soldered (31 Dec, late)

With no spare left, the shop removed board 1's original M1 and soldered the same part back. Sonar mode on the table, 25% FS, clean stream: spk1→mic1 0.9 dB, spk2→mic1 0.9 dB (before: 3 / 15 dB), while mic 2 gave 33 / 40 dB. M1 still streams valid PDM (ones density 0.500, 6,249 unique words, no stuck pattern), but its level in every band equals its own noise floor (−134 dB at 1–8 kHz, where mic 2 picks up room noise at −124 dB; −119 dB at 39–55 kHz against mic 2's −95 dB). So M1 is now electrically alive and acoustically deaf: a blocked port or misaligned hole, or a membrane damaged by the extra heat cycles. It needs a new SPH0641LU4H-1. Board 2 was not reworked.

### Second digit sitting, re-wear test (31 Dec, late)

Mic 2 only (M1 deaf). Glasses taken off and put back on, then three more blocks of 20 digits at 50% FS, same protocol (`--tag digits_s2b1..3`); all streams clean (no missing packets, FIFO or DAC errors). `build_words.py` now records the sitting from `_s<k>b<j>` in the file name, and `train_words.py --group sitting` holds out a whole sitting. 120 clips, paths 1,3, 60 epochs, vote of 3 seeds:

| Held out | Folds | Mean (chance 10%) |
|---|---|---|
| One block of six (train on 100 clips from both sittings) | 45 / 45 / 40 / 35 / 55 / 35% | **42.5%** |
| One sitting (train on the other sitting's 60 clips) | 18.3% / 16.7% | **17.5%** |

Results in [`results/s12_mic2_blocks.json`](results/s12_mic2_blocks.json) and [`results/s12_mic2_sitting.json`](results/s12_mic2_sitting.json). Within a sitting the digits stay separable (about 40–50%), but a model from one sitting barely transfers to the other: re-wearing shifts the echo picture (fit, distance to the mouth) more than the digits differ. Doubling the data did not raise the mixed score, so the limit is the signal (one mic, two paths), not only the clip count. Next: the M1 replacement (four paths), more sittings so the model sees several fits, and a per-sitting calibration (e.g. normalising each path by its still-period profile).

### Key-press word sessions (1 Jan)

v1's protocol, ported: `python v2/tools/live_server.py`, open http://localhost:8780/collect. A session prompts each word `reps` times in random order (default digits × 2 = 20, 50% FS, 25/35/50 allowed, hard stop after 150 s). Space starts a take, the wearer mouths the word, space ends it (auto-end after 3 s); `x` redoes the last take, `q` ends and saves. The raw stream and the take boundaries (in stream samples, so exact) go to `captures/sonar_<time>_press_s<sitting>b<block>.npz`. `build_words.py` cuts each take from 0.3 s before the first press to 0.3 s after the second and centres it, zero-padded, in a 512-frame (2.56 s) window, as v1 did. Scripted end-to-end check on the Teensy at 25%: clean stream, calibrated, redo dropped the redone take, 2 clips built. Plan: several short sittings, glasses off and on between them, so the model sees several fits (v1's first 90% came from 5 sittings × 30 takes).

### First key-press result: 5 sittings, mic 2 only (31 Dec, late)

Five sittings of 20 key-press takes (each digit ×2, 50% FS), glasses off and on between sittings; all streams clean, takes 0.9–1.9 s (median 1.2 s). Leave-one-sitting-out, paths 1,3 (M1 deaf), 512-frame windows, 60 epochs, vote of 3 seeds ([`results/press5_mic2.json`](results/press5_mic2.json)):

| Held-out sitting | 1 | 2 | 3 | 4 | 5 | Mean (chance 10%) |
|---|---|---|---|---|---|---|
| Accuracy | 30% | 70% | 55% | 75% | 55% | **57.0%** |

Against the cued sittings (17.5% when a whole sitting was held out), exact key-press boundaries plus four other wearings in training lift unseen-wearing accuracy to 57% with only 80 training clips and two of four paths. Zero (9/10), Three (8/10), Eight and Two (7/10) are best; Four, Nine and One are weakest (Four → Two 4 times). Sitting 1, the first with the new page, is the outlier. v1 reached 90% with 5 sittings × 30 takes and all four paths; the new M1 and more sittings are the next steps.

### Board 1 M1 replaced with a new mic (2 Jan): still deaf

The shop fitted a new SPH0641LU4H-1 at board 1 M1. On the glasses, sonar at 25% FS, clean stream (0 missing, 0 FIFO, 0 DAC): spk1→mic1 5.3 then 2.1 dB, spk2→mic1 0.3 then 1.0 dB, while mic 2 gave 22–26 / 32 dB. In the first run M1's ones density wandered 0.34–0.72 over 5 s (M2 0.500 throughout), probably still settling after the rework; 20 s later it held 0.500. Its level is its own floor in every band (1–8 kHz −140 dB against M2's −129; 22–37 kHz −141 against −116 while chirping). So the M1 site has now given a weak mic (original), a deaf re-solder and a deaf new mic. The common factor is the site: suspect the board's M1 sound hole (solder or flux in it from the first rework) or the port landing off the hole, rather than three bad mics. Next: look through the M1 hole from the plain side under a microscope next to the M2 hole; if it is blocked, lift the mic, clear the bare hole, and fit a new mic with no paste or flux near the port.

After the shop cleared the M1 sound hole and refitted the mic (same visit): **M1 hears.** Sonar at 25% FS, clean stream, ones density 0.500 throughout: spk1→mic1 **26.6 dB**, spk2→mic1 **16.3 dB** (mic 2: 23.3 / 36.8 dB). Room noise now reaches M1 (0.1–1 kHz −103 dB, was −124). Against M2 it is about equal in the 22–37 kHz band but about 20 dB lower at 39–55 kHz (−118 against −92 dB). A blocked board hole was the cause of the deaf M1. Still to check: whether the high-band gap is the mic or its position in the frame (an off-frame test with both ports the same distance from the speakers).

Back in the (current) frame, 25% FS, clean stream: spk1→mic1 **38.0 dB**, spk1→mic2 34.3 dB, spk2→mic1 **16.8 dB**, spk2→mic2 30.8 dB. M1's 39–55 kHz band stays about 25 dB under M2's (−118 against −93 dB) in both placements, so the upper-band loss belongs to this mic or its hole, not to where it sits. Three strong paths and one weaker but usable.

### Key-press digits with all four paths (2 Jan)

Five more sittings (6–10) after the M1 fix, same protocol (20 takes, 50% FS, glasses off and on between sittings), all streams clean. Leave-one-sitting-out, 60 epochs, vote of 3 seeds:

| Training data | Paths | Held-out sittings | Mean (chance 10%) |
|---|---|---|---|
| Sittings 6–10 | all four | 30 / 80 / 50 / 60 / 80% | **60.0%** ([results](results/press4p_all4.json)) |
| Sittings 6–10 | mic 2 only | 40 / 80 / 55 / 60 / 65% | **60.0%** ([results](results/press4p_mic2.json)) |
| Sittings 1–10 | mic 2 only | 25 / 75 / 75 / 80 / 60 / 35 / 75 / 50 / 70 / 85% | **63.0%** ([results](results/press10_mic2.json)) |

- With 80 training clips, adding M1 does not change the mean (60% either way), though the all-four model is better on sitting 10 (80 against 65%) and on Four, Five and One. The weak spk2→mic1 path and the small data set limit what the extra paths can add so far.
- Doubling the training data (180 clips from ten sittings, mic 2 paths only) lifts the mean to 63%, and to 71% if the first sitting of each day is left aside.
- **The first sitting of each day is always the worst** (sitting 1: 30% then 25%; sitting 6: 30–40% then 35%). Likely the wearer warming up (mouthing style settles after the first 20 words) or the fit changing most at the first wear. A short warm-up sitting before recording, marked as practice, would test this.
- Confusions: Nine ↔ Eight and Six ↔ Nine, as in v1.

Six more sittings the same evening (11 = warm-up, then 12–16), all streams clean. Leave-one-sitting-out, 60 epochs, vote of 3 seeds:

| Training data | Paths | Mean (chance 10%) | Sittings 12–16 |
|---|---|---|---|
| Sittings 6–16 (220 clips) | all four | **76.8%** ([results](results/press_p11_all4.json)) | 65 / 85 / 80 / 100 / 90% (84%) |
| Sittings 6–16 | mic 2 only | 75.5% ([results](results/press_p11_mic2.json)) | 65 / 70 / 75 / 95 / 75% (76%) |
| Sittings 1–16 (320 clips, two days) | mic 2 only | 71.2% ([results](results/press_p16_mic2.json)) | 75 / 70 / 70 / 90 / 70% (75%) |

- More sittings from one day lift the four-path model from 60% to 77%; on the latest five sittings the four paths beat mic 2 alone by about 8 points (84 against 76%).
- Adding the previous day's sittings (mic 2 only) does not help (71.2%): the fit or wearer changed between days more than more data can cover yet.
- The warm-up sitting (11) scored 80%, so the weak first sittings of each day were not simply warm-up; sitting 6 (first after a long break) stays the weakest (30% four paths).

### Why v2's echo pictures look different from v1's and from the papers (2 Jan)

Compared on real recordings: v1 session s19 (digits, key press, 18–24 / 25–31 kHz, 100 kHz, plain correlation) against v2 sitting 15 (22–37 / 39–55 kHz, 200 kHz, complex envelope). Figures: [pictures](results/v1_vs_v2_pictures.png), [point spread and profiles](results/v1_vs_v2_psf_profiles.png); numbers: [contrast](results/v1_vs_v2_contrast.json), [column test](results/v1_vs_v2_column.json).

What makes the pictures look different:
1. **Processing.** v1 (like EchoSpeech and SoniSpeech) takes |plain correlation|, which keeps the carrier: every echo becomes fine horizontal fringes. v2 takes the complex envelope, which is smooth. The same v2 data processed v1-style shows the fringes again (right column of the figure).
2. **Range detail.** One reflector spreads over 7.2 cm of path in v1 (6 kHz per band) and 2.6–2.9 cm in v2 (15–16 kHz). Features are 2.5× thinner in range. Range sidelobes are the same in both (−13.4 / −13.7 dB).
3. **Reach.** v1's word bursts sit at 0–10 cm extra path; v2's fill 0–27 cm. It is not the frame moving: speaker 1's direct sound changes only 0.2–0.6 dB over 200 ms during words (v1: 1.5–3.8 dB), the changes at 2–8 cm and 15–27 cm are uncorrelated (−0.08 to 0.27), dividing each frame by its direct level changes nothing, and a Hann-windowed reference (lower sidelobes) changes contrast by only −1.2 to +1.8 dB. So they are real echoes from farther parts of the face (chin, jaw, throat) that v1 was too weak to see.

Is the wider band a problem? Not on this evidence:
- Movement contrast per word (90th percentile of the 20/50 ms feature inside a take against the quiet median) is **4–19 dB on v2** against **2–8 dB on v1**.
- Splitting each v2 chirp into lower and upper halves: similar contrast (spk1→mic2 9.5 / 11.2 dB, spk2→mic2 18.5 / 17.5 dB). Only spk2→mic1 is weak in its upper half (6.2 / 3.8 dB), which is M1's weak 39–55 kHz response, not the band.
- Speaker 2's direct sound wobbles more than speaker 1's (1.3–3.3 against 0.2–0.6 dB), as expected from a 6–9 mm wavelength. It is more sensitive to the mouth and also to small fit changes, which may be one reason sittings on different days transfer poorly.
- v1-style plain correlation on v2 data gives 1.5–3 dB more contrast (the fringes follow sub-millimetre phase changes). Trained on 21 sittings it wins, 89.5% against 85.2% (next section), and is now the default.
- Still open: cross-talk from speaker 1's harmonics (44–74 kHz) into speaker 2's band (the ch2 filter passes a same-level 2nd harmonic at −17 dB). It can't be separated with both speakers on; it needs a one-speaker capture (`sonar_capture.py --mode 1`).

### Ten more key-press sittings; v1-style processing becomes the default (2 Jan)

Sittings 17–26 the next evening (17 = first of the day), 20 digits each at 50% FS, all streams clean. Leave-one-sitting-out over sittings 6–26 (420 clips, two days), 60 epochs, vote of 3 seeds, one RTX 4090 pod per run:

| Training data | Processing | Paths | Mean (chance 10%) | Sittings 6–16 | Sittings 17–26 |
|---|---|---|---|---|---|
| Sittings 6–26 | **plain correlation (v1 style)** | all four | **89.5%** ([results](results/press_p21_real_all4.json)) | 92.7% | 86.0% |
| Sittings 6–26 | complex envelope | all four | 85.2% ([results](results/press_p21_all4.json)) | 86.8% | 83.5% |
| Sittings 6–26 | complex envelope | mic 2 only | 79.8% ([results](results/press_p21_mic2.json)) | | |
| Sittings 17–26 only | complex envelope | all four | 73.0% ([results](results/press_today_all4.json)) | | |

- **More sittings help most**: the same four-path model goes from 76.8% (11 sittings) to 85.2% (21), and sittings from two days now mix well. Trained on one day's 10 sittings alone it reaches only 73%.
- **v1-style plain correlation beats the complex envelope by 4.3 points** and is never more than 5 points behind on any sitting. It rescues the weakest sitting (6: 45% → 90%). The fringes follow sub-millimetre movement, as the contrast test suggested. `build_words.py` and `live_server.py` now use it by default (`--complex` for the old way).
- Both mics matter: four paths beat mic 2 alone by 5 points.
- First sitting of the day is still the weakest (17: 65–70%), and the last one dropped too (26: 60% complex, 80% v1 style), probably tiredness or the fit shifting.
- Confusions (v1 style): Six → Eight / Nine (4 each), Three → One (6), Two → Four (4).

