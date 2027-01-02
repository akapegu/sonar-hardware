# Bare Teensy 4.0 USB check

Leave the V2 main board and all peripherals disconnected. This sketch sets pins 2, 3, 4, 6, 8 and 21 to plain inputs in setup and starts no audio clocks. It reports uptime every half second over USB. It does not provide electrical protection, including during startup.

Run from the hardware repository root. Compile and list connected devices first.

```sh
arduino-cli compile --fqbn teensy:avr:teensy40:usb=serial v2/firmware/usb_check
arduino-cli board list
```

Only on the replacement board, replace PORT with its listed port. Uploading replaces its sketch. Close other serial monitors first.

```sh
arduino-cli upload --fqbn teensy:avr:teensy40:usb=serial -p PORT v2/firmware/usb_check
.venv/bin/python v2/tools/check_usb.py
```

The listener opens a single matching USB Serial device and sends no application data. A minute of consistent heartbeats checks USB and uptime only. No result from this test clears the assembled V2 board for power. Keep the carrier unplugged if its electrical condition is unknown.
