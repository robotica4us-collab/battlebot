# 3 lb titanium-blade horizontal bar spinner: rev E

**Do not cut the rev D blade, hub, bearing post or chassis.** They were drawn around a weapon motor that is not shaped like the real one, and the rev D/early-rev-E chassis had unmachinable horizontal drive-motor holes in the interior webs.

## Why
1. **Weapon motor (Repeat HUB-2812-V1.0):** Rev C and D modelled the Repeat 2812 hub motor as a plain cylinder. Repeat publishes a dimensioned drawing, HUB-2812-V1.0, in the product photos:
https://repeat-robotics.com/cdn/shop/files/HUB-2812-v1.0.webp?v=1763694219&width=1370

| | Repeat's drawing | Rev D |
|---|---|---|
| Blade screws | 4x M5 in two side lugs, 20.00 mm apart on a 49.00 mm bolt circle | 2x M5 at X +/-20 on a flat top |
| Blade pilot | 45.00 mm can, plus two 8.00 mm half-round keys at 22.00 mm | 26 mm bore |
| Blade seat | 15.88 mm above the mounting face | 34.9 mm (top of the motor) |
| Base screws | 4x M4, 5 mm deep, on an 18.50 mm **bolt circle** | 18.5 mm **square** |
| Overall length | 38.10 mm with the top washer | 34.9 mm |

2. **Drive motor mounting (4-piece drop-in/bolt-in redesign):** The previous chassis drilled 24 horizontal holes/counterbores/countersinks through the interior vertical motor webs (`|X| = 45.0..51.35`), completely blocked from side access by the closed `R_OUT = 99 mm` outer UHMW rim. Rev E replaces those integral web sections with **4 identical drop-in/bolt-in UHMW-PE mount blocks** that tie into both the chassis floor and the 2-piece Ti lid with M3 screws.

## What changed
- **Blade:** 45.25 mm bore, two 8.25 mm key notches, 4x 5.3 mm holes, and a 70 mm center blended into the bar with R15. The 254 x 38 x 4.75 mm bar and the tips are the same. The long axis runs over the lugs, as Repeat asks.
- **Chassis:** the motor boss is 30.0 mm tall (was 11.1), so the blade underside is at 45.88 mm (was 46.03). 4x 4.5 mm holes on the 18.5 mm bolt circle. One pocket from below, 32.5 mm dia x 21.3 mm deep. The weapon wire channel is 10.4 x 4.0 mm (was 6.6 x 3.0). **All 24 horizontal gearmotor holes are removed** and replaced by 4 open top-down web slots (`39.30 mm` wide for `0.15 mm` per-side slip fit) and 8x vertical M3 countersunk floor holes (`O3.4` + 90 deg CSK from belly `Z=0`). Every interior vertical corner radius is `>= 0.1295 in` (`3.29 mm`, well above the `0.126 in` floor for a 1/4 in end mill), with zero sharp concave vertical corners and zero horizontal holes.
- **4x Drop-in Drive Motor Mounts (new):** 4 identical blocks (`oute/drive_motor_mount_uhmw_revE.step`, qty 4) machined from `3/8 in` (`9.525 mm`) UHMW-PE flat bar, `39.0 mm` long x `33.9 mm` tall (exact internal chassis height), stepped down to `6.35 mm` across the `23.0 mm` center motor channel (straight-through, zero vertical corner radii) with `8.0 mm` end ears. Each block carries the `O15 x 2.2` pilot bore, `O5` shaft hole, 4x `O2.4` M2 clearance + wheel-face countersinks, plus 2x top (`O4.0 x 6.5`) and 2x bottom (`O4.0 x 7.5`) bores for M3 heat-set inserts. Tied into the UHMW floor with 2x M3 x 10 flush flat-head screws and into the Ti lid with 2x M3 x 6 button-head screws per block.
- **Hold-down:** 5/16 x 2 in shoulder screw up through a clamp plate, the boss and the motor, with an M8 washer and a 1/4-20 locknut on top. Repeat says a through shaft is required.
- **Clamp plate (new):** 32.0 mm dia x 1/8 in aluminum, so the screw heads do not bear on UHMW.
- **Removed:** K25X29X13 needle bearing, hub, post sleeve and core, thrust bearings and washers, 3 mm spacer, shaft, collar and M8 nut. The motor's own bearings carry the blade.
- **Lid:** updated to `out/lid_half_0p040in_revE.dxf` (qty 2, identical, 31 pure `LINE`/`ARC`/`CIRCLE` entities), adding 4x `O3.4 mm` holes per half (`X = +/-45.85, Y = 26.5 & 57.5`) to bolt into the 4 drop-in drive mounts with M3 x 6 button-head screws (same screw as the 8 rim lid bolts).

## Battery upgrade to 1100 mAh 4S (2026-12-18)
- **Battery:** Gaoneng GNB 1100 mAh 4S 15.2 V 60C/120C LiHV, XT30 (model GNB11004S60AHV), FPVRotors, in stock, $11.23 sale (list $18.71), checked 2026-12-18 ~3:55 PM CT:
  https://www.fpvrotors.com/product/gaoneng-gnb-1100mah-4s-15-2v-60c-120c-lipo-battery-xt30/ (200). Page lists size 62*33*25 mm and weight 88 g. It replaces the GNB 4S 650 mAh (63 x 30 x 21 mm, 72 g).
- **Mounting:** the 62 mm dimension is the axis the leads leave from (vendor dimension image), so the pack is turned with that axis along X: 62 mm long (X), 25 mm deep (Y), 33 mm tall (Z). The other way up (33 mm deep) puts the front corners 0.23 mm from the curved inner wall, so it does not fit.
- **Chassis:** the +Y battery-bay floor is pocketed from 4.2 mm down to 3.2 mm (1/8 in) over X +/-34, Y 53.4 to the front wall, with R14 (0.130 in) corners. The pocket stays 10.15 mm from the nearest drive-mount floor holes and 28 mm from the weapon boss. The 4.2 mm floor stays everywhere else, including under the weapon boss and all 8 drive-mount floor screws. No new through-floor slots were cut: the rear bay floor is covered by the Vortex, Dominion, receiver and wire runs, and trial slots there came within 0.0-0.8 mm of those parts while saving under 1.3 g each.
- **XT30:** the XT30 pair moves from in front of the battery to beside its +X lead end (X 32.5..39.5, Y 63..77, Z 20..28), clear of the X = 45 web that continues forward of the front-right mount slot. The battery - lead runs forward from the XT30, across the front bay ahead of the battery, and back down the -X side.
- **Clearances (CadQuery):** battery to front gearmotors 1.50 mm, to lid 1.90 mm, to inner wall 7.76 mm, to drive mounts 10.83 mm, to XT30 1.50 mm. XT30 to chassis 5.50 mm, to drive mounts 3.00 mm, to wall 6.32 mm, to lid 10.10 mm.

## Blade leading-edge bevel (2026-12-18)
- **What:** a 28 deg top-face single bevel on both leading edges, ground in-house by Cosmo after SendCutSend cuts the flat blank. A 0.028 in (0.711 mm) vertical land is left at the bottom of each leading edge, and the bevel runs 7.60 mm (0.299 in) back across the top face of the 0.187 in (4.75 mm) bar.
- **Where:** from |X| = 40 mm out to the tips at |X| = 127 mm (87 mm per edge), clear of the 70 mm center hub (the R15 blend ends at |X| = 36.7 mm) and the 4x M5 holes (|X| = 22.4 mm).
- **Spin and balance:** CCW viewed from above, so the leading edges are +Y on the +X wing and -Y on the -X wing. The bevel is 180 deg rotationally symmetric (symmetric-difference volume 0.0 mm3) and the blade center of mass stays at (0.000, 0.000) mm.
- **Cut file:** `out/blade_ti64_0p187in_revE.dxf` and `oute/blade_ti64_0p187in_revE.dxf` are unchanged flat blank profiles. `oute/blade_ti64_0p187in_revE.step` and the assembly show the blade after beveling.
- **Weight:** blade 185.35 g -> 173.53 g (-11.82 g). Robot 1,351.2 g -> **1,339.4 g of 1,361 g (21.6 g under)** with the 40% gyroid TPU skirt; 1,363.5 g with a 100% solid skirt.

## Weight
**1,339.4 g of 1,361 g (21.6 g under)** after the blade leading-edge bevel (1,351.2 g before it), with the GNB 1100 mAh 4S (88 g), titanium lid halves, 40% gyroid TPU skirt, all 4 UHMW drive mounts (`34.5 g`), and all 16x M3 inserts + 16x M3 tie-in screws (`14.7 g`). Before the battery change it was 1,337.2 g with the 650 mAh pack. Chassis UHMW went from 317.70 g to 315.75 g (-1.95 g) with the battery-bay floor relief. With a 100% solid TPU skirt: `1,363.5 g` (`2.5 g` over). Priced BOM lines: $402.73 (was $410.21).

SendCutSend lists its 0.187 in titanium at +0.045/-0.010 in. At full plus tolerance the blade weighs 230 g instead of 185 g, so weigh the blade before spending the remaining margin.

## Assembly order
1. Press the 8x rim M3 heat-set inserts into the chassis and 4x M3 heat-set inserts (2 top, 2 bottom) into each of the 4 UHMW drive motor mount blocks.
2. Bolt each Repeat Compact Brushed gearmotor to its standalone UHMW mount block using 4x M2 x 10 flat-head screws (flush in the wheel-face countersinks).
3. Drop the 4 motor+mount subassemblies straight down into the 4 chassis web slots and bolt them from underneath with 8x M3 x 10 flat-head screws (flush in the UHMW belly).
4. Set the 2812 weapon motor on the boss with its wire slot over the channel (-Y). Fit the aluminum clamp plate in the belly pocket and run the 4x M4 x 16 flat heads into the motor (4.1 mm into 5 mm tapped holes; do not use longer).
5. Install electronics and route wires, then bolt down the 2 identical Ti lid halves with 16x M3 x 6 button-head screws (8 rim + 8 into the drive motor mounts).
6. Drop the blade over the can onto the lugs and keys, fit the 4x M5 blade screws, push the 5/16 x 2 in shoulder screw up from below, fit the motor's top washer, M8 washer, and 1/4-20 locknut, and verify free spin.

## Verification (real CadQuery)
- **Component clashes:** `0` (every screw, insert, mount block, motor, wheel, wire, and electronic component checked).
- **Wire clashes:** `0` (0 clashes, 0 near-misses `< 1 mm` to moving parts).
- **Chassis DFM audit:** `0` horizontal/non-vertical cylindrical faces, `0` sharp concave vertical edges, minimum milled vertical interior corner radius = `3.29 mm` (`0.1295 in >= 0.126 in`).
- **DXFs:** `out/blade_ti64_0p187in_revE.dxf` and `out/lid_half_0p040in_revE.dxf` (31 pure `LINE`/`ARC`/`CIRCLE` entities, metric mm).
- **Viewer & renders:** `viewer/spinner_revE_viewer_model.json`, `oute/render_assembly_iso_revE.png`, `oute/render_chassis_interior_revE.png`.

## Files
- `spinner_revE.py`, `wires_revE.py`, `build_viewer_revE.py`
- `bom_revE.csv`
- `out/blade_ti64_0p187in_revE.dxf`, `out/lid_half_0p040in_revE.dxf`
- `oute/`: `chassis_uhmw_revE.step`, `drive_motor_mount_uhmw_revE.step`, `lid_half_ti_0p040in_revE.step`, `blade_ti64_0p187in_revE.step`, `weapon_clamp_plate_al_revE.step`, `skirt_tpu_revE.step`, `wheel_1p75in_tpu_fallback_revE.step`, `spinner_3lb_assembly_revE.step`, `massprops_revE.json`, and VTK check renders.
- `viewer/spinner_revE_viewer_model.json`
