# Sonar v2.8 · Reinforced frame

**Replace both earlier uploads.** Extract the print-shop ZIP and upload one of each STL in millimetres at 100% scale. Select MJF PA12-HP nylon, natural gray, no extra finish. Include the shop notes if the printer accepts them. Check the new wall map and ask the shop to review any flagged areas before accepting a risk warning. Automatic thickening can close the board seats and wire grooves.

| File in the ZIP | Size as exported, mm | Volume |
|---|---|---|
| 1_unibody_v28.stl | 136.96 × 140.45 × 44.66 | 21.60 cm³ |
| 2_housing_lid_v28.stl | 26.00 × 87.00 × 17.80 | 5.00 cm³ |

The arms and electronics tray are integral to the frame. The only separate print is the cover. Both parts together use about 1.43 cm³ more plastic than v2.7. The tape guides and electronics are display objects only.

## Before ordering

Open **Sonar-v2.8.html** in the full kit. Choose **Inspect → Compare wire grooves** to compare the brow at 39 mm from centre. Here the upper and lower walls increased from 0.80 and 0.86 mm to 1.46 mm each. The channel measures 1.90 mm at this section. The lower corners, sensor pockets, tray, screw supports and lid ribs also have local reinforcement.

The front width, ear bends, nose pads and sensor centres match v2.7. The slots sit 43.5 mm either side of centre. The inside arm gap measures about 124.4 mm at 60 mm back, 123.0 mm at 100 mm and 116.7 mm near the tips. To check the bend, print **Fit-check.html** on Letter or A4 at actual size. Verify its 50 mm line and compare it with glasses that fit. Scaling the STLs would change every electronics clearance.

Check the real boards and leads against these nominal dimensions. The printer's tolerances, solder and cable stiffness can use up the clearances.

| Feature | Fit to check |
|---|---|
| Mic and speaker boards | Each 22 × 7 × 0.80 mm board gets a 22.56 mm wide, 1.26 mm high slot. The total height allowance is 0.46 mm. |
| Carrier | 20.50 mm between guides for a 20 mm board. The closed gap is 2.00 mm for a 1.60 mm board. Allow 1.97 mm under the board for pins including solder. |
| Wiring | A 1.54 mm round gauge cleared the modelled bends and runs. Check the actual bundle, strain relief and slack at the connectors. |
| USB | A 10.5 × 7 mm plug gauge cleared the opening. Check the moulded plug on your cable. |

## Assemble with power disconnected

1. Remove residual powder from the slots, grooves, vents and holes. Check the frame for twist and try the empty frame gently. The arms have no hinges. Stop if the material cracks, whitens or remains spread.
2. Plug in the leads before sliding each sensor board in from the cheek side. On the wearer's left, the mic packages face up and the PCB sound ports face down. On the right, the speaker bodies face down. The bottom openings span 18.9 mm and 20.9 mm respectively. Check that both bare ends rest on their shelves.
3. Use two small strips of thin nonconductive tape per board, one across each bare rear end onto the adjacent flat wall. The shelves alone allow the boards to slide back out. Keep tape and adhesive clear of sound ports, vents and plugs. Secure the leads separately. The speaker lead crosses the brow to the left tray.
4. Seat the main board on the rails and dry-fit the lid. Check the solder tails, connectors and cable bends. Stop if the lid rocks, a lead is pinched or a board moves. Never pull a misaligned cover down with screws.
5. Fit three M2 × 8 mm countersunk self-tapping screws for plastic, length including the head. The front screw enters from outside and the rear pair from the head side. Tighten gently by hand. Check that heads sit flush and that the carrier stays seated.
6. Check retention over padding and test the electronics off your head first. Keep exposed boards dry and clear of skin. Compare balance unloaded and loaded with the USB cable independently supported. The left electronics can still tilt the frame. Check tape and screw seating before wear and repeat the acoustic baseline after fitting.

## What the checks establish

Both STLs reload as single watertight solids. The model passed 532 fit checks and 414 additional board insertion poses. A sampled thickness check found no opposing walls below 0.8 mm on either part. Some small areas still measure under 1.2 mm. The scan can miss local details and the print service may flag different areas. Printed fit, comfort, fatigue life and acoustic performance remain unverified.
