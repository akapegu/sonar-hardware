"""Listen for one minute of monotonic uptime from the bare Teensy USB sketch."""
import re
import time

import serial
from serial.tools.list_ports import comports


def watch(port, duration=60, clock=time.monotonic):
    start = last = clock()
    previous = None
    count = 0
    # Opening the port can catch the tail of the first line.
    while True:
        line = port.readline()
        now = clock()
        if now - last > 2.5:
            raise RuntimeError("No heartbeat for 2.5 s. Check the cable, sketch and USB connection.")
        match = re.fullmatch(rb"SONAR_USB_40 ([0-9]+)\r?\n", line)
        if not match:
            if line and count:
                raise RuntimeError("Unexpected serial data during test.")
            continue
        tick = int(match[1])
        if previous is not None:
            diff = (tick - previous) % (1 << 32)
            if not 500 <= diff < 1000:
                raise RuntimeError(f"Uptime jump from {previous} to {tick} ms. Possible reset or lost data.")
        else:
            start = now
        previous = tick
        last = now
        count += 1
        if now - start >= duration:
            return count


def main():
    candidates = [p.device for p in comports()
                  if (p.vid, p.pid) == (0x16C0, 0x0483) and not p.device.startswith("/dev/tty.")]
    if len(candidates) != 1:
        raise SystemExit(f"Expected one Teensy USB Serial device, found {len(candidates)}. "
                         "Connect only the bare Teensy running usb_check.")
    print(f"Listening on {candidates[0]} for 60 s. Leave the carrier disconnected.", flush=True)
    try:
        with serial.Serial(candidates[0], 115200, timeout=0.75) as port:
            count = watch(port)
    except (RuntimeError, OSError, serial.SerialException) as error:
        raise SystemExit(f"USB test incomplete. {error}") from error
    print(f"PASS – {count} heartbeats. Only the bare board's USB uptime was tested.")


if __name__ == "__main__":
    main()
