# 3 lb titanium-blade horizontal bar spinner: rev D (final)

Rev D per Cosmo, 2026-12-17 8:54 PM CT: brushed drive motors + brushless weapon motor, professional cable routing, component links, remove skirt pin holes from the chassis, run the chassis through TCS.

## Changes from rev C
- Drive: 4x Repeat **Compact Brushed** gearmotors (4 mm shaft, 22.6:1, 45.5 g each) replace the brushless Compact 1806 Mk2. Mount holes changed to the Compact Brushed pattern: Ø5 shaft clearance, Ø15 x 2.2 pilot recess, 4x Ø2.4 M2 clearance on Ø18 BC, M2 flat-head countersinks on the wheel-well face.
- Drive ESC: 1x **Dominion Dual Brushed Drive ESC**, 21.2 x 21.2 x 2.5 mm, 2-4S LiHV, 6.25 A per channel, laid flat on the floor of the rear bay at (2, -86.5). The FS2A receiver sits on top of it on 1.5 mm foam tape (Z 8.2-13.2). Placed by bounding-box reasoning; one final clash check on the finished assembly.
- Wheel hubs: Repeat Gold Clamp Hub, 4 mm bore.
- Lid: 3/32 in (2.381 mm) UHMW instead of 1/8 in, for weight margin.
- **Update 2026-12-17 ~11:10 PM CT:** lid is now 2 identical mirrored Ti-6Al-4V halves, 0.040 in (1.016 mm), split on Y=0 (out/lid_half_0p040in_revD.dxf, qty 2; STEP halves in out/). The 2 side lid holes at (+/-95.825, 0) are replaced by 4 seam-edge holes at (+/-95.30, +/-10.00) on the same R 95.825 mm bolt circle: 8x M3 lid screws, 4 per half.
- Chassis interior corners: all vertical interior concave corners filleted to >= 0.1295 in (channel/boss junctions, wheel-well outer corners at (+/-90.78, +/-18.5) R 0.130 in). The 2 bracing ribs were removed: after the rib-gap cut each was a 7.5 mm stub, and the slot between stub and center boss made TCS pick a 3/32 in tool whose pocket link was refused.
- Clash check after the update: 0 component clashes, 0 wire clashes.
- **Skirt pin holes removed**: the 8 radial Ø1/8 in pin holes are gone from the chassis rim and from the TPU skirt. The skirt stays in the assembly and the viewer (with its toggle). Optional: locating pins can be drilled at assembly if wanted; the chassis is not pre-drilled, so the rim mills cleanly.
- Harness routed (see below).

Unchanged: 25 mm needle bearing stack (JLCMC J-BCWE-K25X29X13 + 2x BCWD-0821 + 4x AS0821), 0.080 in ground clearance, round UHMW chassis 198.0 mm OD, TPU skirt, 2812 800kv weapon + Vortex 80A, GNB 4S 650 battery.

## Dimensions and weight
- Chassis OD 198.0 mm (7.795 in); TPU skirt OD 204.0 mm (8.03 in).
- Height: chassis 38.1 mm + 0.040 in lid 1.016 mm = 39.12 mm (1.540 in) to top of lid.
- Ground clearance 2.032 mm = 0.080 in.
- Weight after the update: **1376.3 g** of 1361 g, **15.3 g OVER** (skirt printed at 40%). With a solid skirt: 1400.3 g, 39.3 g over. Chassis 328.7 g, Ti lid halves 92.2 g together. Easiest trim: make the 0.040 in lid halves from UHMW instead of Ti (about 19 g for both halves, saving about 73 g). Keep the skirt at 40% infill.

## Electronics placement (rear bay)
- Dominion: flat on the floor, rear bay.
- FS2A: stacked above the Dominion on foam tape.
- Vortex 80A: rear-left bay, on edge.
- FingerTech switch: rear.
- Battery GNB 4S 650 on edge in the front bay: 2.0 mm to gearmotors, 3.9 mm to lid, 10.4 mm to wall.
- Room for wiring and strain relief remains in the rear bay; no wire clashes.

## Harness
- Battery XT30 -> FingerTech switch -> bus -> Vortex and Dominion, 16 AWG red/black: around the battery ends, under the front drive motors (Z ~6.5), over the mid-side bracing ribs (Z ~19), under the rear drive motors, along the rear wall to the switch; switch to the Vortex top edge and down the rear wall to the Dominion battery pads.
- Weapon phases (3): milled floor channel under the 2812 boss -> under the rear-left drive motor -> Vortex front face. Clear of the rotor.
- Drive leads (8, paired): rear motors straight back to the Dominion motor pads; front motors drop beside the bearing boss, run under the same-side motors, climb over the rib, continue under the rear motors to the Dominion. Two motors per Dominion channel wired in parallel (left pair / right pair).
- Signal: FS2A -> Vortex and Dominion, 3-wire servo leads along the rear wall behind the RX.
- **Clash check (one, on the finished assembly): 0 component clashes, 0 wire clashes.** No wire is within 1 mm of the rotor, blade or wheels.

## DFM
Drilled holes only, no tapped UHMW, 1/4 in minimum end mill. Chassis STEP has no radial pin-hole cylinders (horizontal-axis cylinders are only the M2, Ø5 shaft and Ø15 pilot features of the gearmotor mounts).

## TCS
See tcs/TCS_report_revD.md and out/tcs_op1/TCS_Op1_report_revD.md (Op1 re-run after the corner fix: still no NC, PLAN_POCKET_FLUTE_TOO_SHORT). TCS planned the part (3 setups) but **posted no NC**: PLAN_ACCESS_UNSUPPORTED for the +X side gearmotor-hole setup. Also flagged: some pockets planned with a 1/8 in end mill (below the 1/4 in minimum).

## Files
- out/: chassis_uhmw_revD.step, lid_uhmw_revD.step, skirt_tpu_revD.step, blade_ti64_0p187in_revD.step/.dxf, hub/post parts, assembly STEP, massprops_revD.json, renders, viewer screenshots.
- bom_revD.csv: verified links, prices, stock.
- Sources: spinner_revD.py, wires_revD.py, build_viewer_revD.py, viewer_revD.tsx.
- Previous revision archived in "old versions/revC/".
