# Sonar glasses: hardware

**Glasses that read silently mouthed words using sonar.** Two tiny speakers in the lower rims
send ultrasonic chirps (inaudible, above 20 kHz) at the mouth and cheeks. Two microphones next to
them record the echoes. The echo pattern changes with lip and jaw movement, and a small model
trained on the wearer turns those changes into words, with no sound and no camera.

**Status (2026-12-11):** v1 worked: on sessions it never saw, it recognised the digits at 94.0%
and 7 music commands at 98.8% for one wearer. v2 is ordered: custom boards built into a 3D-printed
frame. The boards are with JLCPCB and the speakers and mics have shipped. Not built or tested yet.

Decoding software (a SoniSpeech reproduction): [akapegu/sonar-glasses](https://github.com/akapegu/sonar-glasses).
· v2 build document: [v2/](v2/) · v1 rig and results: [v1/](v1/)

![v2 glasses, see-through: boards and cables inside the printed frame](docs/media/glasses_xray.png)

<sub>v2.1 CAD, frame made see-through. The mic board and speaker board sit in pods in the lower rims, toward the outer corners. The main board
and Teensy sit in the left temple. Cables run in grooves on the back of the frame, so none show from the front.</sub>

## v2: the glasses

| | |
|:---:|:---:|
| ![v2 glasses, assembled](docs/media/glasses_hero.png) | ![v2 glasses, exploded: housing lid off, boards out of the pods, right arm off its lug](docs/media/glasses_exploded.png) |
| Assembled. Open frame (no lenses), arms screw on, no hinges | Exploded: housing lid, main board with Teensy, the two rim boards, right arm |
| ![v2 glasses from the front](docs/media/glasses_front.png) | |
| From the front: pods under each lens, no cables visible | |

| Part | v2 |
|---|---|
| Controller | Teensy 4.0, plugged into the main board in the left temple |
| Speakers | 2 × USound UA-C0503-3T, 5 mm MEMS, rated to 80 kHz (right lower rim) |
| Speaker drive | PCM5102A DAC at 192 kHz → OPA4350 op-amp bridge, about 4 V peak per speaker |
| Microphones | 2 × Knowles SPH0641LU4H-1 PDM MEMS, ultrasonic mode, 3.2 MHz clock (left lower rim) |
| Signal | FMCW chirps 22–55 kHz, 4 speaker-to-mic paths, raw PDM streamed over USB |
| Power | USB from the laptop, about 155 mA |
| Boards | Main 66 × 20 mm, mic and speaker boards 22 × 7 mm each. JLCPCB assembles them; the mics and speakers are fitted by hand afterwards |
| Frame | Wayfarer style, 48-20 lenses, 127 mm wide, 4 printed parts, about 29 g of PETG, 7 × M2 screws |

### Frame (3D print)

| Printed parts | Pods cut open |
|:---:|:---:|
| ![The four printed parts with their sizes](v2/cad/concepts/parts_v21_sheet.png) | ![Mic and speaker pods cut through a hole, through the connector, and from above](v2/cad/concepts/parts_v21_pods.png) |
| Front, left arm with the housing base, housing lid, right arm | Each board slides in from behind with its plug on; tape over the board ends holds it |
| ![Frame from the wearer's side with the two cable channels coloured](v2/cad/concepts/parts_v21_back.png) | ![Exploded drawings from above and below](v2/cad/concepts/parts_v21_exploded.png) |
| Cable channels on the back of the frame: mic (orange), speaker (blue) | How the parts come apart |

Print-ready files and settings: [v2/cad/concepts/print_v21/](v2/cad/concepts/print_v21/) ([PRINT.md](v2/cad/concepts/print_v21/PRINT.md)).

### Boards

| Main board | Mic board | Speaker board |
|:---:|:---:|:---:|
| ![Main board render](docs/media/board_main.png) | ![Mic board render](docs/media/board_mic.png) | ![Speaker board render](docs/media/board_speaker.png) |
| Teensy socket, DAC, bridge driver, two JST-SH connectors | 2 PDM mics with sound ports through the board (panel of 2) | 2 MEMS speakers, fitted with low-temperature paste (panel of 2) |

Schematics, every part with its reason, simulation of the speaker driver, ordering and the
bring-up checklist: [v2/README.md](v2/README.md).

## How it works

```
                 USB (power + raw data)
   Laptop  ◄──────────────────────────────►  Teensy 4.0
     │                                        │ I2S                  │ PDM clock 3.2 MHz
     │                                        ▼                      ▼
     │                         PCM5102A DAC, 192 kHz          2 × PDM mics (left rim)
     │                                        │                      │ 1-bit echo streams
     │                         OPA4350 bridge driver                 │
     │                                        ▼                      │
     │                       2 × MEMS speakers (right rim)           │
     │                                        │                      │
     │                       chirps 22–55 kHz ╰──►  mouth / cheeks ──╯ echoes
     ▼
   decimate → echo profile per chirp → difference over time → model → word
```

Each chirp is a short sweep. Correlating the mic signal with it gives an **echo profile**: how
much sound came back at each delay, so at each distance. When the lips or jaw move, the profile
changes at the distances of those surfaces. The model reads a few seconds of these changes and
picks the word. Two speakers × two mics give four views of the face.

## v1 results

v1 used two small audio speakers and class-D amps on a breadboard, mounted on a normal glasses
frame. Recognition on held-out sessions (the glasses taken off and put back on between sessions):

| Word set | Accuracy | Hands-free (automatic word cut) |
|---|---|---|
| Digits, Zero–Nine (18 sessions) | **94.0%** | 82.5% |
| Music commands: Play, Stop, Resume, Pause, Previous, Next, Volume (6 sessions) | **98.8%** | 85.2% |

![Silent counting: the four echo paths, each mouthed number shows as a burst](docs/media/split_bands_zoom.png)

<sub>Silently counting, 4.5 s, the four speaker-to-mic paths. Every mouthed number is its own burst.</sub>

v1's speakers fall off steeply above 26 kHz, which limits the band to 18–31 kHz. v2 moves to
MEMS speakers rated to 80 kHz and a 22–55 kHz band. More figures, the measurements and the demo:
[v1/](v1/).

## Repository

| Path | What it is |
|---|---|
| [v2/](v2/) | **Current build.** Build document, schematics, PCBs (KiCad), driver simulation, frame CAD and STLs |
| [v2/cad/](v2/cad/) | Frame generator (Python + manifold3d). Current frame: [v2/cad/concepts/parts_v21.py](v2/cad/concepts/parts_v21.py), print files in [print_v21/](v2/cad/concepts/print_v21/) |
| [v2/pcb/](v2/pcb/) | The three boards: KiCad projects, fabrication files, layout review |
| [v1/](v1/) | Breadboard rig: firmware, capture tools, experiments, recognition demo, wiring and measurements |
| [v1/experiments/echospeech/](v1/experiments/echospeech/) | Silent command recognition: data collection, training, results, live demo |
| [render/](render/) | Makes the images in `docs/media/` (`render/render.sh`: three.js in headless Chrome, KiCad 3D) |
| [docs/media/](docs/media/) | Images used by the READMEs |

Recordings (`captures/`), trained models (`models/`) and the Python environment (`.venv/`) are kept
at the repo root and git-ignored.

## Safety

v1's speakers are rated 5 mW: firmware caps the amplitude at 14% of full scale, soft-starts it,
and keeps every chirp windowed and zero-mean ([rules](v1/docs/rig-handoff.md#firmware-safety-rules-non-negotiable)).
v2's speakers and driver have their own limits, set in [v2/README.md](v2/README.md#7-firmware-changes)
before anything plays through them.
