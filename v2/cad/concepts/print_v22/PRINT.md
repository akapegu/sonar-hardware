# Sonar v2.2  |  Screw-retained pod prototype

**Print a mic pod and two buttons first.** They use about 1.45 cm³ of plastic before supports. Check the fit and screw grip on this small section before committing to a whole front. Keep the ordered boards as they are.

![Assembled pod sections with buttons in orange](assembly.png)

## Choose one front

| Mic test section | Matching full front | Sound path |
|---|---|---|
| [mic_pod.stl](fit_tests/mic_pod.stl) | [1_front.stl](1_front.stl) | Each underside opening flares about 0.8 mm farther forward at the outer lip. |
| [mic_pod_straight.stl](fit_tests/mic_pod_straight.stl) | [1_front_straight.stl](alternate/1_front_straight.stl) | Original straight underside openings, with the same screw retention. |

The speaker side uses [speaker_pod.stl](fit_tests/speaker_pod.stl) for both versions. All three test sections are cut from the corresponding full-size fronts. The openings still point down through the PCB ports. The flare leaves the original throat and the wall toward the cheek intact. It has no demonstrated acoustic advantage yet.

For a comparison, fix each test piece in the same position relative to the speaker. Use the same mic PCB, gain, stimulus and cable routing. Record both channels several times and remount between runs. Compare repeatability, received signal and noise. If differences are smaller than the remount variation, use the straight front as the baseline.

## Print and test the retention

1. Use PETG, a 0.4 mm nozzle, 0.12 mm layers, four walls, variable line width and solid infill. Import at 100% in mm with the supplied orientation. Use a brim and support the rising ends from the bed. Keep support out of the pockets, pilots, cable grooves and acoustic paths.
2. Print two copies of [5_button_print_4x.stl](5_button_print_4x.stl) per pod. Leave the flat face on the bed and the countersink facing up. Use no supports. Remove any brim and first-layer lip. Check that each button sits flat.
3. With power disconnected, start with a spare 22 × 7 × 0.8 mm board if available. Dress any leftover panel tabs. Plug in the actual board before sliding it in from the cheek side. Mic components face up and speaker bodies face down. Keep the connectors toward the cheek. Lay the wires in the top groove with slack at the plug. Check that the outer button clears the wire bend.
4. Fit each button with an **M2 × 5 mm countersunk self-tapping screw for plastic**. The model assumes 5 mm overall including the head, a 90° seat and a 3.8 mm head. The printed pilot is 1.7 mm wide and 4.2 mm deep. Start straight by hand and stop when the button just seats. Reject a part if a screw spins, the wall cracks or whitens, the head stands proud or the disc rocks. Avoid tightening further to remove board play.
5. Inspect both bare rear corners of the PCB. Both must sit behind the discs. Gently try sliding the board out by its edge at either extreme of side play. Never pull on the wires. Invert the section over a padded surface and gently shake it. Check again for movement, loose screws, rubbing or pinched wires. The slot supports the board and the buttons limit rearward travel. They do not clamp the PCB or provide cable strain relief.
6. Test the speaker section the same way. Only proceed to the full print if both ends stay captured, the cables are free and the sound paths are unobstructed.

## Full build

Print one chosen front, **four** identical buttons, and one each of parts 2, 3 and 4 from the v2.1 fit revision. These three unchanged files are included in the ZIP. In the repository they live in the sibling `print_v21` directory. The v2.1 front lacks the four pilot holes.

| Joint | Countersunk self-tapping screws |
|---|---|
| Four buttons | 4 × M2 × 5 mm |
| Left arm to front, from the head side | 2 × M2 × 5 mm |
| Right arm over the lug, from outside | 2 × M2 × 6 mm |
| Left housing lid | 3 × M2 × 8 mm |

Print the front face down with supports under the curved ends. Print the arms head side down and the lid open side down. Preview bridges under the lid and add local support if needed. Use the same print settings as the test sections.

With the lid off, attach the left arm, slide the right arm over its lug and fit the pods. Route the wires up the corner grooves and along the rim. Secure the wires away from the openings and leave slack at each plug. Lower the connected, unpowered carrier onto the rails from outside. Check the 28 solder tails, USB plug, button and lid seam. The lid must close freely before installing screws.

Inspect the cheek side for sharp edges and loose parts. The buttons extend about 1.7 mm beyond the pod wall. Check clearance on the unpowered frame while smiling and opening your jaw. Stop if the buttons touch the face. Recheck the screws after handling and before wearing. Test the electronics on the bench first.

## What the checks cover

Each front passed the 298 nominal rigid-body checks, including sampled insertion with plugs attached. Each of four installed buttons and its screw cleared the modeled board and connector. The button overlapped the rear PCB edge at all four extremes of slot play at each end. The smallest modeled contact area was about 0.30 mm². A small amount of play is intentional. The dimensions leave little margin for print errors. Screw grip, fatigue, real wire bends, comfort and acoustic performance still require physical testing.
