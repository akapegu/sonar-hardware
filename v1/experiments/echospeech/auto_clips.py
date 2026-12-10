#!/usr/bin/env python3
"""Clips cut the way the hands-free demo cuts them: replay each session through the live word detector.

    .venv/bin/python v1/experiments/echospeech/auto_clips.py [--k-on 2.5 --hang 0.5] [--force]

Training clips from build_dataset.py are cut at the space-bar presses, but the demo cuts at the
word detector's boundaries, and a model trained only on press cuts did 20 points worse on detector
cuts (45 vs 63 of 84). This replays raw_words.npy through LiveView + WordDetector exactly as the
demo does, matches each detected word to the take it overlaps (a take split into several detections
is merged from the first start to the last end) and cuts features over that span with the same 0.3 s
padding, saving captures/echospeech/<person>/<session>/clips_auto.npz (same layout as clips_enhanced)
plus detection counts (takes found, split, extra triggers).
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT.parent  # repo root: captures/ and models/ live here, code lives in v1/
sys.path.insert(0, str(HERE))
from build_dataset import FRAME, FS, PAD_S, decode_pdm, session_profiles_fn  # noqa: E402
from live_view import LiveView  # noqa: E402
from word_detect import WordDetector  # noqa: E402

MATCH_S = 0.2  # a detection belongs to a take if it overlaps the take widened by this much
START_SHIFT_S = 0.1  # detector starts a median 0.1 s before the key press


def fixed_window(a, b, secs):
    """Cut that matches press-cut training clips: secs long from the detected start (+0.1 s)."""
    a = a + int(START_SHIFT_S * FS)
    return a, a + int(secs * FS)


def detect(words, k_on, hang):
    lv, segs = LiveView(), []
    det = WordDetector(lv.frame_sample, lambda a, b: segs.append((a, b)), k_on=k_on, hang_s=hang)
    lv.listeners.append(det)
    for a in range(0, len(words), 40000):
        lv.feed(words[a:a + 40000])
    return segs


def build(sdir, k_on=2.5, hang=0.5, fixed=0.0, out="clips_auto.npz"):
    meta = json.load(open(sdir / "events.json"))
    words = np.load(sdir / "raw_words.npy")
    segs = detect(words, k_on, hang)
    audio = np.stack([decode_pdm(np.ascontiguousarray(words[1::2])), decode_pdm(np.ascontiguousarray(words[0::2]))])
    feats, start = session_profiles_fn(audio)
    clips, labels, order, used, split = [], [], [], set(), 0
    m = int(MATCH_S * FS)
    for i, e in enumerate(meta["events"]):
        if e.get("redo") or "end" not in e:
            continue
        ov = [j for j, (a, b) in enumerate(segs) if a < e["end"] + m and b > e["start"] - m]
        if not ov:
            continue
        used.update(ov)
        split += len(ov) > 1
        a, b = segs[ov[0]][0], segs[ov[-1]][1]
        if fixed:  # demo's fixed window: the detected start is reliable, the end often runs long
            a, b = fixed_window(a, b, fixed)
        s0, s1 = max(0, a - int(PAD_S * FS)), min(audio.shape[1] - FRAME, b + int(PAD_S * FS))
        if s1 - s0 < 4 * FRAME:
            continue
        clips.append(feats(s0, s1, "enhanced").astype(np.float16))
        labels.append(e["command"])
        order.append(i)
    takes = sum(1 for e in meta["events"] if not e.get("redo") and "end" in e)
    arr = np.empty(len(clips), dtype=object)
    arr[:] = clips
    stats = dict(takes=takes, found=len(clips), split=split, extra=len(segs) - len(used), k_on=k_on, hang=hang,
                 fixed=fixed)
    np.savez_compressed(sdir / out, clips=arr, labels=np.array(labels), order=np.array(order),
                        frame_start=start, mode="enhanced", stats=json.dumps(stats))
    return sdir, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k-on", type=float, default=2.5)
    ap.add_argument("--hang", type=float, default=0.5)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--fixed", type=float, default=0.0, help="cut a window this long from the detected start (s)")
    ap.add_argument("--out", default="clips_auto.npz")
    a = ap.parse_args()
    todo = [ev.parent for ev in sorted((REPO / "captures" / "echospeech").glob("*/*/events.json"))
            if "_trash" not in ev.parts and (a.force or not (ev.parent / a.out).exists())]
    tot = dict(takes=0, found=0, split=0, extra=0)
    with ProcessPoolExecutor(a.jobs) as ex:
        for sdir, st in ex.map(build, todo, [a.k_on] * len(todo), [a.hang] * len(todo),
                                [a.fixed] * len(todo), [a.out] * len(todo)):
            print(f"{sdir.parent.name}/{sdir.name}: {st}", flush=True)
            for k in tot:
                tot[k] += st[k]
    print("total", tot)


if __name__ == "__main__":
    main()
