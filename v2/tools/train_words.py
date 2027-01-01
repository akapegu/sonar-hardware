#!/usr/bin/env python3
"""Quick word classifier for v2 clips (build_words.py), leave-one-block-out. Run on RunPod.

Model as v1 (experiments/echospeech/train_digits.py): ResNet-18 with a 4-channel input (one channel
per speaker -> mic path), plain softmax classifier. Augmentation: random time shift (+-20 frames,
circular within the clip), amplitude x U(0.95, 1.05), per-path gain +-1.5 dB.

Usage:  python train_words.py digits_v2_quick.npz [--epochs 60] [--paths 0,1,2,3] [--out results.json]
"""
import argparse
import json
import time

import numpy as np
import torch
import torch.nn as nn
import torchvision


def model(n_classes, n_in):
    m = torchvision.models.resnet18(num_classes=n_classes)
    m.conv1 = nn.Conv2d(n_in, 64, kernel_size=7, stride=2, padding=3, bias=False)
    return m


def augment(x, rng):
    x = x.copy()
    for i in range(len(x)):
        x[i] = np.roll(x[i], rng.integers(-20, 21), axis=-1)
        x[i] *= rng.uniform(0.95, 1.05)
        x[i] *= (10 ** (rng.uniform(-1.5, 1.5, size=(x.shape[1], 1, 1)) / 20)).astype(np.float32)
    return x


def train_fold(Xtr, ytr, Xte, yte, n_classes, args, dev, seed):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = model(n_classes, Xtr.shape[1]).to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=args.lr, weight_decay=1e-4)
    steps = args.epochs * int(np.ceil(len(Xtr) / args.batch))
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    lossf = nn.CrossEntropyLoss()
    for ep in range(args.epochs):
        net.train()
        order = rng.permutation(len(Xtr))
        for k in range(0, len(order), args.batch):
            idx = order[k:k + args.batch]
            xb = torch.from_numpy(augment(Xtr[idx], rng)).to(dev)
            yb = torch.from_numpy(ytr[idx]).to(dev)
            opt.zero_grad()
            lossf(net(xb), yb).backward()
            opt.step()
            sched.step()
    net.eval()
    with torch.no_grad():
        pred = net(torch.from_numpy(Xte).to(dev)).argmax(1).cpu().numpy()
    return pred


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--paths", default="0,1,2,3")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--out", default="results.json")
    ap.add_argument("--group", default="block", choices=["block", "sitting"], help="what to hold out")
    a = ap.parse_args()
    d = np.load(a.data)
    paths = [int(p) for p in a.paths.split(",")]
    X = d["X"].astype(np.float32)[:, paths]
    words = d["y"].astype(str)
    classes = sorted(set(words))
    y = np.array([classes.index(w) for w in words])
    blocks = d[a.group]
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"{len(X)} clips, {len(classes)} words, blocks {sorted(set(blocks))}, input {X.shape[1:]}, device {dev}")
    conf = np.zeros((len(classes), len(classes)), int)
    fold_acc = []
    t0 = time.time()
    for b in sorted(set(blocks)):
        tr, te = blocks != b, blocks == b
        votes = np.zeros((te.sum(), len(classes)))
        for s in range(a.seeds):
            p = train_fold(X[tr], y[tr], X[te], y[te], len(classes), a, dev, s)
            votes[np.arange(len(p)), p] += 1
        pred = votes.argmax(1)
        acc = float((pred == y[te]).mean())
        fold_acc.append(acc)
        for t, p in zip(y[te], pred):
            conf[t, p] += 1
        print(f"  hold out {a.group} {b}: {acc * 100:.1f}% ({(pred == y[te]).sum()}/{te.sum()})  [{time.time() - t0:.0f} s]")
    print(f"mean {np.mean(fold_acc) * 100:.1f}%  (chance {100 / len(classes):.1f}%)")
    print("confusion (rows = mouthed, cols = predicted):", classes)
    for i, c in enumerate(classes):
        print(f"  {c:>6s} " + " ".join(f"{v:2d}" for v in conf[i]))
    json.dump(dict(classes=classes, fold_acc=fold_acc, confusion=conf.tolist(), paths=paths,
                   epochs=a.epochs, n=len(X), group=a.group), open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
