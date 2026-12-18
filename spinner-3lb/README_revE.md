# 3 lb titanium-blade horizontal bar spinner: rev E

**Do not cut the rev D blade, hub, bearing post or chassis.** They were drawn around a weapon motor that is not shaped like the real one.

## Why
Rev C and D modelled the Repeat 2812 hub motor as a plain cylinder. Repeat publishes a dimensioned drawing, HUB-2812-V1.0, in the product photos:
https://repeat-robotics.com/cdn/shop/files/HUB-2812-v1.0.webp?v=1763694219&width=1370

| | Repeat's drawing | Rev D |
|---|---|---|
| Blade screws | 4x M5 in two side lugs, 20.00 mm apart on a 49.00 mm bolt circle | 2x M5 at X +/-20 on a flat top |
| Blade pilot | 45.00 mm can, plus two 8.00 mm half-round keys at 22.00 mm | 26 mm bore |
| Blade seat | 15.88 mm above the mounting face | 34.9 mm (top of the motor) |
| Base screws | 4x M4, 5 mm deep, on an 18.50 mm **bolt circle** | 18.5 mm **square** |
| Overall length | 38.10 mm with the top washer | 34.9 mm |

The drive gearmotors were checked against Repeat's Compact Brushed drawing the same way. They match, so the 24 side holes are unchanged.

## What changed
- **Blade:** 45.25 mm bore, two 8.25 mm key notches, 4x 5.3 mm holes, and a 70 mm center blended into the bar with R15. The 254 x 38 x 4.75 mm bar and the tips are the same. The long axis runs over the lugs, as Repeat asks.
- **Chassis:** the motor boss is 30.0 mm tall (was 11.1), so the blade underside is at 45.88 mm (was 46.03). 4x 4.5 mm holes on the 18.5 mm bolt circle. One pocket from below, 32.5 mm dia x 21.3 mm deep. The weapon wire channel is 10.4 x 4.0 mm (was 6.6 x 3.0).
- **Hold-down:** 5/16 x 2 in shoulder screw up through a clamp plate, the boss and the motor, with an M8 washer and a 1/4-20 locknut on top. Repeat says a through shaft is required.
- **Clamp plate (new):** 32.0 mm dia x 1/8 in aluminum, so the screw heads do not bear on UHMW.
- **Removed:** K25X29X13 needle bearing, hub, post sleeve and core, thrust bearings and washers, 3 mm spacer, shaft, collar and M8 nut. The motor's own bearings carry the blade.
- **Lid:** no change. Use out/lid_half_0p040in_revD.dxf, qty 2, with M3 x 6 screws. M3 x 8 bottoms out in the 6.5 mm bores.
- **Script:** every screw is now in the clash check. That showed the 8 left-side gearmotor screws drawn 4 mm too far out; fixed. The FITS line prints thread engagement and stack clearances.

## Weight
**1318.7 g of 1361 g, 42.3 g under,** with titanium lid halves and a 40% skirt. With a solid skirt: 1342.8 g, 18.2 g under. Rev D was 1376.3 g, 15.3 g over.

SendCutSend lists its 0.187 in titanium at +0.045/-0.010 in. At full plus tolerance the blade weighs 230 g instead of 185 g, which would use all of the spare weight. Weigh the blade before spending it.

## Assembly order
1. Set the motor on the boss with its wire slot over the channel (-Y). The M4 holes then line up on the diagonals.
2. Fit the plate in the pocket and run the 4x M4 x 16 flat heads into the motor. They go 4.1 mm into holes tapped 5 mm deep, so do not use longer screws.
3. Drop the blade over the can, onto the lugs and keys. Fit the 4x M5.
4. Push the shoulder screw up from below. Fit the motor's own top washer, the M8 washer and the locknut.
5. Snug the nut, then check that the can spins freely.

## Check on the real motor before cutting metal
- M5 rows: 20.00 mm apart, 22.37 mm from center. The 22.37 comes from the 49.00 mm bolt circle.
- Wire bundle: the channel is sized for three 2.4 mm leads side by side. That size is scaled from photos, not published.

## How this was checked
CadQuery was not available where rev E was written, so spinner_revE.py and wires_revE.py have **not been run in real CadQuery yet**. They were run in a numeric stand-in that reproduces rev D's published weights to within 0.05 g per part and its 1376.3 g total. In it, rev E has 0 component clashes and 0 wire clashes. The blade DXF was read back separately: 2 closed loops, 26 LINE/ARC entities, 8808.8 mm2, which matches the script's blade weight.

## To finish
- Run `python3 spinner_revE.py` in CadQuery. It writes the STEP files, the blade DXF and the weights to oute/, and prints the clash check. Then run `python3 wires_revE.py`, which prints the wire check.
- Renders, the viewer and the TCS run are still rev D.

## Files
- spinner_revE.py, wires_revE.py
- bom_revE.csv
- out/blade_ti64_0p187in_revE.dxf (mm, LINE and ARC only)
