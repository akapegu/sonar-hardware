# Experiment: EchoSpeech-style command recognition (demo, 29 Nov)

Follows EchoSpeech (Zhang et al., CHI '23; `~/Downloads/echospeech.pdf`) as closely as our rig allows.
The SoniSpeech model does not transfer to a new wearer and device, so the demo recognises a fixed
command set trained on the wearer's own data, as EchoSpeech does.

| | EchoSpeech | Here |
|---|---|---|
| Vocabulary | 31 commands, 32 word labels (Table 1) | same, [commands.py](commands.py) |
| Session | each command ×4, random order, ≤3 s auto-advance, space = next, x = redo; remount between sessions; session 1 = familiarisation | each command ×4, random order, push-to-record (space start/stop, ≤4 s), x = redo; participants and numbered sessions; live echo picture ([collect_server.py](collect_server.py), [collect.html](collect.html), [live_view.py](live_view.py)) |
| Signal | 2 speakers on separate bands (18–21 / 21.5–24.5 kHz), 50 kHz, 12 ms sweeps, 4 paths | split bands 18–24 / 25–31 kHz, 100 kHz, 5 ms sweeps, 4 paths ([../split_bands](../split_bands)) |
| Features | differential echo profiles, 4 channels | same |
| Model | ResNet-18 + CTC, range-axis pooling, one output per 16 frames; Adam lr 2e-4, cosine, batch 5 | isolated words: ResNet-18 (4-channel input) + 10-way classifier, Adam lr 1e-3, cosine, batch 16, 60 epochs ([train_digits.py](train_digits.py)); CTC for continuous commands still to do |
| Augmentation | merge consecutive utterances, random scaling, random padding | random placement + ×U(0.95, 1.05); `--aug extra` adds per-path gain ±3 dB, range shift ±2 bins, speed ×0.9–1.1 for re-wearing; merging only matters for CTC |
| Training | pre-train on other users (100 epochs), fine-tune on 2 sessions (15 epochs) | our sessions only (one wearer), optionally initialised from the SoniSpeech ResNet |
| Live | sliding window ≈2.3 s, stride 16 frames, majority vote | word detector on the live echo picture, each detected word classified ([demo_server.py](demo_server.py), [word_detect.py](word_detect.py), [live_recog.py](live_recog.py)) |
| Sync | hand clap in video and audio | not needed: prompts are time-stamped in recording samples |

## Digit recognition: results so far (one wearer, silent digits zero–nine)

Every number is measured on sessions the model never saw, recorded after taking the glasses off and
on again (leave-one-session-out). Each session is 30 silent takes (each digit ×3).

| Experiment | Training data | Test | Accuracy |
|---|---|---|---|
| First result ([train_digits.py](train_digits.py)) | 5 of s02–s07 | the 6th, rotated | **90.0%** (83–97%) |
| Live on the collection page | s02–s07 | s09–s12, recorded after a wiring fix | 73% live (88/120) |
| More data, EchoSpeech augmentation ([more_data.py](more_data.py)) | s02–s07 + 0 / 1 / 2 / 3 of s09–s12 | each of s09–s12 | 65.8 / 89.2 / 89.2 / **95.0%** |
| More data, `--aug extra` | same | same | **86.7** / 90.8 / 91.7 / 94.2% |
| After re-soldering the speakers ([per_digit.py](per_digit.py)) | all other 13 sessions | each of s14–s17 | **90.8%** (83/97/90/93%) |
| Mics and speakers moved, plus Nine/Eight/Six sessions | all other 17 sessions | s18–s20 (Nine/Eight/Six ×6), s21 (all digits) | **92.9%** (89/94/100/90%) |

Lessons: a small change in the setup (the wire fix, re-wearing) costs a lot until one session from
the new setup is in training; the re-wearing augmentation recovers most of it without new data.
Re-soldering moved the echo pattern itself (strongest bin of the 18–24 kHz → mic 1 path 253–255 →
300) and the old model failed; four new sessions fixed it. **Any change to speaker or mic placement
needs 2–4 new sessions.**

Per digit after the re-solder (s14–s17 held out, 12 takes per digit; rows = mouthed, columns = recognised;
[results/per_digit_s14-s17.json](results/per_digit_s14-s17.json)):

| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | recall | precision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Zero | **12** | | | | | | | | | | 100% | 100% |
| One | | **12** | | | | | | | | | 100% | 92% |
| Two | | | **12** | | | | | | | | 100% | 86% |
| Three | | 1 | | **10** | 1 | | | | | | 83% | 100% |
| Four | | | 2 | | **10** | | | | | | 83% | 91% |
| Five | | | | | | **12** | | | | | 100% | 100% |
| Six | | | | | | | **12** | | | | 100% | 80% |
| Seven | | | | | | | | **12** | | | 100% | 100% |
| Eight | | | | | | | | | **12** | | 100% | 75% |
| Nine | | | | | | | 3 | | 4 | **5** | **42%** | 100% |

Nine was the weak digit (heard as Eight or Six). After the mics and speakers were moved, three short
Nine/Eight/Six sessions (s18–s20) and one full digit session (s21) were recorded. Held out one at a time
(training on all 17 other sessions; [results/per_digit_s18-s21.json](results/per_digit_s18-s21.json)):

| | Eight | Nine | Six | others (3 takes each, s21 only) |
|---|---|---|---|---|
| recall | 100% (21/21) | **86%** (18/21, was 42%) | 95% (20/21) | Zero, Two, Four, Five, Seven 3/3; One 2/3, Three 2/3 |
| precision | 91% | 95% | 95% | |

Nine is now heard as Eight twice and as Two once. The old 14-session model managed 62 of 84 live on the
same takes while they were recorded. The demo model `digits_pegu_all18_extra.pt` is trained on all 18 sessions.

### Hands-free cuts vs key-press cuts (what the live demo really scores)

Training clips are cut at the space-bar presses; the hands-free demo cuts at the word detector's
boundaries. Replaying s18–s21 through the detector ([auto_clips.py](auto_clips.py)) and holding each
session out (training on the other 17; `per_digit.py --train-cut … --test-cut …`):

| Training clips | Test: key-press cut | Test: detector cut (hands-free) |
|---|---|---|
| key-press only | 92.9% | 78.8% (of the 80 takes the detector found) |
| key-press + detector cuts (`--cut both`) | **94.0%** | **82.5%** |
| key-press only, detector start + fixed 1.05 s window | | 72.5% |

The detector finds word starts well (median 0.1 s before the key press) but a quarter of its cuts run
0.6–2 s long (movement after the word); key-press takes are a steady 1 s. Across all sessions it found
499 of 510 takes, split 57 and fired 112 extra times. The demo model `digits_pegu_all18_both.pt` is
trained on both cuts. **For a scored demo, use manual takes (space before and after the word): that
cut matches training.** Hands-free works but expect about 80%.

### Music commands (Play, Stop, Resume, Pause, Previous, Next, Volume)

Six sessions (s22–s27, each command ×4), each held out in turn, trained on the other five with both
cuts (`per_digit.py --set music --train-cut both`; [results/per_digit_music_press.json](results/per_digit_music_press.json),
[results/per_digit_music_auto.json](results/per_digit_music_auto.json)):

| Test cut | Accuracy | Per command |
|---|---|---|
| key press | **98.8%** (166/168) | all 100% except Resume and Stop 96% (each once heard as Volume) |
| detector (hands-free) | **85.2%** (138/162 found) | Next 71%, Play 77%, Pause/Previous/Stop 87–88%, Resume 91%, Volume 96% |

Demo model: `models/music_pegu_extra.pt` (all six sessions, both cuts).

### Running it

```bash
.venv/bin/python experiments/echospeech/build_dataset.py                    # clips for new sessions
.venv/bin/python experiments/echospeech/train_digits.py --aug extra         # leave-one-session-out
.venv/bin/python experiments/echospeech/train_digits.py --aug extra --save models/digits.pt
.venv/bin/python experiments/echospeech/per_digit.py --hold s14 s15 s16 s17 # confusion, recall, precision
.venv/bin/python experiments/echospeech/auto_clips.py                       # detector-cut clips (clips_auto.npz)
.venv/bin/python experiments/echospeech/train_digits.py --aug extra --cut both --save models/digits.pt
.venv/bin/python experiments/echospeech/train_digits.py --set music --aug extra --cut both --save models/music_pegu_extra.pt
.venv/bin/python experiments/echospeech/demo_server.py --models digits=models/digits.pt music=models/music_pegu_extra.pt   # :8770, m switches
```

The demo needs no key presses: mouth a digit, pause about 1 s, and the page shows the recognised
word, its confidence and top 3, and a running digit sequence. **t** turns on test mode (it asks for
each digit twice in random order and scores every answer), **x** discards a stray trigger, **space**
is a manual take. Replayed on s09–s12 the word detector found 118 of 120 takes. Demo runs are saved
to `captures/demo/` (outside the training set). `collect_server.py --model …` shows the model's
guess after every take while collecting. Models and recordings are git-ignored; the current demo model is
attached to the release [digits-all18-2026-11-28](https://github.com/akapegu/sonar-hardware/releases/tag/digits-all18-2026-11-28)
(`mkdir -p models && gh release download digits-all18-2026-11-28 -D models`).

## Collecting

1. Teensy runs `experiments/split_bands` (both speakers on, 10%, soft edges, 14% hard cap).
2. `.venv/bin/python experiments/echospeech/collect_server.py`, open http://localhost:8765
   (`--dry` runs the page without the Teensy).
3. Start screen: participant ID, command set (all 31, one group, or a custom list), repeats per
   command (default 4), practice tick box; the right side lists that person's sessions with a
   Delete button (two clicks; the session is moved to `captures/echospeech/_trash/`, not erased).
4. Recording screen: the word to mouth on top, a live enhanced echo picture of all 4 paths below.
   **space** starts a take, **space** ends it (auto-end after 4 s), **x** redoes the word, **p**
   pauses, **q** ends the session early and saves it.
5. Take the glasses off and on between sessions; mark the first session of each person as practice.

Layout: `captures/echospeech/<person>/s<NN>_<date>[_practice]/` with `raw_words.npy` and
`events.json` (person, session number, command set and prompt order, level, firmware, git commit,
and every take with start/end in 100 kHz samples). `build_dataset.py` turns each session into
`clips_enhanced.npz` (default) or `clips_plain.npz`.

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
