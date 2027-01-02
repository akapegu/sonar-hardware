#!/usr/bin/env python3
"""Cut word clips from cued v2 sonar sessions (sonar_capture.py --words ...) for training.

Per capture: 200 kHz audio per mic, plain (real) matched filter per band as in v1 (it keeps the
carrier fringes; --complex for the envelope), 1000-sample frame grid with
each path's direct peak found over the chirp period, crop 160 bins from 20 samples before the direct
peak (about 0-27 cm extra path), then the v1 "enhanced" feature: |4-frame average now| minus
|4-frame average 50 ms earlier|. One clip per cue, from CUE0 to CUE1 seconds after the cue.
Key-press sessions (live_server.py /collect, files *_press_s<k>b<j>.npz): as v1, each take runs from
PAD s before the first space to PAD s after the second; it is centred in a PRESS_T-frame window and
everything outside the take is zero. Cued and key-press files can't be mixed in one output.

Usage:  python v2/tools/build_words.py captures/sonar_*_digits_b*.npz -o captures/digits_v2.npz
Output: X (N, 4 paths, 160 bins, frames) float16, y (word), block (which capture), sitting (from
'_s<k>b<j>' in the file name, else 1), paths.
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sonar_capture import BANDS, FRAME, FS, chirp_ref, matched, pdm_to_200k  # noqa: E402

PRE, BINS = 20, 160
AVG, LAG = 4, 10
CUE0, CUE1 = 0.2, 2.4          # clip window after each cue (s); 'say' starts ~0.3-0.5 s late
PAD, PRESS_T = 0.3, 512        # key-press takes: 0.3 s either side, in a 2.56 s window (as v1)
PATHS = ["spk1->mic1", "spk1->mic2", "spk2->mic1", "spk2->mic2"]


def features(path, real=True):
    d = np.load(path)
    tags, words = d["tags"], d["words"]
    mask = tags[:, 4]
    spp = 512
    on = np.where(mask > 0)[0]
    s0, s1 = (on[0] + 40) * spp, (on[-1] - 10) * spp
    n_fr = (s1 - s0) // FRAME
    x = [pdm_to_200k(words[m::2]) for m in range(2)]
    crops = []
    for b in (1, 2):
        ref = chirp_ref(*BANDS[b])
        if real:                      # v1 / EchoSpeech style: plain correlation, keeps the carrier fringes
            ref = np.real(ref)
        for m in range(2):
            y = matched(x[m], ref)
            fr = np.abs(y[s0:s0 + n_fr * FRAME]).reshape(n_fr, FRAME)
            dpk = int(np.argmax(fr[: min(n_fr, 400)].mean(0)))
            idx = s0 + dpk - PRE + FRAME * np.arange(n_fr - 1)[:, None] + np.arange(BINS)[None, :]
            crops.append(y[idx])                              # (frames, BINS) complex
    C = np.stack(crops)                                       # (4, frames, BINS)
    k = np.ones(AVG) / AVG
    avg = np.apply_along_axis(lambda v: np.convolve(v, k, mode="full")[:len(v)], 1, C)  # causal 4-frame mean
    E = np.zeros(C.shape, np.float32)
    E[:, LAG:] = np.abs(avg[:, LAG:]) - np.abs(avg[:, :-LAG])
    t_frame = (s0 - PRE) / FS + np.arange(C.shape[1]) / 200   # recording time (s) of each frame
    ends = d["cue_end"].astype(float) if "cue_end" in d.files else [None] * len(d["cue_t"])
    cues = list(zip(d["cue_t"].astype(float), d["cue_w"].astype(str), ends))
    return E, t_frame, cues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("captures", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--complex", action="store_true", help="complex envelope instead of v1-style plain (real) correlation")
    a = ap.parse_args()
    X, Y, B, S = [], [], [], []
    press = {"_press_" in Path(p).name for p in a.captures}
    if len(press) > 1:
        sys.exit("mix of cued and key-press captures: build them separately")
    press = press.pop()
    n = PRESS_T if press else int(round((CUE1 - CUE0) * 200))
    for bi, p in enumerate(sorted(a.captures)):
        E, t, cues = features(p, not a.complex)
        scale = np.percentile(np.abs(E), 99, axis=(1, 2), keepdims=True) + 1e-12   # per path, per capture
        E = E / scale
        for tc, w, te in cues:
            if press:
                j0, j1 = np.searchsorted(t, [tc - PAD, te + PAD])
                if j1 - j0 < 40:
                    continue
                if j1 - j0 > n:                       # longer than the window: keep the middle
                    c = (j0 + j1) // 2
                    j0, j1 = c - n // 2, c - n // 2 + n
                if j0 < 0 or j1 > E.shape[1]:
                    continue
                clip = np.zeros((E.shape[0], n, E.shape[2]), np.float32)
                o = (n - (j1 - j0)) // 2
                clip[:, o:o + j1 - j0] = E[:, j0:j1]
                X.append(clip.transpose(0, 2, 1).astype(np.float16))
                Y.append(w)
                B.append(bi)
                mm = re.search(r"_s(\d+)b\d+", Path(p).name)
                S.append(int(mm.group(1)) if mm else 1)
                continue
            i0 = int(np.searchsorted(t, tc + CUE0))
            if i0 + n > E.shape[1]:
                continue
            X.append(E[:, i0:i0 + n, :].transpose(0, 2, 1).astype(np.float16))   # (4, BINS, frames)
            Y.append(w)
            B.append(bi)
            mm = re.search(r"_s(\d+)b\d+", Path(p).name)
            S.append(int(mm.group(1)) if mm else 1)
        print(f"{Path(p).name}: {sum(1 for b in B if b == bi)} clips")
    np.savez_compressed(a.out, X=np.stack(X), y=np.array(Y), block=np.array(B), sitting=np.array(S), paths=np.array(PATHS))
    print(f"saved {a.out}: X {np.stack(X).shape}")


if __name__ == "__main__":
    main()
