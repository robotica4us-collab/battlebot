# TCS run: 3 lb spinner rev D chassis (pin-hole-free)

Run headless on the box, 2026-12-17 evening CT. TCS repo commit 7dfd9aa; Cam Kernel 0.2.0 (Linux wheel, git ddec224b).
Input: chassis_uhmw_revD.step, sha256 064cd5e46803998ecb8bf72ca4e8ffe12b80d153aef6577c01f2b99c0db7d60f (identical to out/chassis_uhmw_revD.step).
Part: 198.0 x 198.0 x 38.1 mm (7.795 x 7.795 x 1.500 in) round UHMW.

## Result: NO NC POSTED. G-code Verify and wall/overhang checks did NOT run.

Runs, in order:
1. Material "uhmw": refused. TCS has no UHMW material token (supported: 6061-T6 aluminum, 7075, aluminum, steel, stainless, titanium, delrin, acetal, plastic).
2. Material "plastic" (UHMW stand-in), TCS suggested stock 8.3578 x 10.0 x 1.75 in: refused PATH1_VISE_OPENING (10.0 in along Y exceeds the 9.0 in vise opening).
3. Material "plastic", stock override 8.25 x 8.25 x 1.75 in: feature analysis and op plan completed; post refused with
   **PLAN_ACCESS_UNSUPPORTED: "Planned access '+X' is not supported for setup 2; no NC was posted."**

## What TCS found
Features: 35 holes, 13 pockets. Side holes (all in the wheel-well walls, axis along X): 4x Ø15 x 2.2 pilot recesses, 4x Ø5 shaft holes, 16x Ø2.4 M2 holes.
Top holes: 1x Ø8 shaft, 4x Ø4.5, 6x lid insert holes.
Smart Setup: add_op2 true, op2_required true, available setups 1, 2, 3; grip band z 0 to -38.1, grip 0.2 in, max corner radius 0.25 in.

Plan:
- Setup 1 (+Z, G54): face mill (50 mm); spot + drill 6x lid insert holes; 19 pocket/finish-pocket pairs (tools 12.7, 6.35, 4.7625, 9.525 and 3.175 mm); rough + finish OD profile (12.7); spot 5X; drill Ø8 shaft; drill 4x Ø4.5.
- Setup 2 (+X, G56): re-fixture, spot 12X, drill 2x Ø15, 2x Ø5, 8x Ø2.4.
- Setup 3 (-X, G57): same for the other side.
The rim itself has no radial pin holes any more, so the OD profile is a clean 3-axis pass from the top.

## Warnings in the plan
35x PATH1_HOLE_TOLERANCE_UNKNOWN (one per hole): "has no tolerance; drilled (G83) as planned, not reamed or bored: check it on the first article".

## Flags for Cosmo
1. The side-access gearmotor holes need setups from +X and -X (4th axis / index or re-fixture on the side). TCS cannot post those setups: it refuses side access. This is a TCS capability gap, not a geometry error in the chassis. Until it is fixed, those 24 side holes in the plan (4 pilot recesses, 4 shaft holes, 16 M2 holes) would have to be programmed separately or drilled on the side in a manual/second program.
2. TCS planned pockets 7, 14-19 with a 3.175 mm (1/8 in) end mill, which is below Cosmo's 1/4 in minimum end mill rule. Needs a tool-library / plan review before any NC is used.
3. Feeds came from the "plastic" material stand-in, not UHMW-specific feeds.

Files: tcs_result.json (full run record incl. refusal traceback), features.json, plan.json, run scripts.
