# TCS Op1 run: 3 lb spinner rev D chassis, corner fix + 2-piece Ti lid (2026-12-17 ~11:07 PM CT)

Run headless on the box. TCS repo commit 7dfd9aa; Cam Kernel 0.2.0. Material "plastic" (UHMW stand-in), stock override 8.25 x 8.25 x 1.75 in.
Op1 only: plan_mill_ops filtered to setup == 1 (+Z, Setup 1).
Input: chassis_uhmw_revD.step, sha256 e0b4eb71bad2ebb9c1b25534e817b97092db02d3a766cb9e6f870464e85f8afc (identical to out/chassis_uhmw_revD.step).

## Geometry in this run
- All interior pocket corners filleted: rib inner-end corners, channel/boss junctions, wheel-well outer corners at (+/-90.78, +/-18.5) R 0.130 in (3.302 mm).
- The two bracing ribs were removed. After the rib-gap cut they were only 7.5 mm stub islands, and the narrow slot between each stub and the center boss forced TCS onto a 3/32 in end mill whose pocket link was refused.
- Lid: 2 mirrored Ti-6Al-4V halves, 0.040 in, 8x M3 lid holes in the chassis at the R 95.825 mm bolt circle.
- Corner scan: 0 sharp vertical interior concave corners. TCS pocket outlines: milled pockets corner radius 0.1295-0.195 in. The 8 pockets of depth 6.5 mm at 0.0787 in are the Ø4 lid-insert holes (drilled, not milled).
- Clash check: 0 component clashes, 0 wire clashes, no wire within 1 mm of rotor, blade or wheels.

## Result: NO NC POSTED. No cut-time estimate. G-code Verify did not run.

Earlier refusals on the way (for the record):
1. With the stub ribs: PLAN_POCKET_CORNER_TOO_TIGHT (sharp wheel-well outer corners), then after those were filleted:
   PATH1_MISSING_POCKET: "Pocket link from (1.5036, 0.0285) cannot reach the next loop without crossing an island (needs 0.0469 clearance)".
   The message named "Added Chamfer (2D) (1) T10", but replaying the emitted job section by section showed the real failing section is "Pocket 8" (the center cavity, T11 3/32 in). The same section posts with a 3/16 or 1/4 in tool.
2. Trial joining the stub ribs to the center boss: PLAN_FEATURE_DUPLICATE: "Planned feature bore Ø0.3150 in is both a hole and a window and they do not pair by XY; no NC was posted."

Final run (ribs removed):
**PLAN_POCKET_FLUTE_TOO_SHORT**: "The blind hole Ø0.5906 in at X1.8583 Y-1.6535; ... Ø0.0945 in at X-1.9882 Y1.9041 is 1.5000 in deep. Its opening is Ø0.0945 in and fits T3 1/32 FLAT EM, but that mill has a 0.2500 in flute and does not reach the floor. A mill that fits the opening and has at least 1.5000 in of flute is needed; no NC was posted. Buy: 5/64 in flat end mill, flute length >= 1.5 in, price needed, or add an equivalent tool you have."

Reading: the Ø0.0945 in (2.4 mm) features at (+/-50.5, +/-35.6) and (+/-50.5, +/-48.4) mm are the side M2 gearmotor screw holes, drilled along X from the wheel wells in the side setups, not top features. TCS treats them as 1.5 in deep blind holes from the top in Op1. The corner-radius refusals are gone; this is a different, later refusal. Not iterated further (K.I.S.S.).

Plan filter seen: 44 -> 34 ops and 56 -> 46 ops kept for setup 1.

Files: run_op1.py, op1_result_drop_ribs.json (final run), op1_result_current.json (stub-rib run), op1_result_join.json (join trial), features_op1.json.
