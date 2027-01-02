#!/usr/bin/env python3
"""Live echo picture for v2 (firmware/sonar_v2), like v1's signals page.

Serves a page at http://localhost:8780 that shows, for the four speaker -> mic paths, how the echo
profile is changing right now (red = stronger than 50 ms ago, blue = weaker), over the last 6 s.
Press Enter on the page to start or stop the chirps.

Processing (streaming, same maths as tools/sonar_capture.py): raw PDM -> 200 kHz (one sample per
16-bit word), plain (real) matched filter per band as in v1 (22-37 and 39-55 kHz; --complex for
the envelope instead), 1000-sample frame grid found
from the direct peak of each path over the first second, crop 0..~27 cm of extra path, 4-frame
(20 ms) coherent average, |now| - |50 ms ago|.

Key-press word sessions (like v1's collection page): open http://localhost:8780/collect. Each
session prompts words in random order; space starts a take, you mouth the word, space ends it. The
raw stream and the take boundaries are saved to captures/sonar_<time>_press_s<sitting>b<block>.npz,
which build_words.py turns into training clips. Take the glasses off and on between sittings.

Usage:  python v2/tools/live_server.py [-p PORT] [--http 8780]
SAFETY: silent until you press Enter; stops when you press Enter again, when the page stops polling
for 3 s, or when this server exits (the firmware also goes silent when the serial port closes).
Word sessions run at 50% FS at most and stop by themselves after MAX_SESSION_S.
"""
import argparse
import base64
import json
import random
import struct
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve, resample_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sonar_capture import BANDS, FRAME, FS, chirp_ref  # noqa: E402
from sweep_measure import find_port  # noqa: E402

HDR = struct.Struct("<4sIIIIIHHBBH")
MAGIC = b"SNR1"
PRE, BINS = 20, 160            # crop: 20 samples before the direct peak, 160 bins (0.8 ms, ~27 cm extra path)
AVG, LAG = 4, 10               # 20 ms coherent average, 50 ms difference (200 frames/s)
REAL = True                    # plain correlation (v1 style, keeps carrier fringes): 89.5% vs 85.2% on digits (21 sittings)
KEEP = 1200                    # 6 s shown
SKIP_S, CAL_S = 0.25, 1.0      # ignore the fade-in, then find the direct peaks over 1 s
LEVELS = {"12": "2", "25": "3", "35": "4", "50": "5", "70": "6"}
COLLECT_LEVELS = ("25", "35", "50")   # word sessions are longer: 50% FS at most
MAX_SESSION_S = 150.0
MAX_TAKE_S = 3.0
DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
CAPTURES = HERE.parents[1] / "captures"
PATHS = ["spk 1 (22–37 kHz) → mic 1", "spk 1 (22–37 kHz) → mic 2",
         "spk 2 (39–55 kHz) → mic 1", "spk 2 (39–55 kHz) → mic 2"]


class Live:
    """Streaming processor. feed() takes interleaved words (mic1, mic2, ...) as the Teensy sends them."""

    def __init__(self):
        self.lock = threading.Lock()
        refs = [chirp_ref(*BANDS[b]) for b in (1, 2)]
        self.refc = [np.conj((np.real(r) if REAL else r)[::-1]) for r in refs]
        self.reset()

    def reset(self):
        self.words = [np.zeros(0, np.uint16), np.zeros(0, np.uint16)]
        self.done = 0                # words per mic already decoded
        self.base = 0                # absolute word index of self.words[m][0]
        self.chunk, self.ov = 20_000, 2_000
        self.x = [np.zeros(0), np.zeros(0)]          # decoded 200 kHz audio not yet filtered
        self.xpos = 0                                # absolute sample index of self.x[m][0]
        self.y = {}                                  # (band, mic) -> complex matched-filter output
        self.ypos = 0
        self.on_sample = None        # absolute sample index where chirps started
        self.grid = None             # absolute sample index of frame 0
        self.dpk = None              # direct peak offset per path
        self.snr = [0.0] * 4
        self.noise = [None] * 4
        self.frame = 0
        self.hist = deque(maxlen=AVG + LAG + 1)
        self.out = deque(maxlen=KEEP)
        self.scale = np.full(4, 1e-9)

    def start_at(self, sample):
        with self.lock:
            self.on_sample = sample

    def feed(self, inter):
        self.words[0] = np.concatenate([self.words[0], inter[0::2]])
        self.words[1] = np.concatenate([self.words[1], inter[1::2]])
        while min(len(w) for w in self.words) + self.base - self.done >= self.chunk + self.ov:
            self._decode()

    def _decode(self):
        a = max(0, self.done - self.ov)
        b = self.done + self.chunk + self.ov
        for m in range(2):
            w = self.words[m][a - self.base:b - self.base]
            bits = np.unpackbits(w.astype(">u2").view(np.uint8)).astype(np.float32) * 2 - 1
            xx = resample_poly(bits, 1, 16)          # one 200 kHz sample per word
            lo = self.done - a
            self.x[m] = np.concatenate([self.x[m], xx[lo:lo + self.chunk]])
        self.done += self.chunk
        nb = max(0, self.done - self.ov)
        for m in range(2):
            self.words[m] = self.words[m][nb - self.base:]
        self.base = nb
        self._filter()

    def _filter(self):
        n = len(self.x[0]) - (FRAME - 1)
        if n <= 0:
            return
        for bi in range(2):
            for m in range(2):
                yy = fftconvolve(self.x[m][:n + FRAME - 1], self.refc[bi], mode="valid")
                key = (bi, m)
                self.y[key] = np.concatenate([self.y.get(key, np.zeros(0, complex)), yy])
        for m in range(2):
            self.x[m] = self.x[m][n:]
        self.xpos += n
        self._track_noise()
        self._frames()

    def _track_noise(self):
        # noise reference for the SNR readout: median |y| before the chirps start
        if self.on_sample is None:
            for p, key in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
                yy = self.y[key][-20_000:]
                if len(yy):
                    self.noise[p] = float(np.median(np.abs(yy)))
            self._trim(keep=FRAME * 4)

    def _trim(self, keep):
        L = len(self.y[(0, 0)])
        if L > keep:
            cut = L - keep
            for k in self.y:
                self.y[k] = self.y[k][cut:]
            self.ypos += cut

    def _frames(self):
        if self.on_sample is None:
            return
        keys = [(0, 0), (0, 1), (1, 0), (1, 1)]
        if self.grid is None:
            g0 = max(self.on_sample + int(SKIP_S * FS), self.ypos)
            need = g0 + int(CAL_S * FS) // FRAME * FRAME
            if self.ypos + len(self.y[keys[0]]) < need + FRAME:
                return
            nf = (need - g0) // FRAME
            dpk = []
            for p, k in enumerate(keys):
                seg = np.abs(self.y[k][g0 - self.ypos:g0 - self.ypos + nf * FRAME]).reshape(nf, FRAME)
                prof = seg.mean(0)
                d = int(np.argmax(prof))
                dpk.append(d)
                if self.noise[p]:
                    self.snr[p] = float(20 * np.log10(prof[d] / self.noise[p]))
            with self.lock:
                self.dpk, self.grid, self.frame = dpk, g0, 0
        avail_end = self.ypos + len(self.y[keys[0]])
        while True:
            f0 = self.grid + self.frame * FRAME
            if f0 + max(self.dpk) - PRE + BINS + FRAME > avail_end:
                break
            crop = np.stack([self.y[k][f0 + d - PRE - self.ypos:f0 + d - PRE - self.ypos + BINS]
                             for k, d in zip(keys, self.dpk)])
            self.hist.append(crop)
            if len(self.hist) >= AVG + LAG:
                h = list(self.hist)
                now = np.abs(np.mean(h[-AVG:], axis=0))
                before = np.abs(np.mean(h[-AVG - LAG:-LAG], axis=0))
                e = now - before
                with self.lock:
                    self.scale = 0.995 * self.scale + 0.005 * np.percentile(np.abs(e), 99, axis=1).clip(1e-9)
                    self.out.append(e)
            self.frame += 1
        self._trim(keep=self.ypos + len(self.y[keys[0]]) - (self.grid + self.frame * FRAME - FRAME))

    def snapshot(self):
        with self.lock:
            if not self.out:
                return None
            a = np.stack(self.out, axis=-1)      # (4, BINS, F)
            s = self.scale.copy()
        img = np.clip(a / (2.5 * s[:, None, None]), -1, 1)
        return ((img + 1) * 127.5).astype(np.uint8)


class Device:
    def __init__(self, port):
        import serial

        self.ser = serial.Serial(port, timeout=0.05)
        self.lock = threading.Lock()
        self.live = Live()
        self.running = False
        self.level = "25"
        self.last_poll = time.time()
        self.stats = dict(packets=0, missing=0, dropped=0, fifo=0, dac=0)
        self.words_total = 0
        self.last_seq = None
        self.rec = None              # dict while a word session is recording
        self.t_start = 0.0
        threading.Thread(target=self._reader, daemon=True).start()
        threading.Thread(target=self._watchdog, daemon=True).start()

    def send(self, s):
        try:
            self.ser.write((s + "\n").encode())
        except Exception:
            pass

    def _reconnect(self):
        import serial

        try:
            self.ser.close()
        except Exception:
            pass
        while True:
            time.sleep(1.0)
            try:
                port = find_port()
                self.ser = serial.Serial(port, timeout=0.05)
                self.last_seq = None
                print(f"Teensy back on {port}")
                return
            except BaseException:
                continue

    def start(self, level, rec=None):
        with self.lock:
            self.level = level if level in LEVELS else "25"
            self.live.reset()
            self.words_total = 0
            self.want_start = True
            self.running = True
            self.rec = rec
            self.t_start = time.time()
            self.last_poll = time.time()

    def stop(self):
        self.send("X")
        with self.lock:
            self.running = False
        return self.save_session()

    # ---- key-press word sessions ----
    def session_start(self, level, reps, sitting, words):
        level = level if level in COLLECT_LEVELS else "50"
        words = words or DIGITS
        prompts = [w for w in words for _ in range(max(1, int(reps)))]
        random.shuffle(prompts)
        sitting = max(1, int(sitting))
        block = 1 + len(list(CAPTURES.glob(f"sonar_*_press_s{sitting}b*.npz")))
        rec = dict(chunks=[], tags=[], takes=[], open=None, prompts=prompts, queue=list(prompts), sitting=sitting, block=block,
                   name=time.strftime("sonar_%Y%m%d_%H%M%S") + f"_press_s{sitting}b{block}", level=level)
        self.start(level, rec)
        return dict(total=len(prompts), word=prompts[0], sitting=sitting, block=block, level=level)

    def now_s(self):
        with self.lock:
            return self.words_total // 2 / FS

    # The server owns the word order: the page only shows what these calls return.
    def _state(self, r, **kw):
        return dict(kw, word=r["queue"][0] if r["queue"] else None, n=sum(not t["redo"] for t in r["takes"]),
                    total=len(r["prompts"]))

    def take_start(self):
        r = self.rec
        if r is None or not self.running or self.live.grid is None or not r["queue"]:
            return dict(ok=False, reason="not ready")
        if r["open"] is None:
            r["open"] = (r["queue"][0], self.now_s())
        return self._state(r, ok=True)

    def take_end(self, how="space"):
        r = self.rec
        if r is None or r["open"] is None:
            return dict(ok=False)
        w, t0 = r["open"]
        t1 = min(self.now_s(), t0 + MAX_TAKE_S)
        r["takes"].append(dict(word=w, start=t0, end=t1, redo=False, how=how))
        r["open"] = None
        if r["queue"] and r["queue"][0] == w:
            r["queue"].pop(0)
        return self._state(r, ok=True, dur=round(t1 - t0, 2))

    def redo(self):
        r = self.rec
        if r is None or r["open"] is not None or not r["takes"] or r["takes"][-1]["redo"]:
            return dict(ok=False)         # only the last finished take, and only once
        r["takes"][-1]["redo"] = True
        r["queue"].insert(0, r["takes"][-1]["word"])
        return self._state(r, ok=True)

    def save_session(self):
        with self.lock:
            r, self.rec = self.rec, None
        if r is None:
            return None
        takes = [t for t in r["takes"] if not t["redo"]]
        if not takes or not r["chunks"]:
            print("word session ended with no takes: nothing saved")
            return None
        CAPTURES.mkdir(exist_ok=True)
        out = CAPTURES / (r["name"] + ".npz")
        np.savez_compressed(out, tags=np.array(r["tags"], np.int64), words=np.concatenate(r["chunks"]),
                            cue_w=np.array([t["word"] for t in takes]),
                            cue_t=np.array([t["start"] for t in takes]),
                            cue_end=np.array([t["end"] for t in takes]),
                            how=np.array([t["how"] for t in takes]),
                            level=int(r["level"]), sitting=r["sitting"], block=r["block"])
        print(f"saved {out.name}: {len(takes)} takes")
        return out.name

    def _watchdog(self):
        while True:
            time.sleep(0.5)
            if self.running and time.time() - self.last_poll > 3.0:
                print("page stopped polling: stopping the chirps")
                self.stop()
            elif self.running and self.rec is not None and time.time() - self.t_start > MAX_SESSION_S:
                print(f"word session reached {MAX_SESSION_S:.0f} s: stopping the chirps")
                self.stop()

    def _reader(self):
        buf = bytearray()
        self.want_start = False
        while True:
            try:
                buf += self.ser.read(self.ser.in_waiting or 1)
            except Exception as e:                      # USB unplugged: save what we have, then wait for it
                print(f"Teensy disconnected ({e}); waiting for it to come back")
                with self.lock:
                    self.running = False
                self.last_saved = self.save_session() or getattr(self, "last_saved", None)
                self._reconnect()
                buf = bytearray()
                continue
            while True:
                i = buf.find(MAGIC)
                if i < 0:
                    del buf[:-3]
                    break
                if len(buf) - i < HDR.size:
                    del buf[:i]
                    break
                _, seq, us, tw, dw, fe, n, khz, nm, mask, cc = HDR.unpack_from(buf, i)
                end = i + HDR.size + 2 * n
                if len(buf) < end:
                    del buf[:i]
                    break
                w = np.frombuffer(bytes(buf[i + HDR.size:end]), "<u2")
                del buf[:end]
                st = self.stats
                st["packets"] += 1
                if self.last_seq is not None and seq != self.last_seq + 1:
                    st["missing"] += 1
                self.last_seq = seq
                st["dropped"], st["fifo"], st["dac"] = dw, fe & 0xFFFF, fe >> 16
                with self.lock:
                    if not self.running:
                        continue
                    if self.rec is not None:
                        self.rec["chunks"].append(w)
                        self.rec["tags"].append((seq, dw, fe, khz, mask, cc))
                    self._handle(w, mask)

    def _handle(self, w, mask):
        if self.want_start and self.words_total >= 100_000:  # ~0.25 s of silence first (noise reference for the SNR readout)
            self.send("S" + LEVELS[self.level])
            self.want_start = False
        if mask and self.live.on_sample is None:
            self.live.start_at(self.words_total // 2)
        self.live.feed(w)
        self.words_total += len(w)


class Handler(BaseHTTPRequestHandler):
    dev = None

    def log_message(self, *a):
        pass

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        d = self.dev
        if self.path in ("/", "/index.html", "/collect"):
            b = (HERE / ("collect.html" if self.path == "/collect" else "live.html")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif self.path == "/live":
            d.last_poll = time.time()
            img = d.live.snapshot() if d.running else None
            r = dict(running=d.running, level=d.level, stats=d.stats, paths=PATHS,
                     snr=[round(s, 1) for s in d.live.snr], calibrated=d.live.grid is not None,
                     session=d.rec is not None, elapsed=round(time.time() - d.t_start, 1) if d.running else 0,
                     max_session=MAX_SESSION_S, last_saved=getattr(d, "last_saved", None))
            if img is not None:
                r.update(ready=True, bins=int(img.shape[1]), frames=int(img.shape[2]),
                         data=base64.b64encode(img.tobytes()).decode())
            else:
                r["ready"] = False
            self._json(r)
        else:
            self.send_error(404)

    def do_POST(self):
        d = self.dev
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/start":
            d.start(str(body.get("level", "25")))
            self._json(dict(ok=True))
        elif self.path == "/stop":
            d.last_saved = d.stop() or getattr(d, "last_saved", None)
            self._json(dict(ok=True, saved=d.last_saved))
        elif self.path == "/session_start":
            words = [w.strip().lower() for w in str(body.get("words", "")).split(",") if w.strip()]
            self._json(d.session_start(str(body.get("level", "50")), body.get("reps", 2),
                                       body.get("sitting", 1), words))
        elif self.path == "/take_start":
            self._json(d.take_start())
        elif self.path == "/take_end":
            self._json(d.take_end(str(body.get("how", "space"))))
        elif self.path == "/redo":
            self._json(d.redo())
        elif self.path == "/next_sitting":
            n = [int(p.stem.split("_press_s")[1].split("b")[0]) for p in CAPTURES.glob("sonar_*_press_s*b*.npz")]
            self._json(dict(sitting=max(n) if n else 1, blocks=len(n)))
        else:
            self.send_error(404)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-p", "--port")
    ap.add_argument("--http", type=int, default=8780)
    ap.add_argument("--complex", action="store_true", help="complex envelope instead of v1-style plain correlation")
    a = ap.parse_args()
    global REAL
    REAL = not a.complex
    dev = Device(a.port or find_port())
    Handler.dev = dev
    print(f"live echo picture: open http://localhost:{a.http}  (Enter on the page starts/stops the chirps)")
    print(f"key-press word sessions: open http://localhost:{a.http}/collect")
    try:
        ThreadingHTTPServer(("127.0.0.1", a.http), Handler).serve_forever()
    finally:
        dev.send("X")


if __name__ == "__main__":
    main()
