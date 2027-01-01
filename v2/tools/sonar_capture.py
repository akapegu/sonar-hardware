#!/usr/bin/env python3
"""Record v2 sonar data with firmware/sonar_v2 and turn it into echo profiles.

Both speakers play 5 ms chirps back to back (channel 1: 22-37 kHz, channel 2: 39-55 kHz) while both
mics record. The mic PDM (3.2 MHz) is decimated by 16 to 200 kHz, so each chirp is exactly 1000
samples. Each mic is matched-filtered with each band's chirp, giving four paths:
speaker 1 -> mic 1, speaker 1 -> mic 2, speaker 2 -> mic 1, speaker 2 -> mic 2.
The direct speaker-to-mic peak in each path is the time reference (README section 7 item 6).

Usage:  python v2/tools/sonar_capture.py [-p PORT] [-l LEVEL 0..6] [-s SECONDS] [--mode both|1|2]
        python v2/tools/sonar_capture.py --npz captures/sonar_<time>.npz     (re-analyse)
Level default 2 (12% FS). Start low near the head; keep the speakers away from the ears.
Writes captures/sonar_<time>.npz and .png (captures/ is git-ignored).
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sweep_measure import capture, find_port  # noqa: E402  (same packet format)

FS_PDM = 3_200_000
DEC = 16
FS = FS_PDM // DEC            # 200 kHz
FRAME = 1000                  # 5 ms chirp at 200 kHz
TAPER = 40                    # 0.2 ms raised-cosine edges, as in the firmware
BANDS = {1: (22_000.0, 37_000.0), 2: (39_000.0, 55_000.0)}
PRE, POST = 20, 280           # echo window around the direct peak, samples (280 = 1.4 ms = 48 cm extra path)
C_CM_PER_SAMPLE = 34300.0 / FS
CMD = {"both": "S", "1": "A", "2": "B"}


def pdm_to_200k(words, chunk=1_000_000, ov=2_000):
    """PDM words (one mic) -> 200 kHz audio, one sample per 16-bit word. Chunked (overlap-save) so long
    recordings do not need gigabytes of memory."""
    from scipy.signal import resample_poly

    out = np.empty(len(words), np.float32)
    for s0 in range(0, len(words), chunk):
        a, b = max(0, s0 - ov), min(len(words), s0 + chunk + ov)
        bits = np.unpackbits(words[a:b].astype(">u2").view(np.uint8)).astype(np.float32) * 2 - 1
        x = resample_poly(bits, 1, DEC)
        n = min(chunk, len(words) - s0)
        out[s0:s0 + n] = x[s0 - a:s0 - a + n]
    return out - out.mean()


def chirp_ref(f0, f1):
    from scipy.signal import hilbert

    n = np.arange(FRAME)
    t = n / FS
    k = (f1 - f0) / (FRAME / FS)
    w = np.ones(FRAME)
    e = 0.5 - 0.5 * np.cos(np.pi * np.arange(TAPER) / TAPER)
    w[:TAPER], w[-TAPER:] = e, e[::-1]
    ref = w * np.sin(2 * np.pi * (f0 * t + 0.5 * k * t * t))
    return hilbert(ref)


def matched(x, ref_a):
    """y[n] = sum_k x[n + k] * conj(ref[k]); complex, so |y| is the envelope."""
    from scipy.signal import fftconvolve

    y = fftconvolve(x, np.conj(ref_a[::-1]), mode="full")
    return y[len(ref_a) - 1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--port")
    ap.add_argument("-l", "--level", default="2", help="0..6 = 3/6/12/25/35/50/70%% FS (default 12%%)")
    ap.add_argument("-s", "--seconds", type=float, default=10.0)
    ap.add_argument("--mode", default="both", choices=list(CMD))
    ap.add_argument("--npz")
    ap.add_argument("--still", type=float, default=2.0, help="seconds of chirps at the start used as the 'still' baseline")
    ap.add_argument("--cues", help="spoken cues via macOS 'say', e.g. open,close (alternating)")
    ap.add_argument("--cue-every", type=float, default=2.0, help="seconds between cues (first cue after --still + 1 s)")
    ap.add_argument("--words", help="word session: comma list (or 'digits'); each said --reps times in random order, "
                                    "one every --cue-every s; sets --seconds")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--tag", default="", help="added to the file name, e.g. digits_s01")
    a = ap.parse_args()

    word_list = None
    if a.words and not a.npz:
        ws = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"] if a.words == "digits" \
            else [w.strip() for w in a.words.split(",") if w.strip()]
        word_list = list(np.random.default_rng().permutation(ws * a.reps))
        a.seconds = a.still + 1.0 + len(word_list) * a.cue_every + 1.0
    if a.npz:
        d = np.load(a.npz)
        tags, words = d["tags"], d["words"]
        cue_times = list(zip(d["cue_t"], d["cue_w"])) if "cue_t" in d else []
        out = Path(a.npz).with_suffix("")
    else:
        port = a.port or find_port()
        total = 1.0 + a.seconds + 0.3
        sched = [(1.0, CMD[a.mode] + a.level), (1.0 + a.seconds, "X")]
        print(f"Recording {total:.1f} s from {port}: 1 s silence, then chirps ({a.mode}, level {a.level}) ...")
        cue_times = []
        if word_list:
            t_c = 1.0 + a.still + 1.0
            for wd in word_list:
                cue_times.append((t_c, wd))
                t_c += a.cue_every
        elif a.cues:
            words_c = a.cues.split(",")
            t_c, k = 1.0 + a.still + 1.0, 0
            while t_c < 1.0 + a.seconds - 0.5:
                cue_times.append((t_c, words_c[k % len(words_c)]))
                t_c += a.cue_every
                k += 1
        if cue_times:
            import subprocess
            import threading

            t_start = time.time()

            def speak():
                for tc, wd in cue_times:
                    time.sleep(max(0.0, t_start + tc - time.time()))
                    subprocess.Popen(["say", "-r", "220", wd])
            threading.Thread(target=speak, daemon=True).start()
        chunks, tags = capture(port, sched, total)
        words = np.concatenate(chunks)
        out = Path("captures") / (time.strftime("sonar_%Y%m%d_%H%M%S") + (f"_{a.tag}" if a.tag else ""))
        out.parent.mkdir(exist_ok=True)
        np.savez_compressed(out.with_suffix(".npz"), tags=tags, words=words,
                            cue_t=np.array([c[0] for c in cue_times]), cue_w=np.array([c[1] for c in cue_times]))

    seq, dw, fe, khz, mask, cc = tags.T
    gaps = int(np.sum(np.diff(seq) != 1))
    print(f"packets {len(seq)}, missing {gaps}, dropped words {dw[-1]}, mic FIFO errors {fe[-1] & 0xFFFF}, "
          f"DAC underruns {fe[-1] >> 16}, mic clock {khz[-1]} kHz")
    if gaps or dw[-1]:
        print("WARNING: data lost; frame alignment may be broken")
    if not np.any(mask > 0):
        sys.exit("No chirp packets (did the play command arrive? the firmware ignores it in the first 1.5 s)")

    spp = 512 * 16 // DEC                      # 200 kHz samples per packet per mic (1024 words / 2 mics)
    x = [pdm_to_200k(words[m::2]) for m in range(2)]
    on = np.where(mask > 0)[0]
    s0 = (on[0] + 40) * spp                    # skip ~100 ms of fade-in
    s1 = (on[-1] - 10) * spp
    sil = (25 * spp, max(on[0] - 5, 26) * spp)  # silence, after the first 60 ms
    n_fr = (s1 - s0) // FRAME
    if n_fr < 20:
        sys.exit("Too few chirp frames")

    paths, stats = {}, []
    for b, (f0, f1) in BANDS.items():
        ref = chirp_ref(f0, f1)
        for m in range(2):
            y = matched(x[m], ref)
            noise = np.median(np.abs(y[sil[0]:sil[1]]))
            fr = y[s0:s0 + n_fr * FRAME].reshape(n_fr, FRAME)
            prof = np.abs(fr).mean(axis=0)
            dpk = int(np.argmax(prof))
            # frames are 1000 samples long; for an echo window that wraps, take it from the next frame
            P = np.empty((n_fr - 1, PRE + POST), complex)
            for j, i in enumerate(dpk + np.arange(-PRE, POST)):
                P[:, j] = y[s0 + i + FRAME * np.arange(n_fr - 1)] if i >= 0 else y[s0 + FRAME + i + FRAME * np.arange(n_fr - 1)]
            peak = np.abs(P[:, PRE]).mean()
            snr = 20 * np.log10(peak / noise)
            diff = np.abs(np.diff(P, axis=0))
            motion = 20 * np.log10(np.median(diff[:, PRE + 10:]) / peak + 1e-12)
            name = f"spk{b}->mic{m + 1}"
            paths[name] = P
            stats.append((name, snr, dpk, motion))

    print("\nPath            direct-path SNR   direct peak at   frame-to-frame change (median, vs direct)")
    for name, snr, dpk, motion in stats:
        print(f"  {name:12s} {snr:9.1f} dB      sample {dpk:4d}      {motion:7.1f} dB")
    print(f"{n_fr} frames ({n_fr / 200:.1f} s) at 200 frames/s")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(paths)
    fig, ax = plt.subplots(2, 4, figsize=(18, 8), sharex=True, sharey=True)
    ext = [0, (n_fr - 1) / 200, POST * C_CM_PER_SAMPLE, -PRE * C_CM_PER_SAMPLE]
    for k, nm in enumerate(names):
        P = paths[nm]
        ref = np.abs(P[:, PRE]).mean()
        e = 20 * np.log10(np.abs(P) / ref + 1e-9)
        ax[0, k].imshow(e.T, aspect="auto", extent=ext, vmin=-50, vmax=0, cmap="magma")
        ax[0, k].set_title(f"{nm}: echo profile (dB vs direct)")
        dd = 20 * np.log10(np.abs(np.diff(P, axis=0)) / ref + 1e-9)
        ax[1, k].imshow(dd.T, aspect="auto", extent=[0, (n_fr - 2) / 200, ext[2], ext[3]], vmin=-70, vmax=-20,
                        cmap="viridis")
        ax[1, k].set_title(f"{nm}: change between chirps")
        ax[1, k].set_xlabel("time (s)")
    for r in range(2):
        ax[r, 0].set_ylabel("extra path beyond direct (cm)")
    fig.tight_layout()
    fig.savefig(out.with_suffix(".png"), dpi=80)

    # Slow movements (mouth): average 10 chirps (50 ms), compare with the still start.
    from scipy.ndimage import uniform_filter1d

    t0_rec = (on[0] + 40) * spp / FS          # recording time of frame 0 (s); cues are on the same clock
    n_still = int(a.still * 200) - 40
    fig2, ax2 = plt.subplots(2, 4, figsize=(18, 8), sharex=True)
    print("\nChange vs the still start (50 ms average, 3-30 cm extra path), dB vs direct:")
    for k, nm in enumerate(names):
        P = paths[nm]
        ref = np.abs(P[:, PRE]).mean()
        Ps = uniform_filter1d(P.real, 10, axis=0) + 1j * uniform_filter1d(P.imag, 10, axis=0)
        base = np.median(Ps[:max(n_still, 20)].real, 0) + 1j * np.median(Ps[:max(n_still, 20)].imag, 0)
        D = np.abs(Ps - base)
        t = t0_rec + np.arange(len(P)) / 200
        ax2[0, k].imshow(20 * np.log10(D / ref + 1e-9).T, aspect="auto", vmin=-55, vmax=-15, cmap="viridis",
                         extent=[t[0], t[-1], POST * C_CM_PER_SAMPLE, -PRE * C_CM_PER_SAMPLE])
        ax2[0, k].set_title(f"{nm}: change vs still start")
        e = 20 * np.log10(np.sqrt((D[:, PRE + 10:PRE + 180] ** 2).mean(1)) / ref + 1e-12)
        ax2[1, k].plot(t, e, lw=0.8)
        ax2[1, k].set_title(f"{nm}: change energy")
        ax2[1, k].set_xlabel("recording time (s)")
        ax2[1, k].grid(alpha=0.3)
        for tc, wd in cue_times:
            for r in range(2):
                ax2[r, k].axvline(tc, color="r" if str(wd) == str(cue_times[0][1]) else "c", lw=0.9, ls="--")
            ax2[1, k].text(tc, ax2[1, k].get_ylim()[1], str(wd), color="k", fontsize=8, va="top")
        still = e[: max(n_still, 20)]
        print(f"  {nm:12s} still {np.median(still):6.1f} dB   rest median {np.median(e[max(n_still, 20):]):6.1f} dB   max {e.max():6.1f} dB")
    ax2[0, 0].set_ylabel("extra path beyond direct (cm)")
    fig2.tight_layout()
    fig2.savefig(str(out) + "_motion.png", dpi=80)
    print(f"saved {out.with_suffix('.npz')}, {out.with_suffix('.png')} and {out}_motion.png")


if __name__ == "__main__":
    main()
