#!/usr/bin/env python3
"""Hands-free recognition without a word detector: a CTC model reads the continuous echo stream.

The demo's hands-free mode cuts each word with an energy detector and then classifies the cut. The
detector is the weak link (a quarter of its cuts run 0.6-2 s long, it fires between words), so
hands-free scores 12-16 points below key-press cuts. Here one model reads the whole session stream
and outputs the word sequence itself (EchoSpeech's ResNet-18 + CTC, one output per 16 frames).

    .venv/bin/python v1/experiments/echospeech/stream_ctc.py build            # session streams (once)
    .venv/bin/python v1/experiments/echospeech/stream_ctc.py eval --set digits --hold s18 s19 s20 s21
    .venv/bin/python v1/experiments/echospeech/stream_ctc.py eval --set music  --hold all
    .venv/bin/python v1/experiments/echospeech/stream_ctc.py baseline          # detector + classifier, same metric

Training: random 3-10 s windows of the training sessions' streams, moved so that no take is cut,
labelled with the takes inside (in order). Windows with a redo take are skipped. Augmentation:
amplitude x U(0.95, 1.05), per-path gain +-3 dB, range shift +-2 bins, speed x U(0.9, 1.1) (the
`--aug extra` set), time masks, and a dead microphone (one mic's two paths copied over the other's,
p = 0.15, from SoniGAN).
Evaluation: the held-out session stream in 10 s windows (5 s hop, centre outputs kept), greedy CTC.
Words decoded inside a redo take are dropped. The output word sequence is aligned to the session's
takes: accuracy = (takes - substitutions - deletions) / takes, and the command error rate counts
insertions too, (S + D + I) / takes, which is what a user of the hands-free demo sees.
"""
import argparse
import glob
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(HERE))
from commands import COMMANDS  # noqa: E402

FPS = 200
STRIDE = 16  # frames per CTC output (12.5 Hz)
STREAM = "stream_enhanced.npz"


# ----------------------------------------------------------------------------- data
def build_one(sdir):
    from build_dataset import FRAME, decode_pdm, session_profiles_fn
    meta = json.load(open(sdir / "events.json"))
    words = np.load(sdir / "raw_words.npy")
    audio = np.stack([decode_pdm(np.ascontiguousarray(words[1::2])), decode_pdm(np.ascontiguousarray(words[0::2]))])
    feats, start = session_profiles_fn(audio)
    x = feats(0, audio.shape[1] - FRAME, "enhanced").astype(np.float16)
    k0 = 14  # feats(0, ...) starts at grid frame lag + avg = 14 (build_dataset._feats_fn)
    to_f = lambda s: int((s - start) // FRAME - k0)  # noqa: E731
    takes = [(to_f(e["start"]), to_f(e["end"]), e["command"], bool(e.get("redo")))
             for e in meta["events"] if "end" in e]
    np.savez_compressed(sdir / STREAM, x=x, t0=np.array([t[0] for t in takes]), t1=np.array([t[1] for t in takes]),
                        label=np.array([t[2] for t in takes]), redo=np.array([t[3] for t in takes]))
    return sdir.name, x.shape[2] / FPS, len(takes)


def sessions_of(person, words):
    out = []
    for sdir in sorted(Path(p) for p in glob.glob(str(REPO / f"captures/echospeech/{person}/s*"))):
        meta = json.load(open(sdir / "events.json"))
        if meta.get("practice") or not (sdir / STREAM).exists():
            continue
        d = np.load(sdir / STREAM)
        takes = [(int(a), int(b), str(l), bool(r)) for a, b, l, r in zip(d["t0"], d["t1"], d["label"], d["redo"])]
        if not any(t[2] in words for t in takes if not t[3]):
            continue
        out.append(dict(name=sdir.name, x=d["x"], takes=takes))
    return out


def sample_window(s, rng, vocab, min_f=600, max_f=2000, margin=10):
    """A training window of the stream that cuts no take; -> (x (4, 80, t), label ids) or None."""
    n = s["x"].shape[2]
    L = int(rng.integers(min_f, max_f + 1))
    if n <= L:
        a, b = 0, n
    else:
        a = int(rng.integers(0, n - L))
        b = a + L
    for t0, t1, _, _ in s["takes"]:  # move the edges out of any take they cut (with a small margin)
        if t0 - margin < a < t1 + margin:
            a = max(0, t0 - margin)
        if t0 - margin < b < t1 + margin:
            b = min(n, t1 + margin)
    inside = [t for t in s["takes"] if t[0] >= a and t[1] <= b]
    if any(t[3] for t in inside) or any(t[2] not in vocab for t in inside):
        return None
    return s["x"][:, :, a:b].astype(np.float32), [vocab[t[2]] + 1 for t in sorted(inside)]


def augment(x, rng, dead_mic_p=0.15, time_masks=2, time_mask_max=30):
    x = x * rng.uniform(0.95, 1.05)
    x = x * (10 ** (rng.uniform(-3, 3, size=(4, 1, 1)) / 20))
    s = int(rng.integers(-2, 3))
    if s:
        x = np.roll(x, s, axis=1)
        if s > 0:
            x[:, :s] = 0
        else:
            x[:, s:] = 0
    t = x.shape[2]
    n = max(STRIDE, int(round(t * rng.uniform(0.9, 1.1))))
    x = x[:, :, np.clip(np.round(np.linspace(0, t - 1, n)).astype(int), 0, t - 1)]
    if rng.random() < dead_mic_p:  # paths [s0m1, s0m2, s1m1, s1m2]: keep mic k, copy it over the other
        k = int(rng.integers(0, 2))
        x[[1 - k, 3 - k]] = x[[k, 2 + k]]
    for _ in range(time_masks):
        w = int(rng.integers(0, time_mask_max + 1))
        if w and x.shape[2] > w:
            a = int(rng.integers(0, x.shape[2] - w))
            x[:, :, a:a + w] = 0
    return x


# ----------------------------------------------------------------------------- model
class StreamCTC(nn.Module):
    """ResNet-18, 4 paths as channels, GroupNorm, stride 2 in time and range in 4 stages (16x in time),
    mean over range, linear -> blank + words."""

    def __init__(self, n_classes, arch="resnet18"):
        super().__init__()
        r = getattr(torchvision.models, arch)(weights=None, norm_layer=lambda c: nn.GroupNorm(32, c))
        r.conv1 = nn.Conv2d(4, 64, kernel_size=7, stride=2, padding=3, bias=False)
        r.maxpool = nn.Identity()
        self.encoder = nn.Sequential(r.conv1, r.bn1, r.relu, r.layer1, r.layer2, r.layer3, r.layer4)
        self.fc = nn.Linear(512, n_classes)

    @staticmethod
    def out_len(t):
        for _ in range(4):
            t = (t + 1) // 2
        return t

    def forward(self, x):
        h = self.encoder(x).mean(dim=2).transpose(1, 2)
        return F.log_softmax(self.fc(h), dim=-1)  # (B, T', C)


def collate(items):
    t = max(x.shape[2] for x, _ in items)
    t = (t + STRIDE - 1) // STRIDE * STRIDE
    xb = np.zeros((len(items), 4, 80, t), np.float32)
    for i, (x, _) in enumerate(items):
        xb[i, :, :, : x.shape[2]] = x
    lens = torch.tensor([StreamCTC.out_len(x.shape[2]) for x, _ in items])
    ys = [torch.tensor(y, dtype=torch.long) for _, y in items]
    return torch.from_numpy(xb), lens, torch.cat(ys) if ys else torch.zeros(0, dtype=torch.long), \
        torch.tensor([len(y) for y in ys])


def train(train_sessions, vocab, args, dev, seed):
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    scale = np.sqrt(np.mean([np.mean(s["x"].astype(np.float32) ** 2, axis=(1, 2)) for s in train_sessions],
                            axis=0))[:, None, None].astype(np.float32)
    net = StreamCTC(len(vocab) + 1, args.arch)
    if args.init:  # SoniSpeech model (another wearer, another rig): same ResNet-34 encoder layout, new output layer
        sd = torch.load(args.init, map_location="cpu", weights_only=False)["model"]
        enc = {k[len("encoder."):]: v for k, v in sd.items() if k.startswith("encoder.")}
        net.encoder.load_state_dict(enc)
        print(f"    encoder initialised from {args.init} ({len(enc)} tensors)", flush=True)
    net = net.to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=args.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, args.lr, total_steps=args.steps, pct_start=0.05)
    ctc = nn.CTCLoss(blank=0, zero_infinity=True)
    weights = np.array([s["x"].shape[2] for s in train_sessions], float)
    weights /= weights.sum()
    net.train()
    t0, run = time.time(), []
    for step in range(args.steps):
        items = []
        while len(items) < args.batch:
            s = train_sessions[rng.choice(len(train_sessions), p=weights)]
            w = sample_window(s, rng, vocab)
            if w is not None:
                items.append((augment(w[0] / scale, rng, args.dead_mic_p), w[1]))
        x, lens, y, ylens = collate(items)
        lp = net(x.to(dev))
        cdev = dev if dev == "cuda" else "cpu"  # MPS has no CTC kernel
        loss = ctc(lp.transpose(0, 1).float().to(cdev), y.to(cdev), lens.to(cdev), ylens.to(cdev))
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 5.0)
        opt.step()
        sched.step()
        run.append(float(loss))
        if (step + 1) % 500 == 0:
            print(f"    step {step + 1}/{args.steps} loss {np.mean(run[-500:]):.3f} ({time.time() - t0:.0f} s)",
                  flush=True)
    net.eval()
    return net, scale


@torch.no_grad()
def stream_logprobs(net, x, scale, dev, win=2000, hop=1000):
    """Whole-session log-probs from overlapping windows; each output step comes from the window
    where it is closest to the centre."""
    x = x.astype(np.float32) / scale
    n = x.shape[2]
    n_out = StreamCTC.out_len(n)
    out = np.zeros((n_out, net.fc.out_features), np.float32)
    best = np.full(n_out, np.inf)
    starts = list(range(0, max(1, n - win + hop), hop))
    for a in starts:
        b = min(n, a + win)
        a16 = a // STRIDE * STRIDE
        seg = x[:, :, a16:b]
        pad = (-seg.shape[2]) % STRIDE
        seg = np.pad(seg, ((0, 0), (0, 0), (0, pad)))
        lp = net(torch.from_numpy(seg)[None].to(dev))[0].float().cpu().numpy()
        o0 = a16 // STRIDE
        for k in range(lp.shape[0]):
            j = o0 + k
            if j >= n_out:
                break
            d = abs(k - lp.shape[0] / 2)
            if d < best[j]:
                best[j], out[j] = d, lp[k]
    return out


def greedy(lp, blank_penalty=0.0, allowed=None):
    """-> [(word id, output step)] (the first step of each emitted run). allowed: word ids the
    decoder may emit (the active word set, like the demo's digits/music switch); others are masked."""
    lp = lp.copy()
    lp[:, 0] -= blank_penalty
    if allowed is not None:
        mask = np.ones(lp.shape[1], bool)
        mask[0] = False
        mask[[w + 1 for w in allowed]] = False
        lp[:, mask] = -np.inf
    ids = lp.argmax(1)
    out, prev = [], 0
    for t, c in enumerate(ids):
        if c != 0 and c != prev:
            out.append((int(c) - 1, t))
        prev = c
    return out


def align(ref, hyp):
    """Levenshtein alignment -> (S, D, I)."""
    n, m = len(ref), len(hyp)
    d = np.zeros((n + 1, m + 1), int)
    d[:, 0], d[0, :] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    i, j, S, D, I = n, m, 0, 0, 0
    while i or j:
        if i and j and d[i, j] == d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            S += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i and d[i, j] == d[i - 1, j] + 1:
            D, i = D + 1, i - 1
        else:
            I, j = I + 1, j - 1
    return S, D, I


def score_session(s, hyp, classes):
    """hyp: [(word id, output step)] -> counts against the session's (non-redo) takes."""
    redo = [(t0, t1) for t0, t1, _, r in s["takes"] if r]
    keep = [classes[w] for w, t in hyp if not any(a <= t * STRIDE <= b for a, b in redo)]
    ref = [l for _, _, l, r in sorted(s["takes"]) if not r]
    S, D, I = align(ref, keep)
    return dict(session=s["name"], n=len(ref), S=S, D=D, I=I, ref=ref, hyp=keep)


def summarize(rows, label):
    n = sum(r["n"] for r in rows)
    S, D, I = (sum(r[k] for r in rows) for k in "SDI")
    print(f"{label}: takes {n}, correct {n - S - D} ({(n - S - D) / n:.1%}), substitutions {S}, missed {D}, "
          f"extra {I}; command error rate {(S + D + I) / n:.1%}")
    return dict(takes=n, correct=n - S - D, accuracy=(n - S - D) / n, S=S, D=D, I=I, cer=(S + D + I) / n)


# ----------------------------------------------------------------------------- commands
def cmd_build(a):
    todo = [ev.parent for ev in sorted((REPO / "captures" / "echospeech").glob(f"{a.person}/s*/events.json"))
            if a.force or not (ev.parent / STREAM).exists()]
    with ProcessPoolExecutor(a.jobs) as ex:
        for name, secs, n in ex.map(build_one, todo):
            print(f"{name}: {secs:.0f} s, {n} takes", flush=True)


def cmd_eval(a):
    dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    eval_words = list(COMMANDS[a.set])
    train_sets = a.train_sets or [a.set]  # --train-sets digits music: one model over both sets' sessions
    classes = [w for t in train_sets for w in COMMANDS[t]]
    vocab = {c: i for i, c in enumerate(classes)}
    allowed = [vocab[w] for w in eval_words]
    sessions = sessions_of(a.person, vocab)
    evals = [s for s in sessions if any(t[2] in eval_words for t in s["takes"])]
    hold = [s["name"] for s in evals] if a.hold == ["all"] else \
        [s["name"] for s in evals if any(s["name"].startswith(h) for h in a.hold)]
    print(f"{a.set} (training on {'+'.join(train_sets)}): {len(sessions)} sessions ({sum(s['x'].shape[2] for s in sessions) / FPS / 60:.1f} min), "
          f"holding out {len(hold)} in turn, device {dev}", flush=True)
    rows, by_bp = [], {bp: [] for bp in a.blank_penalties}
    for k, name in enumerate(hold):
        t0 = time.time()
        test = next(s for s in sessions if s["name"] == name)
        net, scale = train([s for s in sessions if s["name"] != name], vocab, a, dev, a.seed + k)
        lp = stream_logprobs(net, test["x"], scale, dev)
        for bp in a.blank_penalties:
            by_bp[bp].append(score_session(test, greedy(lp, bp, allowed), classes))
        r = by_bp[a.blank_penalties[0]][-1]
        rows.append(r)
        print(f"  {name}: {r['n'] - r['S'] - r['D']}/{r['n']} correct, S {r['S']} D {r['D']} I {r['I']} "
              f"({time.time() - t0:.0f} s)\n    ref {' '.join(r['ref'])}\n    hyp {' '.join(r['hyp'])}", flush=True)
    res = {f"bp{bp}": summarize(v, f"stream CTC, blank penalty {bp}") for bp, v in by_bp.items()}
    if a.out:
        json.dump(dict(args=vars(a), summary=res, sessions={f"bp{bp}": v for bp, v in by_bp.items()}),
                  open(a.out, "w"), indent=1)
        print("wrote", a.out)


def cmd_baseline(a):
    """The demo's hands-free pipeline on the same metric: detector cuts (clips_auto stats: takes, found,
    extra triggers) and the classifier's held-out predictions on the found takes (results/*detector.json).
    Every extra trigger shows a word in the demo, so it counts as an insertion; a missed take is a deletion."""
    for res, pat in [("digits_s18-s21_train-both_test-detector.json", ["s18", "s19", "s20", "s21"]),
                     ("music_s22-s27_train-both_test-detector.json", ["s22", "s23", "s24", "s25", "s26", "s27"])]:
        preds = json.load(open(HERE / "results" / res))
        rows = []
        for p in pat:
            sdir = Path(glob.glob(str(REPO / f"captures/echospeech/{a.person}/{p}_*"))[0])
            st = json.loads(str(np.load(sdir / "clips_auto.npz", allow_pickle=True)["stats"]))
            pr = [r for r in preds if r["session"] == sdir.name]
            wrong = sum(r["true"] != r["pred"] for r in pr)
            rows.append(dict(session=sdir.name, n=st["takes"], S=wrong, D=st["takes"] - len(pr), I=st["extra"]))
        summarize(rows, f"detector + classifier ({res.split('_')[0]})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "eval", "baseline"])
    ap.add_argument("--person", default="pegu")
    ap.add_argument("--set", default="digits", help="word set to evaluate (and train on, unless --train-sets)")
    ap.add_argument("--train-sets", nargs="+", help="train one model on these sets' sessions, e.g. digits music")
    ap.add_argument("--hold", nargs="+", default=["s18", "s19", "s20", "s21"], help="session prefixes, or all")
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--dead-mic-p", type=float, default=0.15)
    ap.add_argument("--blank-penalties", type=float, nargs="+", default=[0.0, 1.0, 2.0])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--arch", default="resnet18", choices=["resnet18", "resnet34"])
    ap.add_argument("--init", help="SoniSpeech checkpoint to start the encoder from (needs --arch resnet34)")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    {"build": cmd_build, "eval": cmd_eval, "baseline": cmd_baseline}[a.cmd](a)


if __name__ == "__main__":
    main()
