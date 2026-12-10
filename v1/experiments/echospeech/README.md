# Silent command recognition (EchoSpeech-style)

The glasses recognise silently mouthed words from the echoes of two ultrasonic speakers. The
SoniSpeech model does not transfer to a new wearer and device, so this follows EchoSpeech (Zhang et
al., CHI '23): a recogniser trained on the wearer's own short sessions. Two word sets are trained
for the demo: the ten **digits** and seven **music** commands.

## Results

Every number comes from sessions the model never saw. The glasses were taken off and put back on
between sessions, and each session is held out in turn (leave-one-session-out). One wearer.

| Word set | Sessions | Key-press cut (space before and after the word) | Hands-free (word detector) |
|---|---|---|---|
| Digits, Zero–Nine | 18 (504 takes) | **94.0%** on s18–s21 | **82.5%** |
| Music: Play, Stop, Resume, Pause, Previous, Next, Volume | 6 (168 takes) | **98.8%** | **85.2%** |

- **Key-press cut** is how the training clips are cut, so it is the model's real accuracy. The demo
  gives the same cut when you press space before and after each word.
- **Hands-free** cuts each word where the live word detector finds it. That cut is less exact, which
  costs 12–16 points (see [Hands-free vs key-press](#hands-free-vs-key-press)).
- **Live check on the demo page (29 Nov), after reconnecting the glasses:** test mode scored 10 of 12
  hands-free. Music was reliable; Nine is still sometimes heard as Eight.

### Digits

How accuracy developed. Each session is 30 takes (each digit ×3) unless noted.

| Step | Training | Test | Accuracy |
|---|---|---|---|
| First result | 5 of s02–s07 | the 6th, rotated | **90.0%** (83–97%) |
| Live on the collection page after a wiring fix | s02–s07 | s09–s12 | 73% live (88/120) |
| More data, EchoSpeech augmentation ([more_data.py](more_data.py)) | s02–s07 + 0/1/2/3 of s09–s12 | each of s09–s12 | 65.8 / 89.2 / 89.2 / **95.0%** |
| More data, `--aug extra` | same | same | **86.7** / 90.8 / 91.7 / 94.2% |
| After re-soldering the speakers ([per_digit.py](per_digit.py)) | the other 13 sessions | each of s14–s17 | **90.8%** |
| After moving mics and speakers, plus three Nine/Eight/Six sessions | the other 17 | each of s18–s21 | **92.9%** |
| Same, trained on key-press + detector cuts (current demo model) | the other 17 | each of s18–s21 | **94.0%** |

**What this taught us**
- Any change to speaker or mic placement shifts the echo pattern (re-soldering moved the strongest
  bin of one path from 253–255 to 300) and the old model fails. **2–4 new sessions fix it.**
- `--aug extra` (per-path gain ±3 dB, range shift ±2 bins, speed ×0.9–1.1) recovers most of the
  re-wearing loss when no session from the new setup is in training yet.
- Short sessions of only the confused words work: Nine went from 42% to 86% recall after three
  Nine/Eight/Six sessions (each ×6).

Per digit, s18–s21 held out, current demo model (rows = mouthed, columns = recognised;
[results/digits_s18-s21_train-both_test-press.json](results/digits_s18-s21_train-both_test-press.json)):

| | Eight | Nine | Six | Two | recall | precision |
|---|---|---|---|---|---|---|
| **Eight** (21) | **21** | | | | 100% | 95% |
| **Nine** (21) | 1 | **18** | 1 | 1 | 86% | 95% |
| **Six** (21) | | 1 | **20** | | 95% | 91% |
| Seven (3) | | | 1 | | 67% | 100% |
| Zero, One, Two, Three, Four, Five (3 each) | | | | | 100% | 75–100% |

Before the Nine/Eight/Six sessions (s14–s17 held out, 12 takes per digit;
[results/digits_s14-s17_press.json](results/digits_s14-s17_press.json)) Nine had 42% recall (heard
as Eight 4 times and as Six 3 times), Three and Four 83%, every other digit 100%.

### Music commands

Six sessions (s22–s27, each command ×4), trained on key-press + detector cuts
([results/music_s22-s27_train-both_test-press.json](results/music_s22-s27_train-both_test-press.json),
[results/music_s22-s27_train-both_test-detector.json](results/music_s22-s27_train-both_test-detector.json)):

| Test cut | Accuracy | Per command |
|---|---|---|
| key press | **98.8%** (166/168) | all 100%, except Resume and Stop 96% (each heard once as Volume) |
| hands-free | **85.2%** (138 of the 162 takes the detector found) | Next 71%, Play 77%, Pause, Previous and Stop 87–88%, Resume 91%, Volume 96% |

### Hands-free vs key-press

The demo's word detector ([word_detect.py](word_detect.py)) finds word starts well (median 0.1 s
before the key press), but a quarter of its cuts run 0.6–2 s long because it picks up movement after
the word. Key-press takes are a steady 1 s. Over all 510 digit takes it found 499, split 57 into
two and fired 112 times between words. [auto_clips.py](auto_clips.py) replays every session through
the detector and saves its cuts as training clips. Digits, s18–s21 held out:

| Training clips | Test: key-press cut | Test: hands-free cut |
|---|---|---|
| key-press only | 92.9% | 78.8% |
| **key-press + detector cuts (`--cut both`)** | **94.0%** | **82.5%** |
| key-press only, detector start + fixed 1.05 s window | | 72.5% |

### A second wearer (not yet a valid result)

A friend (participant `nbi`) recorded 4 digit sessions and 3 music sessions. All tests came out near
chance (10% digits, 14% music):

| | Digits | Music |
|---|---|---|
| Wearer 1's model only | 10% (3–17%) | 19% |
| nbi's own sessions only (1 / 2 / 3) | 9 / 20 / 14% | 9.5 / 17.5% |
| Wearer 1's sessions + nbi's | 4–17% | 17.5 / 22% |

Even nbi's own sessions teach nothing, unlike wearer 1 (90% from 5 sessions), because nbi's takes
carry no mouth signal. Echo activity during takes is 0 to 8 dB *lower* than between takes; for
wearer 1 it is 5–12 dB higher. nbi's speaker-0 echo also dropped out in 10–28% of frames (wearer 1:
about 0%), which points to a loose fit. A valid transfer test needs a snug fit, clearly exaggerated
mouthing and stillness between words. The script is ready:
`more_data.py --person pegu --base all --new-person nbi --new all` (`--base none` for nbi's data only).

## Demo

```bash
.venv/bin/python v1/experiments/echospeech/demo_server.py      # http://localhost:8770
```

It loads `models/digits_pegu_all18_both.pt` and `models/music_pegu_extra.pt` (git-ignored). The music
model and the earlier digit model (`digits_pegu_all18_extra.pt`, key-press clips only) are on the release
[digits-all18-2026-11-28](https://github.com/akapegu/sonar-hardware/releases/tag/digits-all18-2026-11-28):
`mkdir -p models && gh release download digits-all18-2026-11-28 -D models`.

| Key | Action |
|---|---|
| **Enter** | start / stop. Keep still for 3 s after starting while the signal settles. |
| **m** | switch between digits and music |
| **t** | test mode: asks for each word of the active set twice, in random order, and scores every answer |
| **space** | manual take: press, mouth the word, press. This is the accurate mode. |
| **x** | discard a stray trigger from the score |
| **c** | clear the sequence |

Hands-free needs no keys: mouth a word and pause about 1 s. The page shows the word, its confidence
and top 3. Each run is saved to `captures/demo/<time>/`, outside the training set.

## Collecting

1. The Teensy runs [../split_bands](../split_bands): both speakers on, 10% level, soft edges, 14% hard cap.
2. `.venv/bin/python v1/experiments/echospeech/collect_server.py --model models/digits_pegu_all18_both.pt`,
   then open http://localhost:8765. `--model` shows the model's guess after every take; `--dry` runs
   the page without the Teensy.
3. Start screen: participant ID, command set (all 31, one group, Nine/Eight/Six, or a custom list),
   repeats per command, and a practice tick box. The right side lists that person's sessions, with a
   two-click Delete that moves a session to `captures/echospeech/_trash/`.
4. Recording: the word to mouth on top, the live echo picture of all 4 paths below. **space** starts
   and ends a take (auto-end after 4 s), **x** redoes the word, **p** pauses, **q** ends early and saves.
5. Take the glasses off and on between sessions. Mark each person's first session as practice.
6. Run only one of the collection page and the demo with the glasses at a time.

Sessions are saved as `captures/echospeech/<person>/s<NN>_<date>[_practice]/` with `raw_words.npy`
and `events.json` (command set, prompt order, level, firmware, git commit, and every take's
start/end in 100 kHz samples).

## Training

Train on RunPod; every script falls back to the Mac's GPU (mps) or CPU.

```bash
.venv/bin/python v1/experiments/echospeech/build_dataset.py      # key-press clips for new sessions
.venv/bin/python v1/experiments/echospeech/auto_clips.py         # detector-cut clips for new sessions
.venv/bin/python v1/experiments/echospeech/train_digits.py --set digits --aug extra --cut both          # leave-one-session-out
.venv/bin/python v1/experiments/echospeech/per_digit.py --set digits --hold s18 s19 s20 s21 --train-cut both   # confusion, recall, precision
.venv/bin/python v1/experiments/echospeech/train_digits.py --set digits --aug extra --cut both --save models/digits.pt
.venv/bin/python v1/experiments/echospeech/train_digits.py --set music  --aug extra --cut both --save models/music.pt
.venv/bin/python v1/experiments/echospeech/demo_server.py --models digits=models/digits.pt music=models/music.pt
```

`--set` picks the word set (`digits`, `music` or another group in [commands.py](commands.py), `all`,
or a comma list), so the two models never see each other's takes. `--cut` picks the training clips
(`press`, `auto` or `both`).

## Files

| File | What it does |
|---|---|
| [collect_server.py](collect_server.py), [collect.html](collect.html) | Collection page: sessions, prompts, push-to-record takes, live echo picture, optional live guesses |
| [live_view.py](live_view.py) | Live enhanced echo profiles from the raw stream (shared by both pages) |
| [build_dataset.py](build_dataset.py) | Session → key-press clips (`clips_enhanced.npz`): 4 paths × 80 range bins × frames at 200 Hz |
| [auto_clips.py](auto_clips.py) | Session → detector-cut clips (`clips_auto.npz`), plus detection counts |
| [train_digits.py](train_digits.py) | ResNet-18 (4-channel input) classifier: leave-one-session-out, or `--save` a model |
| [per_digit.py](per_digit.py) | Held-out confusion matrix, recall and precision per word → `results/` |
| [more_data.py](more_data.py) | Accuracy against amount of data; also a second wearer (`--new-person`) |
| [word_detect.py](word_detect.py) | Finds mouthed words in the live echo (hands-free) |
| [live_recog.py](live_recog.py) | Cuts a detected word exactly like a training clip and classifies it |
| [demo_server.py](demo_server.py), [demo.html](demo.html) | Live demo with digits/music switch and test mode |
| [commands.py](commands.py) | EchoSpeech's 31 commands in groups |
| [results/](results/) | Every held-out prediction behind the tables above |

## Compared with EchoSpeech

| | EchoSpeech | Here |
|---|---|---|
| Vocabulary | 31 commands, 32 word labels (Table 1) | the same set in [commands.py](commands.py); digits and music trained |
| Session | each command ×4, random order, ≤3 s auto-advance; remount between sessions; session 1 = familiarisation | each command ×3–4, random order, push-to-record (≤4 s), x = redo; remount between sessions; practice session first |
| Signal | 2 speakers on separate bands (18–21 / 21.5–24.5 kHz), 50 kHz, 12 ms sweeps, 4 paths | split bands 18–24 / 25–31 kHz, 100 kHz, 5 ms sweeps, 4 paths ([../split_bands](../split_bands)) |
| Features | differential echo profiles, 4 channels | the same, with a 4-frame coherent average and a 50 ms difference |
| Model | ResNet-18 + CTC, one output per 16 frames; Adam lr 2e-4, cosine, batch 5 | isolated words: ResNet-18 + classifier; Adam lr 1e-3, cosine, batch 16, 60 epochs; label smoothing 0.1. CTC for continuous commands is still to do. |
| Augmentation | merge consecutive utterances, random scaling, random padding | random placement, ×U(0.95, 1.05); `--aug extra` adds gain, range shift and speed |
| Training | pre-train on other users (100 epochs), fine-tune on 2 sessions (15 epochs) | the wearer's own sessions only |
| Live | sliding window ≈2.3 s, stride 16 frames, majority vote | word detector, each detected word classified; or manual takes |
| Sync | hand clap in video and audio | not needed: prompts are time-stamped in recording samples |

## Details from the full paper that matter for this rig

- **Placement (§4.3).** Along the lower rim, the microphone nearest the nose did far worse (47% vs
  ~90%) and so did the speaker nearest the nose. Final layout: both speakers at one outer side, both
  microphones at the other. Our speaker 1 sat near the nose and was the weak one: move nose-side
  parts outward before locking the setup.
- **Amplitude (§8.3, §8.5).** In a quiet room even very low amplitude worked; performance flattened
  at 10–20% of their study level, with more amplitude helping only against loud noise. 100% ≈ 78.6 dB
  SPL at the ear canal, 20% ≈ 62.2 dB SPL; cited long-term limit near 20 kHz: 75–85 dB SPL. Lowering
  our level to cut audibility is consistent with their findings; check contrast at 5% vs 10%.
- **Sweep length (§5.2).** 12 ms sweeps (600 samples at 50 kHz) were best among the lengths they
  tried; bands 18–21 / 21.5–24.5 kHz; microphones ICS-43434 at 50 kHz; amplifier SGTL5000; speakers
  OWR-06049T-38D. We use 5 ms sweeps (our 4-frame coherent average plays a similar role).
- **Biggest error source (§7.2.1, §8.7).** Glasses slipping and being pushed back (worst
  participants); a medium frame fitted best. Collect with a snug fit, never touch the glasses, press
  x if they moved.
- **Speed (§6.4, §7.5).** Mean 1.51 s per word; accuracy dropped below 1.4 s per word. Mouth
  clearly, unhurried.
- **Training/eval (§5.4–5.6, §7.2.1).** No sliding window in training; merge consecutive utterances
  up to 9.6 s; scale ×U(0.95, 1.05); random padding (50% to batch max, 50% random up to 9.6 s);
  CNN only (RNN layers did not help); last-epoch model; 6-fold CV holding out 2 of 12 sessions; WER
  per utterance from sliding-window predictions.
- **Demos (§8.1).** Each live demo used its own small command set with 1–6 min of training data.
- **Robustness (§5.5.4–5.5.5).** Walking/acoustic noise recorded with the device, 1–3 slices ×U(0,1)
  added to training samples.
