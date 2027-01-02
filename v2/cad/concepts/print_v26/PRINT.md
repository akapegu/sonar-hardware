# Sonar v2.6 · 137 mm one-piece frame

**Print at 100% in mm.** The brow, bridge, both arms and electronics tray form one rigid, non-folding part. Only the circuit cover comes off. The v2.5 cover is identical, so reuse it if intact. The tape guides in the viewer are for assembly only.

| File | Quantity | Size in supplied orientation |
|---|---:|---|
| 1_unibody.stl | 1 | 137.0 × 152.7 × 43.45 mm |
| 2_housing_lid.stl | 1 if needed | 26.0 × 87.0 × 17.8 mm |

## Check fit before ordering

The front is 137 mm wide, up from 127 mm. Each arm moves out 5 mm and still angles inward by 1°. The outer housing brings the total assembled width to 153.3 mm. The nose pads stay in place. The bridge is 7.4 mm deep at the centre, up from 5.5 mm.

Compare the **inside gap** of a comfortable pair at the same distances back from the front. This design measures about 124.4 mm at 60 mm back and 123.0 mm at 100 mm. A large difference can mean pressure or slipping. Scaling the whole print would change the electronics fit.

## Printing

- **Filament printer** — Use dry, plain PETG. Start with a 0.4 mm nozzle, 0.16 mm layers, five perimeters, variable line width, six top and bottom layers, and 40% infill. Use solid local infill at the bridge, arm roots and screw bosses. Choose the manufacturer's profile for the actual printer and spool. These are starting settings. [Prusa PETG guide](https://help.prusa3d.com/article/petg_2059)
- Leave the frame upside down as supplied, brow flats on the bed, arms parallel to the bed in plan view, sound openings up. Keep the long bending paths in XY. Use a 6–8 mm brim and allow room for supports. The two small brow flats alone cannot support the print.
- Preview all layers. Support the long arms, tray, bridge and lower rims across the lens openings from the bed. Use removable interface supports. Block supports inside the 1.05 mm PCB slots, rear grooves and screw bores. Check for floating starts, inaccessible support, missing walls and drooping bridges. Print the lid open side down and preview its bridges separately.
- **Print service** — My first choice for repeated flexing is SLS PA11 nylon. PA12 is an alternative. Ask the shop to check the slot tolerances and depowder all grooves, slots and screw holes. [Formlabs eyewear material guide](https://formlabs.com/blog/3d-printed-glasses-frames-eyewear/)
- The two solid volumes total about 25.47 cm³. At 1.27 g/cm³ that is about 32.3 g in solid PETG before electronics and fasteners. Actual mass varies with the print.

## Assembly

1. Retire the cracked frame. Disconnect power and remove electronics before cleanup. Check the new empty frame for splits, loose strands, sharp edges and blocked grooves. Gently spread both arms together over a padded surface. Stop if there is whitening, cracking, permanent splay or excessive pressure.
2. Open **Sonar-v2.6.html** and select **Inspect → Open underside**. Each 22 × 7 × 0.8 mm board slides in from the cheek side. The left mic packages face up, with the PCB ports facing down. The right speakers face down. The continuous bottom openings span 18.9 and 20.9 mm respectively. Both bare ends must rest on the small shelves.
3. Plug in the cables before sliding the boards home. Route the speaker cable across the brow. Allow roughly 10 mm more cable than on v2.5. The modelled central run is about 167 mm excluding the end bends and slack. Check actual reach before fastening anything.
4. Secure the rear edge of each bare board end to its adjacent flat wall with thin nonconductive tape, two strips per board. Secure the wires separately. Leave the sound paths, plug and speaker vents open. The end shelves support the boards but cannot prevent withdrawal. Keep exposed boards clear of skin, sweat and conductive surfaces.
5. Seat the carrier on the tray rails. Check pin and USB clearance and avoid pinching cables. Use three M2 × 8 mm countersunk self-tapping screws for plastic, length including the head. The front screw enters from outside, the rear pair from the head side. Tighten gently and check the heads sit flush. There are no arm screws.
6. With power off, tip the assembly over padding and inspect for movement or tape lift before each use. Test the electronics off the head first. Support the USB cable independently. The boards are now centred 48.5 mm either side of the bridge, so repeat the acoustic baseline before comparing signals with v2.5.

## Verification limits

Both exported meshes reload as single watertight solids. Checks cover nominal board insertion, acoustic access, end supports, tape placement, arm spacing, wire clearance along the main runs, lid travel and a 10.5 × 7 mm USB plug gauge. A physical print is still needed to establish layer bonding, strength, comfort, retention, wire bends and acoustic performance. The viewer uses simplified display meshes. Slice only the STLs.
