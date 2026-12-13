# 3 lb drum beetle - TimeMFG concept (design suggestion; not built, not shop-verified)

Matches Cosmo's two pictures: chamfered-octagon UHMW body (140 x 100 x 38 mm, 1.4:1), full-length side wheel pockets, back-to-back
drive gearmotors on the axle line bolted through the side walls, weapon outrunner front-left belted to the drum's left end, ESCs front-right, battery rear,
two taller chamfered front arms (52 mm) carrying a 46 x 85 mm 7075 drum (+11 mm bolt-on pulley) on a dead 8 mm shaft. Ti lid on top, notched around wheels, arms and belt.

## Files (all in /workspace/battlebot/)
- DFM pass 2026-12-13: every part is machinable on the VF-4SS (3-axis) and NLX 2500 (live tooling); see 'Machining plan'. jlcmc_purchase_list.csv = orderable JLCMC lines.
- hole_check.py (machining hole-access ray cast, see Guard section); beetle.py parametric CadQuery (run with /home/box/.venvs/cnc-agent-pro/bin/python); weapon_math.py; render_vtk.py (renderer); bom.csv; weight_budget.csv
- out_files/: guard_ti64_0p040in.step + guard_ti64_0p040in_flat.dxf (bent 0.040 in guard and flat pattern), holes.json (hole table used by hole_check.py), beetle_drum_assembly.step, chassis_uhmw.step, lid_ti64_0p063in.step + .dxf, drum_7075.step, impactor_ar500.step, drum_shaft_8mm.step, massprops.json, weapon_math.json, stl/ (render meshes)
- Renders (1920 x 1440): out_files/render_lid_on_iso.png, render_lid_off_iso.png, render_lid_off_top.png
  Rendering: VTK offscreen (Mesa software GL, no GPU), fine STL tessellation (0.03 mm / 6 deg), smooth normals with 38 deg sharp-edge split, 3-point lighting, SSAO, 2x supersampling, dark feature-edge outlines, soft projected ground shadow. Reproduce: xvfb-run python render_vtk.py {iso_on|iso_off|top} 2 1920 1440

## Key choices
- Chassis: ONE UHMW block (about 6.0 x 6.75 x 2.25 in). Arms integral (no shaft bosses: the O8 shaft runs straight through the 12 mm arms, ring-retained outside). No undercuts anywhere.
- Walls: 6 mm outer walls and wheel-pocket sleeves, 3.2 mm floor, nothing under 3 mm (thinnest: rib end 3.0, rail frame 3.0, insert bores 3.5 from the wheel pocket). R3 on the 8 octagon corners. NO chamfers (2026-12-13: the 1 mm top/bottom chamfers were cosmetic, the bottom one is an undercut band for the planner, and the top one made a 1 x 6.35 mm knife-edge notch against the arm filler).
- **Minimum internal vertical radii:** R5 (O10 tool) for everything deep (cavity 34.8 deep = 3.5 x D, belt notch, wheel pockets 38 through, corner block); R6.35 (O12.7 tool) at the arm / front-face corners (52 mm tall); R3 (O6 tool) for shallow features (receiver rail frame, rib free end R3 full round, lid corners, impactor seats). Floor-to-wall corners are sharp (flat end mill).
- Lid: Ti-6Al-4V **0.063 in (1.60 mm)**, 79 g, 2D profile only. **Lid screws are ISO 7380 M3x6 button heads in plain O3.4 holes** (a full 82-90 deg M3 countersink needs ~1.9 mm of sheet; 1.6 mm cannot be flush, so no countersink and no dimple). Inside corners R3 (min R2 allowed).
- Lid fastening: 4x M3 brass heat-set inserts (JLCMC EMLZ-M3-L5.5) in O4.0 x 6.5 deep drilled bores (118 deg drill point, no flat floor) in the rear corner bosses, the front-right corner block (inner corner R7) and the full-round centre-brace end. Screw engagement about 3.9 mm into a brass insert; the front-left belt-notch corner has no screw. No tapped UHMW holes anywhere. UHMW thread flag: heat-set inserts in UHMW pull out at far lower load than in metal; the lid is a light-duty cover, so inserts are acceptable, the centre-brace insert (thinnest surrounding material) is the weakest. If a lid screw ever strips, go to a through-bolt + nyloc nut there.
- Drum: 7075-T6. Two AR500 impactors 12 x 8 x 76 mm, 180 deg apart, in 3 mm deep milled-flat seats (R3 pocket corners), 3x M4x10 12.9 SHCS each into M4 tapped holes 8 deep (6.2 mm engagement = 1.55 x D, no Helicoil needed). Tip radius 28 mm. Symmetric pads, holes and bolt patterns, so the drum balances; balance as a set.
- Pulley: bought 36T H3M (9 mm belt) bolted to the drum left face with 4x M2.5x16 into tapped holes (PCD 28, 7 deep; 2 mm web to the bearing seat). The drum has no cut belt groove.
- Shaft: plain turned O8 h7 x 133 mm (no grooves), clamped by two JLCMC set-screw locking rings outside the arms. DIN 471 ring grooves (0.9 wide) were dropped because the NLX groove tools are 1.59 mm and wider.
- Drive: 2x Repeat Compact 1806 Mk2 on 1.75 in Repeat wheels, bolted through the 6 mm side walls (O10 shaft hole + 4x O3.4 on an 18 mm square).
- Weapon motor: 6 mm rib, O12 pilot + 4x O4.5 holes on an assumed 16 mm square (M3 clearance, about +/-0.6 mm float for belt tension). Drilled through the 6 mm left wall and the rib in one go; the wall holes double as screwdriver access. O6 relief drill at the rib/front-wall corner so the 28 mm motor clears the cutter radius.
- Belt: 210-3M x 9 mm, 18T:36T (2:1), centre distance 63.9 mm.
- Drum clearances: 1 mm thrust washers between drum / pulley and the arms (arm inner faces at +-49).

## Weapon (out_files/weapon_math.json)
J = 1.65e-4 kg m^2 (drum, impactors, screws, pulley from CAD), tip radius 28 mm.
- 4S nominal 14.8 V, at 90% of no-load: 11,990 drum rpm, tip 35 m/s, **129.7 J**, spin-up to 90% about 0.5 s
- 4S full charge 16.8 V: 13,600 rpm, 40 m/s, 167.1 J, about 0.55 s
Assumes 45 A limit, 0.05 ohm total resistance (assumed), 90% belt efficiency; real spin-up probably 0.5-1 s with battery sag.

## Weight
**1253.7 g est vs 1361 g limit: 107.3 g (7.9%) margin with the 0.040 in Ti guard** (was 1288.9 g, 72.1 g margin, with the 0.063 in guard; was 1187.3 g, 173.7 g before any guard) (was 1184.5 g before the 4S 650 battery swap) (was 1212.5 g before the DFM pass). See weight_budget.csv. CAD masses use handbook densities (UHMW 0.94, Ti-6Al-4V 4.43, 7075 2.81, steel 7.85). Bought-part weights are Repeat spec or store weights, several are estimates; weigh everything on arrival.
Interference re-check after the DFM changes: chassis vs lid 0 mm3; no bought part, drum, pulley, belt, ring or washer touches the chassis; only intended overlaps are the M4 thread engagement (24.9 mm3 each) and the weapon-motor shaft in the 18T pulley.

## Rule assumptions (NHRL Open Rules 2026, wiki.nhrl.io, read 2026-12-13)
- 3 lb class: weight at or below the class max at the start of each fight.
- Master power cut-off (switch or removable link) must cut all weapon and drive power, be reachable without disassembly (tape allowed, zip-ties not), deactivated within 15 s: FingerTech switch under the O8 lid hole.
- Radio failsafe: on signal loss / transmitter off, drive stops within 30 s and weapon within 60 s; dedicated receiver required.
- Battery nominal voltage max 75 V without approval (4S = 14.8 V). Check the NHRL batteries and charging pages for LiPo bag/charging rules before an event.
- Weapon lock required: plan a pin or block through the arms (not modelled).

## Receiver (Cosmo's owned Flysky FS2A 4CH)
AFHDS 2A, PWM outputs, failsafe capable, 3.3-10 V, 11 x 25 mm, 0.9 g, height not given (about 5 mm assumed). Pocket = 27 x 13 mm with 1 mm clearance each side and 4 mm wire notches.
**Set the FS2A failsafe so loss of signal gives drive neutral and weapon off, and test it before every event.** Also check that its PWM outputs connect to the AM32 dual drive ESC and the weapon ESC (standard servo-style signal plugs; power the FS2A from an ESC BEC within 3.3-10 V).

## Assembly notes
1. Heat-set the 4 lid M3 inserts (soldering iron, flush to 1 mm below the top face). 2. Bolt gearmotors through the side walls from the cavity side (shaft into the pocket, M3x10 into the motor); clamp hubs + wheels in the pockets.
3. Bolt the weapon motor to the rib with 4x M3x10 through the wall access holes, 18T pulley on its shaft. 4. (Guard last) Press the 608ZZ pair into the drum, bolt the 36T pulley (4x M2.5x16), bolt impactors (M4x10, thread-lock).
5. Slide the drum between the arms with one 1 mm thrust washer each side, insert the O8 shaft, clamp with the locking rings outside the arms. 6. Route the belt through the front-wall notch, tension by sliding the motor in its O4.5 holes, lock.
7. Electronics: ESCs front-right, FS2A in its pocket rear-right, battery rear-left (strap), switch rear-right. 8. Lid on with 4x M3x6 button head.

## Machining plan (stock, machine, setups/ops, minimum tool or radius - no speeds or feeds)
**Chassis (UHMW)** - stock 6.0 x 6.75 x 2.25 in plate. Haas VF-4SS, 5 setups (S1 top, S2 bottom, S3 +X side, S4 -X side, S5 two 45 deg angle-fixture setups left/right), all 3-axis, no undercuts:
- S1 top: face, outline profile (vertical-walled arms 52 mm tall; R6.35 at the arm/front-face corners), cavity, wheel pockets (through), corner block, brace, rib, belt notch, receiver rail frame, 4 insert bores O4.0 x 6.5 (drill), O6.35 corner relief (35 deep, 1/4 in end mill plunge or drill). No chamfers, no chamfer mill. Tool set for the whole chassis: 3/8 in end mill (R4.76, deep R5 features), 1/4 in end mill (R3.175, all shallow corners; R_MIN 3.2), 1/2 in end mill (outline, R6.35 arm corners), 50 mm face mill, spot drill, and drills O2.05... see 'Hole table'. No 1/8 in tool is needed.
- S2 bottom (flip, soft fixture with relief for the arms, locate on the insert bores or probe): face and clean the through pockets. No bottom chamfer any more.
- S3 (+X side up) and S4 (-X side up), 3-axis, short drills from the open wheel-pocket side: gearmotor O10 + 4x O3.4 through the 6 mm wall, arm shaft hole O8.05 through the 12 mm arm. S4 also drills the weapon-motor O12 + 4x O4.5 through wall and rib (about 26 mm deep: peck, about 5.9 x D). Side holes therefore need extra setups; they cannot be drilled in a vise during S1.
- S5 (tilted, 45 deg angle fixture, left and right): the 8 guard holes are now plain O3.4 THROUGH holes drilled along each 45 deg face normal (rear 13.5 mm path, front 6.0 mm path), each followed by a 6.1 AF hex nut trap cut from the exit side along the same axis (floor square to the bolt). No bosses. These holes are NOT planned by TCS (see TCS section).
- Walls >= 3 mm everywhere. No chamfers. Brass inserts (4, lid only), no tapped UHMW holes. Setup count: 5 (S1, S2, S3, S4, S5 x2 faces = 6 workholding changes counting both 45 deg faces).
**Guard (Ti-6Al-4V Gr5 0.040 in)** - SendCutSend laser-cuts the 339.56 x 40.00 mm flat pattern (guard_ti64_0p040in_flat.dxf, 8 x O3.4 holes, cut tolerance +/-.005 in). SendCutSend does not bend Gr5, so bend it in-house: 6 x 45 deg on the BEND lines at inside radius 4.57 mm (warm form recommended; use a 4.6 mm radius punch/die, check springback with a coupon first).
**Lid (Ti-6Al-4V Gr5)** - 0.063 in flat, SendCutSend laser cut (cut tolerance +/-.005 in), blank about 5.5 x 3.9 in, from lid_ti64_0p063in.dxf; 2D only, one setup. Plain O3.4 x4 and O8 holes, inside corners R3 (R1.5 minimum permitted). No countersink: button head M3x6.
**Drum (7075-T6)** - stock O2.0 in bar, about 4.6 in (117 mm) to hold. NLX 2500, 2 ops:
- Op1: face, turn O46, chamfers, drill/bore O20 through from this end, bore O22 x 7 deep seat (0.625 in bar suffices), part off with the 3 mm blade.
- Op2: reverse in soft jaws, face to 85 mm, bore O22 x 7 seat. All turned features end here.
- Live tooling (C-axis, X-axis tools only if the live holders are radial; otherwise do these on the VF-4 in soft jaws): 2 impactor seat flats 76.4 x 12.2 x 3 deep with an O6 end mill (R3 corners), 6x M4 tap drill O3.3 x 8, 4x M2.5 tap drill O2.05 x 7 on PCD 28 in the pulley face. Min tool: O6.
**AR500 impactors** - 12 x 8 mm bar (1/2 x 5/16 in), 2 blanks 76 mm. Waterjet or plasma the outline (R3 corners, no chamfer), pierce 3x O4.5; counterbore O7.5 x 4.2 with a carbide end mill or EDM. Carbide only; deburr.
**Shaft** - O3/8 in 4140 pre-hard bar, about 5.5 in. NLX: face, turn O8 h7 x 133 mm, 0.5 mm chamfers both ends, part off. One op, no grooves.
**Brackets / motor mounts** - none separate: all mounts are integral to the chassis (rib, side walls). Holes sized for the Repeat 1806 pattern (18 mm square) and an assumed 16 mm square on the 2836.

## Open items
- Confirm the 1806 Mk2 envelope (modelled O24 x 40) and 18 mm bolt pattern, and the 2836 shaft diameter and 16 mm mounting pattern (assumed) against Repeat's STEP / calipers before cutting.
- Confirm the M3 insert bore (O4.0 assumed) and the thrust-gasket OD/thickness from the JLCMC drawings; JLCMC exact part numbers and prices for bearings, pulleys, belt and M3/M2.5 screws need the site filter (see jlcmc_purchase_list.csv). Nothing was downloaded or run from JLCMC.
- The weapon motor sits about 0.5 mm from the R5 cutter fillet at the rib/front-wall corner except where the O6 relief drill removes it; check on the first part.
- ESC/battery/switch dimensions are envelopes; check before cutting. Weapon lock pin is not modelled.

## Drum clocking (2026-12-13)
- `DRUM_CLOCK` in beetle.py (or env `DRUM_CLOCK`), default **90 deg**: drum, impactors, their screws and the 36T pulley rotated 90 deg about the drum-shaft axis, so the impactors face front and back (was top and bottom at 0). No interference: nearest gap drum/pulley to chassis 2.5 mm, rear impactor to chassis 5.5 mm; checked against chassis, arms and lid. Previous assembly saved on the box in pre_clock/.

## Battery upgrade to 4S 650 (2026-12-13, Cosmo approved)
- New pack: **GNB 650 mAh 4S 120C HV LiPo, XT30** - 63 x 30 x 21 mm (L x W x H), 70 g (Rotor Village; Gaoneng factory lists 74 g), CAD $21.99, 42 in stock when checked: https://rotorvillage.ca/gnb-650mah-4s-120c-hv-lipo-xt30/ . Replaces the GNB 4S 450 80C (64 x 18 x 26, 61 g).
- Why this one: the common GNB 4S 650 80C "square type" is 64 x 28 x 26 mm (79 g) and is 28 mm deep, too deep for the rear bay. The 120C HV pack is only 21 mm deep, and its 120C rating gives 0.65 x 120 = **78 A continuous**, against 36 A for the old 450 80C (+42 A), so it clears the "at least 36 A more headroom" target. The weapon ESC is rated 45 A, so the pack no longer sags as the limit.
- Orientation: laid flat, 63 mm across X, 21 mm front-to-back, 30 mm tall. 4.8 mm gap to the lid underside.
- Chassis change: the rear wall behind the battery only (x -48..18) is thinned from 6 mm to **3 mm**, making a battery bay y -47..-44 with R5 inner corners (O10 tool), cut from the top in setup 1. No undercuts, chassis outer size unchanged (did not grow), centre brace and lid screws unchanged. Rear wall stays 6 mm outside x -48..18 and at the rear corner lid-insert bosses.
- Battery position x -46.5..16.5, y -46..-25. Clearance: 1.0 mm to the rear wall, 1.0 mm to the centre brace, about 1.5 mm each side; at the R5 bay corners the rounded pack corners come to about 0.3 mm. Still held by the strap.
- Weight: chassis 219.4 -> 213.2 g, battery 61 -> 70 g. **Total 1187.3 g, margin 173.7 g (13%)** under 1361 g.
- Interference re-check: none (chassis vs all parts, lid vs chassis 0 mm3; only the intended M4 thread engagement remains).
- LiHV note: 15.2 V nominal / 17.4 V full if charged as LiHV, vs 14.8 / 16.8 V for standard LiPo. Charged as a normal LiPo (16.8 V full) the earlier weapon numbers stand; charged to 17.4 V the drum would spin about 3-4% faster. weapon_math.py inputs (J, Rm) did not change, so it was not rerun. Use a LiHV-capable charger if charging to 17.4 V.
- Previous assembly saved as out_files/beetle_drum_assembly_v3.step; previous sources/outputs in pre_batt650_out/ and beetle_pre_batt650.py.

## Rear/side Ti guard (2026-12-13, Cosmo approved: "add a ti strip across the back that wraps around the sides and covers both wheels")
**One bent Ti-6Al-4V Gr5 strip, 0.040 in (1.016 mm) x 40 mm wide**, 60.9 g (CAD, 4.43 g/cc). Changed from 0.063 in (96.1 g) on 2026-12-13 by Cosmo: laser cut flat by SendCutSend, bent in-house (SCS does not bend Gr5). Files: out_files/guard_ti64_0p040in.step, guard_ti64_0p040in_flat.dxf (layers CUT, BEND, NOTES).
- Shape: follows the octagon outline 3.5 mm off the chassis (uniform offset): rear flat panel, two 45 deg rear-corner panels, two straight side panels running forward outside the wheels, and a 45 deg front flange on each side that sits on the chassis front chamfer. That is 6 bends of 45 deg (3 per half), all the same inside radius, all in the same direction, straight bend lines, no compound curves. Guard z 1.0 .. 41.0 mm (40 mm tall: covers the whole wheel height, 1.4 mm above the lid top at 39.6); the bottom edge is 4.23 mm above the ground line (tyre bottom z=-3.225 is the lowest point, so the tyres still touch the floor).
- Front ends: stop at 1.22 mm short of the arms' rear faces (x=61 start) and 24.4 mm from the drum surface; nothing of the guard reaches the drum swept radius (28 mm tip radius at y=90 is far forward of the guard end).
- **Bends: inside radius 4.5 t = 4.57 mm, k-factor 0.40, bend allowance BA = (pi/4)(R_in + K t) = 3.91 mm per 45 deg bend, setback 1.89 mm.** Flat length 339.56 x 40.00 mm; bend lines at 56.51, 80.75, 153.77 mm measured from the rear centre line (mirrored); O3.4 holes at 66.02 mm (rear pair) and 165.48 mm (front pair) from the centre line, 2 holes at each position (z 9.5/24.0 rear, 17.4/33.0 front). **Warm forming is recommended** for Gr5 (about 600-700 C in a die); cold bending at 4.5 t is at the limit and springs back a lot, so over-bend and test a coupon. The earlier 0.063 in design (R_in 7.2, flat 339.98 x 40) is kept on the box in pre_040_out/.
- **Fasteners (changed 2026-12-13): 8 x M3 through-bolts with nyloc nuts, NO bosses and NO inserts in the guard joint.** Per hole: M3 ISO 7380 button screw (4 rear M3x20, 4 front M3x16) through the guard, a loose O6.5 x 3.5 mm spacer (gap between the Ti and the UHMW face, so a hit bends the guard before it loads the chassis), the UHMW wall (O3.4 hole along the face normal), then a DIN 433 small M3 washer (O6 x 0.5) and an M3 nyloc nut (5.5 AF x 4) sitting in a hex trap (6.1 AF: holds the nut against turning, corners clear 1/8 in cutter radii) cut from the cavity / wheel-pocket side. Positions: rear z 11.5 and 24.0 at s=5.0 (nut sits in the cavity wall, 7.5 mm UHMW under the washer), front z 17.4 and 33.0 at s=4.6 (nuts in the wheel-pocket ceiling, 3.0 mm UHMW under the washer). Rear z moved 9.5 -> 11.5 so the nut clears the receiver rails. Programmatic checks: all hardware vs every part and chassis = 0 interference.
- Clearances (CAD distances, guard vs part): wheels 5.9 mm (>= 2 mm radial and side), lid 4.7, drum 24.5, impactor 23.6, 36T pulley 27.1 mm, belt 15.2 mm, locking rings 33.6, arms 1.22 mm (both sides), ground clearance 4.23 mm (>= 3). Chassis vs guard (bosses seated): 0 mm3 interference; guard vs lid 0; drum, arms, wheels 0. Tyres still touch the floor (wheel bottom z -3.225; guard bottom z +1.0) and turn freely.
- Wheel install/removal: take off the 8 guard screws (the nyloc nuts stay captive in their hex traps; the 8 spacers are loose, keep them) and lift the guard off the faces; the wheels then come off the shaft clamp hubs sideways in the pocket, as before. Wheels cannot be changed with the guard on (5.9 mm side gap). The weapon motor and gearmotor mount screws are also reached with the guard and wheel off.
- Chassis weight 214.3 -> 216.5 g (bosses removed, chamfers removed, arm top slope removed: arm is a plain rectangle).

## DFM fix: weapon-motor (2836) mount holes (2026-12-13, Cosmo's bug)
- Bug reproduced with hole_check.py on the pre-fix chassis (pre_guard_out/chassis_uhmw.step): the two y+8 holes at y=35.56 (z 9.4 and 25.4) started at x=-61 (inside the chassis wall beyond the wheel pocket), so no tool direction was clear (rays blocked 1.08 mm3 and 0.26 mm3) - FAIL x2.
- Fix: the four O4.5 mount holes now start at x=-72 outside the stock, so every hole is a straight through hole from the -X face (setup S4, -X side up): y=19.56 holes cut through the 6 mm wall into the pocket, y=35.56 holes cut through the 6 mm wall and the rib. Motor position, pilot and belt centre distance (63.9 mm, 210-3M) are unchanged; belt tension stays the existing +/-0.6 mm hole float (no slots: a rib slot would need a 40 mm long end-mill reach; no safe way). Alternatives rejected: motor back (hits left gearmotor), 225-3M/222-3M belts (centre distance change not allowed), pocket extension (breaks the left front chamfer and guard boss), 45 deg re-clock (worse).
- Side effects: the y=35.56 holes now leave a 0.7 mm sliver groove at the pocket wall (deburr); drill reach about 42.5 mm = 9.4 x D, so use an extended-length O4.5 drill with peck. Service: with the guard on, the -X side is covered, remove guard + wheel first (or ball-end hex key from the top with the lid off).
- hole_check.py method: for every hole in out_files/holes.json, a 0.2 mm thin ray is cast along the axis both ways from inside the hole; a direction passes if it never meets the chassis. Then a O31.75 mm (1.25 in) holder cylinder is advanced from the hole mouth until it is clear of the chassis; a_min must be <= 25.4 mm (1 in). The same ray is run against the guard as an assembled-state check.
- **Result: 30 / 30 holes PASS on the chassis alone** (weapon pilot + 4 mount holes: from -X; 5 gearmotor-R holes and 5 gearmotor-L holes from the outside +X/-X side, a_min 2 mm; 2 drum-shaft arm holes; 4 lid inserts from the top (a_min 15 mm on the centre-brace insert because of the lid frame); O6 corner relief from the top; 8 guard insert bores from the face normals). Worst holder standoff: weapon y=19.56 holes a_min 17.5 mm (pocket mouth); guard front inserts a_min 12.5 mm (the arm corner).
- Assembled state (guard on): the weapon-motor, gearmotor and shaft holes are covered by the guard side panels (guard_hit in the check), as expected; they are machining holes, not service access. The 8 guard insert bores are on 45 deg faces and need a tilted (angle plate / 5th axis) setup, not S1-S4; or drill the 8 bores in one 45 deg setup per face pair (left/right).

## Guard switched to 0.040 in, titanium from SendCutSend (2026-12-13, Cosmo)
- Guard: **0.040 in Ti-6Al-4V Gr5**, laser cut flat by SendCutSend, bent in-house (SCS does not bend Gr5). Lid stays **0.063 in Gr5**, also SendCutSend laser-cut flat. SCS cut tolerance +/-.005 in. Warm-form recommended for the bends.
- Same 8-bolt layout, same 3.5 mm standoff, same chassis. Guard 60.9 g (was 96.1 g). **Total 1253.7 g, margin 107.3 g (7.9%)** under 1361 g.
- Recheck after rebuild: guard interference none (chassis, lid, drum, arms, wheels); wheels 5.9 mm, lid 4.7 mm, drum 24.5 mm, arms 1.22 mm, ground clearance 4.23 mm; boss wall void check 0.0 mm3 on all 8; hole-access check still 30/30 pass. Chassis geometry unchanged (volume identical).
- Titanium source is SendCutSend, price from instant quote on upload, not read. The McMaster titanium sheet line was dropped from stock_prices.csv.

## 2026-12-13 TCS Smart Setup fix (supersedes anything above that mentions bosses, guard inserts, chamfers or the sloped arm)
- **Why:** TimeCamSI (TCS) Smart Setup refused the chassis with PLAN_PROFILE_OVERHANG ("band 1 overhangs the band below it") and dropped the holes and pockets. Root causes found by reading the planner output (kernel 0.2.0): (1) the planner builds each profile band outline from a z slice at the TOP of the band; any side hole whose z range crosses a band plane slots that slice, and an outline loop that is split by the slot loses the island (the O8.05 drum-shaft hole at z 31 split each arm tail, 249 mm2 per arm vanished from the band below), (2) the lid insert bores had flat floors at z 31.5, which created a band plane inside the shaft-hole z range, (3) guard bosses O10 x 3.5 (8 x 13-15 mm2) and the bottom 1 mm chamfers and arm bottom-rear 45 deg chamfers were real overhang bands.
- **Model changes:** no chamfers anywhere; arm = plain vertical rectangle (bottom-rear end square, no sloped top: removes the undercut chamfers and the ~1.2 mm2 sliver); the 8 guard bosses and their insert bores are gone (guard is now through-bolts, see Fasteners); lid insert bores are drilled with a 118 deg drill point (cone bottom) so they no longer add a band plane at z 31.5; the O8.05 drum-shaft hole is KEPT as a through-hole; R_MIN 3.0 -> 3.2 and the corner relief O6 -> O6.35 so every internal corner is at least the 1/4 in tool radius.
- **Pocket-corner knife-edge sliver:** it was the 1 x 6.35 mm step where the 1 mm top chamfer broke into the R6.35 arm filler at the drum-bay front wall (x 42.65..49, y 50, both sides). With the chamfer gone the wall top is a plain flat edge. Close-up renders: see render_corner_L.png / render_corner_R.png.
- **Smart Setup result (VF-4SS, 6061 default, headless; per setup):** suggest OK (stock 8.0 x 6.674 x 2.5 in, grip band-001, flip about X, OP2 required, available setups 1-3, overhang_op1_only=false, no PLAN_PROFILE_OVERHANG). Plan: S1 (+Z) face mill, spot+drill 4x O4.0 lid bores, 4 pockets and the cavity/relief pockets (O4.76, O12.7, O9.525 tools), rough+finish outside profile bands 1-4 with O12.7; OP2 side holes planned as setup 2 (+X: gearmotor O10, shaft O8.1, 4x O3.4) and setup 3 (-X: weapon-motor O12 x2, O4.5 x4, gearmotor O10 + 4x O3.4, shaft O8.1). Post then REFUSES: PLAN_ACCESS_UNSUPPORTED "Planned access '+X' is not supported for setup 2; no NC was posted." (with the +X holes removed, the same code for '-X'). This is a TCS limitation (cam_engine _validate_plan_coverage only allows setup 1 = +Z and setup 2 = -Z; only the narrow OP3 route takes side holes), not a model problem. No NC was posted, so there are no cycle times; the HEM hang did not occur because the refusal comes before NC generation.
- **What is NOT planned by TCS (done as manual / fixture operations):** 45 deg guard holes + nut traps (S5), all side-access holes (S3, S4) until TCS supports side setups.

### Hole table (drill-only, no taps; per Cosmo's DFM rules)
| Feature | Hole | Qty | Method | Label |
|---|---|---|---|---|
| Lid insert bore | O4.0 x 6.5 (118 deg point) | 4 | drill, S1 | insert (JLCMC EMLZ-M3-L5.5, heat-set) |
| Lid clearance | O3.4 (in the Ti lid) | 4 | laser cut | clearance |
| Gearmotor mount | O3.4 through 6 mm wall | 8 | drill, S3/S4 | clearance (M3x10 into the motor) |
| Gearmotor shaft | O10 through 6 mm wall | 2 | drill / end mill, S3/S4 | clearance |
| Weapon-motor mount | O4.5 | 4 | drill from -X, S4 | clearance |
| Weapon-motor pilot | O12 | 1 | end mill, S4 | clearance |
| Drum shaft (arms) | O8.05 | 2 | drill / reamer, S3/S4 | clearance (shaft h7) |
| Guard | O3.4 through along the 45 deg normal | 8 | drill, S5 | clearance (M3 through-bolt + nyloc) |
| Guard nut trap | hex 6.1 AF x 4.5 deep | 8 | 1/8 in or 1/4 in end mill along the axis, S5 | nut trap |
| Drum impactor | O3.3 x 8 | 6 | drill | hand tap M4 |
| Drum pulley | O2.05 x 7 | 4 | drill | hand tap M2.5 |

Setups: chassis 5-6 (S1 top, S2 bottom, S3 +X, S4 -X, S5 left and right 45 deg). Tool set (chassis): 1/2 in, 3/8 in, 1/4 in end mills; 50 mm face mill; spot drill; drills O2.05 (drum), O3.3 (drum), O3.4, O4.0, O4.5, O8.05 / O10 / O12 by drill or end mill. No 1/8 in and no chamfer mill needed. Internal corners: R3.2 minimum shallow, R5 deep (3/8 in), R6.35 at the arm corners; deepest narrow pockets: lid insert bore 6.5 / 4.0 = 1.6 x D, corner relief O6.35 x 35 = 5.5 x D (peck drill or plunge; flagged), cavity 3.5 x D.

### UHMW thread flags
- Lid heat-set inserts (4): moderate, light duty; centre-brace one weakest; fallback = through-bolt + nyloc.
- Guard: now through-bolts + nyloc nuts in hex traps (strong), no thread in UHMW.
- Motor mounts thread into the motors, not the UHMW. Drum M4 / M2.5 are hand-tapped in 7075 (metal, fine).

### Guard hardware (new BOM lines; JLCMC part numbers not picked, prices not read)
8 x M3 nyloc nut (5.5 AF x 4), 8 x M3 small washer (DIN 433, O6 x 0.5), 4 x ISO 7380 M3x20 + 4 x M3x16 (replaces 8 x M3x6), 8 x spacer O6.5 x O3.2 x 3.5 (steel or aluminium, turn from bar). Heat-set inserts 12 -> 4.
- Nut seat note: in the model the nut sits square to the bolt in its trap; the guard-side load path is the clamp of the spacer on the UHMW face and the washer on the trap floor (3.0 mm UHMW at the front, 7.5 mm at the rear).


## 2026-12-13 hand-drilled guard holes (Cosmo: "These will be added by hand. But the motor mount holes will be done with side setups.")
- **Machining chassis = chassis_uhmw.step / beetle_chassis_uhmw.steve: NO guard bolt holes and NO hex nut traps.** The 8 guard through-bolt holes on the 45 deg faces and their nut traps are removed from the machining model; Cosmo drills and cuts them by hand.
- **Fit reference only:** beetle_drum_assembly.step / .steve still show the guard bolts, spacers, washers and nyloc nuts, and use a chassis WITH the hand holes (chassis_uhmw_fit_reference_handholes.step, not for TCS). Do not send the fit-reference file to TCS.
- Weapon-motor mount holes (O12 pilot + 4x O4.5) and the drum shaft holes (O8.05) stay as side-drilled holes, unchanged.

### Hand-drill / hand-fit layout (chassis coordinates, mm; origin at body centre, +Y = drum/front, z from the bottom)
| Hole | Side | z | Entry point on the 45 deg face (x, y) | Drill direction (inward) | Drill | Path to exit |
|---|---|---|---|---|---|---|
| rear | R | 11.5 | (58.54, -46.46) | (-0.707, +0.707) | O3.4 | 13.5 (exits into the cavity, x=49 wall) |
| rear | R | 24.0 | (58.54, -46.46) | (-0.707, +0.707) | O3.4 | 13.5 |
| rear | L | 11.5 | (-58.54, -46.46) | (+0.707, +0.707) | O3.4 | 13.5 |
| rear | L | 24.0 | (-58.54, -46.46) | (+0.707, +0.707) | O3.4 | 13.5 |
| front | R | 17.4 | (66.75, 38.25) | (-0.707, -0.707) | O3.4 | 6.0 (exits into the wheel-pocket ceiling, y=34) |
| front | R | 33.0 | (66.75, 38.25) | (-0.707, -0.707) | O3.4 | 6.0 |
| front | L | 17.4 | (-66.75, 38.25) | (+0.707, -0.707) | O3.4 | 6.0 |
| front | L | 33.0 | (-66.75, 38.25) | (+0.707, -0.707) | O3.4 | 6.0 |

Along the 45 deg face the holes sit at s = 5.0 (rear) and s = 4.6 (front) from the face's inner end (G_SREAR / G_SFRONT in beetle.py); the guard flat-pattern holes follow the same positions (guard DXF unchanged).

Nut traps (cut by hand from the exit side, along the bolt axis, floor square to the bolt):
- Size: hexagon **6.1 mm across flats** (nut 5.5 AF; 6.1 gives clearance).
- Rear traps: cut from the cavity side (x = +-49 wall), **7.5 mm deep** along the axis; the trap floor is 6.0 mm in from the cavity-side exit face, i.e. 7.5 mm from the outside face point.
- Front traps: cut from the wheel-pocket ceiling (y = 34), **4.5 mm deep** along the axis; the trap floor is 3.0 mm from the outside face point (3.0 mm UHMW under the washer).
- Stack in the trap: DIN 433 small washer (O6 x 0.5) on the floor, then M3 nyloc nut (5.5 AF x 4).
- Loose spacer O6.5 x 3.5 between guard and chassis face; screws ISO 7380 M3x20 (rear) and M3x16 (front).

Sharp internal vertical corners fixed (R3.2, 1/4 in end mill): belt-notch back-left corner at the left arm / front wall (-49, 43), z 6.5..38 (an R3.2 quarter-round was added because the notch back wall is only 2 mm wide there, where the wheel-pocket R5 corner cuts it); rib / front-wall corner (-34.5, 44) below the notch floor z 3.2..6.5; receiver-rail / right cavity wall corners (49, -34) and (49, -15), z 3.2..7.2. A scan of all vertical edges found no other sharp concave corners (the two 135 deg edges at (+-61, 44) are convex outer corners).
