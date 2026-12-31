# v2 bring-up log

Results of the bring-up tests in [README.md §10](README.md), newest last. Each entry records what was tested, the result, and anything that changed the plan.

## Status

| Step | State |
|---|---|
| Boards fitted (mics and speakers on 2 mic boards and 2 speaker boards) | Done by a rework shop; meter checks not yet done |
| Teensy talks to the computer over USB | **Pass** (new Teensy, 31 Dec 2026) |
| Main board: 5 V and 3.3 V to GND, unpowered | Skipped (no meter yet) |
| Main board with Teensy, mic boards unplugged | **Pass**: Teensy stays connected, no USB over-current (31 Dec 2026) |
| Mic test (M1, M2 on each mic board) | Not yet |
| Speaker test (low level, one speaker at a time, off-head) | Not yet; firmware not written |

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
