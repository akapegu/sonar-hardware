# Sonar v2.7 · Rounded lower rims · 137 mm frame · 87 mm slot spacing

**Print at 100% in mm.** The brow, bridge, both arms and electronics tray form one rigid, non-folding part. Only the circuit cover comes off. The slotted v2.7 lid is lighter. An intact v2.5 or v2.6 lid fits if you prefer more coverage. The tape guides in the viewer are for assembly only.

| File | Quantity | Size in supplied orientation |
|---|---:|---|
| 1_unibody.stl | 1 | 137.0 × 140.45 × 43.45 mm |
| 2_housing_lid.stl | 1 if needed | 26.0 × 87.0 × 17.8 mm |

The mic and speaker slots sit 43.5 mm to either side of the bridge centreline, matching v2.5. Both move 5 mm inward from the first wide frame. The 15 mm sensor spacing on each board stays the same. The outer walls curve into the lower rims above the flat tape lands. Inspect both sides under **Mic corner** and **Speaker corner** in the 3D viewer. If replacing an earlier v2.7 print, only the unibody changes.

## Check fit before ordering

Open **Fit-check.html** and print the paper outline at 100% on Letter or A4. Check the 50 mm line with a ruler. Lay a comfortable pair on top and compare the profile from the side. The dashed line is the old arm. Check the bend against the ear point using the [ECOO temple fitting guide](https://ecoo.info/wp-content/uploads/2025/11/ECOO_Poster_Temple_Length.pdf). If the new arm turns down in front of the ear, revise the bend before ordering.

The rounded ends reach 12.3 mm less far back and drop 9.7 mm lower than v2.6. Each tucks an extra 2.5 mm inward relative to the straight arm line. The gap near the ends is about 116.7 mm. These are provisional fit choices. A photograph cannot establish an exact fit.

The front is 137 mm wide, up from 127 mm. Each arm moves out 5 mm and still angles inward by 1°. The outer housing brings the total assembled width to 153.3 mm. The nose pads stay in place. The bridge is 7.4 mm deep at the centre, up from 5.5 mm.

Compare the **inside gap** of a comfortable pair at the same distances back from the front. This design measures about 124.4 mm at 60 mm back and 123.0 mm at 100 mm. A large difference can mean pressure or slipping. Scaling the whole print would change the electronics fit.

## Balance

The left half is still heavier. Using a uniform density of 1.27 g/cm³, the printed plastic alone changes from 21.3 g left and 11.0 g right in v2.6 to 19.8 g left and 12.2 g right. This reduces the plastic's turning moment around the centreline by about 26%. The carrier, Teensy, cables, tape and fasteners are excluded. These numbers cannot predict the angle on your face.

1. Start with the empty frame and check for twist and even contact at both ears. If it already tilts, check the print and ear fit before trying any weight.
2. Recheck with the electronics secured and USB disconnected. Support the cable separately during use. If the tilt appears only when loaded, try the smallest removable balance strip that helps. The flat **outer** face of the right arm has room for 50 × 10 mm. Start empty. The plastic mass difference is not a prescribed counterweight.
3. Keep any strip covered, with rounded edges, and secure it around the arm. Check retention off your head before wearing. Do not use loose metal, lead or an unsecured stack. Extra mass adds to the total load. Stop if the frame slips or presses against the ear.

## Printing

- **Filament printer** — Use dry, plain PETG. Start with a 0.4 mm nozzle, 0.16 mm layers, five perimeters, variable line width, six top and bottom layers, and 40% infill. Use solid local infill at the bridge, arm roots and screw bosses. Choose the manufacturer's profile for the actual printer and spool. These are starting settings. [Prusa PETG guide](https://help.prusa3d.com/article/petg_2059)
- Leave the frame upside down as supplied, brow flats on the bed, arms parallel to the bed in plan view, sound openings up. Keep the long bending paths in XY. Use a 6–8 mm brim and allow room for supports. The two small brow flats alone cannot support the print.
- Preview all layers. Support the long arms, tray, bridge and lower rims across the lens openings from the bed. Use removable interface supports. Block supports inside the 1.05 mm PCB slots, rear grooves and screw bores. Check for floating starts, inaccessible support, missing walls and drooping bridges. Print the lid open side down and preview its bridges and vent webs separately. The added slots reduce protection against moisture, dust and contact. Keep the electronics dry.
- **Print service** — My first choice for repeated flexing is SLS PA11 nylon. PA12 is an alternative. Ask the shop to check the slot tolerances and depowder all grooves, slots and screw holes. [Formlabs eyewear material guide](https://formlabs.com/blog/3d-printed-glasses-frames-eyewear/)
- The two solid volumes total about 25.17 cm³. At 1.27 g/cm³ that is about 32.0 g in solid PETG before electronics and fasteners. Actual mass varies with the print.

## Assembly

1. Retire the cracked frame. Disconnect power and remove electronics before cleanup. Check the new empty frame for splits, loose strands, sharp edges and blocked grooves. Gently spread both arms together over a padded surface. Stop if there is whitening, cracking, permanent splay or excessive pressure.
2. Open **Sonar-v2.7.html** and select **Inspect → Open underside**. Each 22 × 7 × 0.8 mm board slides in from the cheek side. The left mic packages face up, with the PCB ports facing down. The right speakers face down. The continuous bottom openings span 18.9 and 20.9 mm respectively. Both bare ends must rest on the small shelves.
3. Plug in the cables before sliding the boards home. Route the speaker cable across the brow. The wider frame adds length to both wire paths even though the boards are back at their v2.5 positions. The checked runs from the outer board grooves into the tray measure about 34 mm for the mic and 177 mm for the speaker. These are partial paths. Allow additional length for both connectors, bends inside the tray and slack. Check actual reach before fastening anything.
4. Secure the rear edge of each bare board end to its adjacent flat wall with thin nonconductive tape, two strips per board. Secure the wires separately. Leave the sound paths, plug and speaker vents open. The end shelves support the boards but cannot prevent withdrawal. Keep exposed boards clear of skin, sweat and conductive surfaces.
5. Seat the carrier on the tray rails. Check pin and USB clearance and avoid pinching cables. Use three M2 × 8 mm countersunk self-tapping screws for plastic, length including the head. The front screw enters from outside, the rear pair from the head side. Tighten gently and check the heads sit flush. There are no arm screws.
6. With power off, tip the assembly over padding and inspect for movement or tape lift before each use. Test the electronics off the head first. Support the USB cable independently. Keep the vented cover dry and clear of debris. Repeat the acoustic baseline after fitting. The frame width, open undersides and ear fit differ from v2.5.

## Verification limits

Both exported meshes reload as single watertight solids. Checks cover nominal board insertion, acoustic access, end supports, tape placement, arm spacing, wire clearance through both lower bends and along the main runs, lid travel and a 10.5 × 7 mm USB plug gauge. A simplified solid-beam estimate gives the right arm about 89% of the lateral compliance of v2.6. It excludes the front and actual contact forces. A physical print is still needed to establish layer bonding, strength, comfort, retention, wire bends and acoustic performance. The viewer uses simplified display meshes. Slice only the STLs.
