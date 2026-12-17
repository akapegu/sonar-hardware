# Printing the sonar glasses frame

A glasses frame in 6 parts. The STL files are **already turned the right way up and sit on the bed**: import them as they are, without auto-orienting or scaling. `print_bed.png` shows how each part sits on the bed. Red means it needs support. Yellow means a bridge that prints without support.

| File | Lies on the bed | Footprint × height | Supports |
|---|---|---|---|
| `1_front.stl` | front face down | 133 × 43 mm, 24 mm tall | **Yes**, under the two curved-back ends |
| `2_cap_mic.stl` | outside face down | 29 × 11 mm, 2.1 mm tall | No |
| `3_cap_speaker.stl` | outside face down | 29 × 11 mm, 3.7 mm tall | No |
| `4_temple_left.stl` | head side down | 30 × 138 mm, 4 mm tall | No |
| `5_housing_lid.stl` | open side down | 26 × 82 mm, 19 mm tall | No (the inside roof bridges) |
| `6_temple_right.stl` | head side down | 28 × 137 mm, 8 mm tall | **Yes**, only the small spot under the hinge end |

All 6 fit on one 220 × 220 mm bed. On a smaller printer (180 mm), use two plates: the front and caps, then the arms and lid.

## Settings

- **Material:** PETG. PLA is fine for a quick fit test, but not for the final frame because PLA softens in a hot car.
- **Nozzle:** 0.4 mm. **Layer height:** 0.12 mm for everything. The two caps have 0.4–0.6 mm floors.
- **Walls:** 4. **Infill:** 100%. The parts are small, and the screws cut their own threads, so they need solid plastic.
- **Wall generator:** Arachne / variable line width ON, because there are many 0.8 mm walls.
- **Elephant foot compensation:** about 0.15 mm. The pod caps fit into pockets with only 0.2 mm of play.
- **Supports:** tree/organic, **build plate only**, threshold 45°, for `1_front` and `6_temple_right` only. Keep supports out of the channels and pockets.
- **Brim:** 3–5 mm on `1_front`, `4_temple_left` and `6_temple_right` (long, thin parts).
- **Seam:** aligned or rear.

Material needed: about 25 cm³ of parts, so roughly 35–40 g of PETG including supports.

## After printing

- Remove the supports and lightly sand the two ends of the front where they sat on supports.
- **Open the 4 tiny pilot holes with a 1.0 mm drill bit**, by hand in a pin vise. They are the holes in the two pods' end walls under the lenses, 2 per pod, which take the caps' screws (M1.2). A 0.4 mm nozzle can't print a 1.0 mm hole exactly, so they print as guides. Drill straight, about 4 mm deep, and don't go through.
- **Leave every other hole as printed.** They are sized for M2 self-tapping screws.
- Put the two small caps in a bag; they're easy to lose.

## Order, if you want to test first

Print `1_front`, `2_cap_mic` and `3_cap_speaker` first. If you have the circuit boards, check that the mic and speaker boards, with their cables plugged in, drop into the two pods under the lenses and that the caps close over them. Then print the rest.
