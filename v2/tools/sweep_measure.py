#!/usr/bin/env python3
"""Measure how high the v2 speaker -> mic path works, using firmware/sweep_measure.

Records 1.5 s of silence, then a 10 -> 95 kHz sweep on speaker channel 1, then on channel 2,
while both mics record. For each mic and channel it compares the sweep's peak level in every
1 kHz band with the silence noise floor in that band, and prints the SNR.

Usage:  python v2/tools/sweep_measure.py [-p PORT] [-l LEVEL 0..6] [--channels 12]
Writes captures/sweep_<time>.npz and .png (captures/ is git-ignored).
"""
import argparse
import glob
import struct
import sys
import time
from pathlib import Path

import numpy as np

HDR = struct.Struct("<4sIIIIIHHBBH")
MAGIC = b"SNR1"
FS_PDM = 3_200_000
DEC = 8                      # 3.2 MHz -> 400 kHz
FS = FS_PDM // DEC
SNR_OK_DB = 15.0


def find_port():
    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not ports:
        sys.exit("No Teensy serial port found.")
    return ports[0]


def capture(port, schedule, total_s):
    """schedule: list of (time_s, command). Returns words (u16) and per-packet tags."""
    import serial

    chunks, tags = [], []
    with serial.Serial(port, timeout=0.05) as ser:
        ser.reset_input_buffer()
        buf = bytearray()
        t0 = time.time()
        pending = list(schedule)
        while time.time() - t0 < total_s:
            if pending and time.time() - t0 >= pending[0][0]:
                ser.write((pending.pop(0)[1] + "\n").encode())
            buf += ser.read(ser.in_waiting or 1)
            while True:
                i = buf.find(MAGIC)
                if i < 0:
                    del buf[:-3]
                    break
                if len(buf) - i < HDR.size:
                    del buf[:i]
                    break
                _, seq, us, tw, dw, fe, n, khz, nm, ch, f = HDR.unpack_from(buf, i)
                end = i + HDR.size + 2 * n
                if len(buf) < end:
                    del buf[:i]
                    break
                chunks.append(np.frombuffer(bytes(buf[i + HDR.size:end]), "<u2"))
                tags.append((seq, dw, fe, khz, ch, f))
                del buf[:end]
    if not tags:
        sys.exit("No packets. Is firmware/sweep_measure uploaded?")
    return chunks, np.array(tags, dtype=np.int64)


def pdm_to_audio(words):
    from scipy.signal import resample_poly

    bits = np.unpackbits(words.astype(">u2").view(np.uint8))
    x = resample_poly(bits.astype(np.float32) * 2 - 1, 1, DEC)
    return x - x.mean()


def band_db(x):
    """Per-frame power in 1 kHz bands, dB. Returns (band centres kHz, frames x bands)."""
    from scipy.signal import stft

    f, _, Z = stft(x, FS, nperseg=4096, noverlap=2048)
    p = np.abs(Z[:, 8:-8]) ** 2  # drop ~40 ms at each end: filter start-up transients look like clicks
    edges = np.arange(0, FS / 2 + 1, 1000)
    cent = (edges[:-1] + 500) / 1000
    out = np.empty((p.shape[1], len(cent)))
    for k in range(len(cent)):
        sel = (f >= edges[k]) & (f < edges[k + 1])
        out[:, k] = 10 * np.log10(p[sel].mean(axis=0) + 1e-30)
    return cent, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--port")
    ap.add_argument("-l", "--level", default="3", help="0..6 = 3/6/12/25/35/50/70%% FS (default 25%%)")
    ap.add_argument("--channels", default="12")
    ap.add_argument("--npz", help="re-analyse a saved capture instead of recording")
    a = ap.parse_args()

    if a.npz:
        d = np.load(a.npz)
        tags = d["tags"]
        chunks = list(d["words"].reshape(len(tags), -1))
    else:
        port = a.port or find_port()
        schedule, t = [], 1.5
        for ch in a.channels:
            schedule.append((t, f"W{ch}{a.level}"))
            t += 5.0
        print(f"Recording {t:.1f} s from {port}: silence, then sweeps on channel(s) {a.channels} ...")
        chunks, tags = capture(port, schedule, t)
    seq, dw, fe, khz, chs, fq = tags.T
    gaps = int(np.sum(np.diff(seq) != 1))
    rx_err, tx_err = fe[-1] & 0xFFFF, fe[-1] >> 16
    print(f"packets {len(seq)}, missing {gaps}, dropped words {dw[-1]}, mic FIFO errors {rx_err}, "
          f"DAC underruns {tx_err}, mic clock {khz[-1]} kHz")
    playing = fq[chs > 0]
    if len(playing) and playing.max() <= playing.min():
        print("WARNING: sweep frequency never advanced: the DAC transmitter is stalled")
    if gaps or dw[-1] or khz[-1] != 3200:
        print("WARNING: stream not clean; results may be off")

    first_sweep = int(np.argmax(chs > 0)) if np.any(chs > 0) else len(chs)
    segs = {"silence": [i for i in range(first_sweep) if i > 20]}  # skip the first 50 ms
    for ch in a.channels:
        segs[f"ch{ch}"] = [i for i in range(len(chs)) if chs[i] == int(ch)]
    for name, idx in segs.items():
        if len(idx) < 50:
            sys.exit(f"Segment {name} too short ({len(idx)} packets); did the sweep start?")

    res = {}
    for m in range(2):
        for name, idx in segs.items():
            w = np.concatenate([chunks[i][m::2] for i in idx])
            ones = float(np.unpackbits(w.view(np.uint8)).mean())
            cent, db = band_db(pdm_to_audio(w))
            res[(m, name)] = (ones, db)

    lo = (cent >= 10) & (cent <= 95)
    print(f"\nSNR in dB (sweep level as it passes, minus silence median), 1 kHz bands; "
          f"usable = {SNR_OK_DB:.0f} dB+. ~5 dB = nothing (noise peaks)")
    cols = [(m, f"ch{ch}") for ch in a.channels for m in range(2)]
    print("  kHz  " + "  ".join(f"spk{c[-1]}->mic{m + 1}" for m, c in cols))
    snr = {}
    for m, c in cols:
        noise = np.median(res[(m, "silence")][1], axis=0)
        db = res[(m, c)][1]
        hop = 2048 / FS
        tf = (np.arange(db.shape[0]) + 8) * hop          # frame times from segment start
        peak = np.full(len(cent), np.nan)
        for k, fk in enumerate(cent * 1000):
            if 10_000 <= fk <= 95_000:                     # sweep 10 -> 95 kHz over 4 s
                te = (fk - 10_000) / (85_000 / 4.0)
                near = np.abs(tf - te) < 0.06
                if near.any():
                    peak[k] = db[near, k].max()
        snr[(m, c)] = peak - noise
    for k in np.where(lo)[0]:
        if int(cent[k] - 0.5) % 5 == 0:
            print(f"  {cent[k] - 0.5:4.0f}  " + "  ".join(f"{snr[c][k]:11.1f}" for c in cols))

    print("\nHighest frequency where the path still works:")
    for m, c in cols:
        s = snr[(m, c)]
        s = np.nan_to_num(s, nan=0.0)
        ok = np.where(lo & (s >= SNR_OK_DB))[0]
        top = cent[ok[-1]] if len(ok) else float("nan")
        # continuous: walk up from 20 kHz until the first 3 kHz run below the threshold
        k = int(np.argmin(np.abs(cent - 20.5)))
        while k + 3 < len(cent) and np.any(s[k:k + 3] >= SNR_OK_DB):
            k += 1
        print(f"  speaker ch{c[-1]} -> mic {m + 1}: continuous to ~{cent[k]:.0f} kHz, "
              f"last band over {SNR_OK_DB:.0f} dB at {top:.0f} kHz")
    for m in range(2):
        print(f"  mic {m + 1} ones density (silence): {res[(m, 'silence')][0]:.3f}")

    out = Path(__file__).resolve().parents[2] / "captures"
    out.mkdir(exist_ok=True)
    stem = out / time.strftime("sweep_%Y%m%d_%H%M%S")
    np.savez_compressed(f"{stem}.npz", tags=tags, words=np.concatenate(chunks), cent=cent,
                        **{f"snr_m{m + 1}_{c}": snr[(m, c)] for m, c in cols})
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 5))
    for m, c in cols:
        ax.plot(cent[lo], snr[(m, c)][lo], lw=1.5, label=f"speaker {c[-1]} -> mic {m + 1}")
    ax.axhline(SNR_OK_DB, color="0.5", ls="--", lw=1)
    ax.text(11, SNR_OK_DB + 1, "usable", color="0.4")
    ax.axvspan(22, 55, color="0.9", zorder=0)
    ax.text(38.5, ax.get_ylim()[1] * 0.95 if ax.get_ylim()[1] > 0 else 1, "current chirp band",
            ha="center", color="0.4")
    ax.set(xlabel="frequency (kHz)", ylabel="sweep above noise (dB)", xlim=(10, 95),
           title="v2 speaker -> mic: signal above the noise floor, 10-95 kHz sweep")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{stem}.png", dpi=130)
    print(f"\nsaved {stem}.npz and {stem}.png")


if __name__ == "__main__":
    main()
