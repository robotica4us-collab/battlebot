# 3 lb spinner (beetleweight) - DFM concept, design only (no G-code posted)

Horizontal bar spinner. The Repeat 2812 hub motor sits in the centre of a one-piece UHMW tub and is the blade hub; a 10 in Gr5 Ti bar bolts to the top of the rotor and spins above the lid. Four Repeat 1806 Mk2 gearmotors, one per wheel, bolt through 1/4 in webs in four open corner notches. 1.75 in molded rubber wheels; chassis bottom sits 0.0625 in (1.59 mm) off the floor.

## Assumptions
- Weapon: horizontal bar spinner, motor = hub (Repeat 2812 hub motor, built for this). Blade sits on the rotor top 46.0 mm above the chassis bottom: 4.75 mm over the lid and 3.2 mm over the wheel tops.
- Hub motor shaft: Repeat 5/16 in Ti shaft is held only from the floor (cantilevered, no top strap, so nothing blocks the blade). Repeat's design normally clamps the shaft top and bottom. **Biggest open risk**; see Open choices.
- Hub motor mount pattern assumed 4x M4 on an 18.5 mm square; blade bolts assumed 2x M5 at 40 mm spacing along the blade axis (Repeat says the teeth should line up with the 2 top screws). Confirm both from Repeat's GrabCAD model before ordering the blade.
- Gearmotor: 24 dia x 40 mm envelope, 4x M3 on an 18 mm square, O10 boss hole (same as the beetle).
- Electronics: battery stood on edge left of the motor; Vortex + 2 AM32 duals stood on edge on the right; receiver between the front motors; switch under the O6.35 lid hole. All checked for zero interference with the chassis, lid, blade and spinning rotor.
- Densities: UHMW 0.94, Ti-6Al-4V 4.43 g/cc. Bought-part weights are vendor specs.

## Size
Chassis 6.0 x 5.75 x 1.5 in (152.4 x 146 x 38.1 mm), 1/4 in walls, 5/16 in floor, one pocket 1.1875 in deep, 1.5 in hub-motor seat pad. Lid 1/8 in UHMW. Blade 254 x 38 x 4.75 mm Gr5 Ti (0.187 in, SendCutSend).

## Weight and cost
1105.4 g vs 1361 g limit: **255.6 g margin**. Chassis 243.0, lid 47.1, blade 185.8 (CAD). See bom.csv.
Cost about $468 for the bought parts, plus UHMW stock (McMaster, price needs a browser read) and the SCS blade (instant quote on upload, not read). Nothing ordered.

## Weapon (blade only, J = 9.75e-4 kg m^2, tip radius 127 mm, 4S 14.8 V, about 85% of no-load rpm)
- 800kv (in stock): about 10,060 rpm, 134 m/s tip, about 540 J
- 1300kv (out of stock 2026-12-16): about 16,350 rpm, 217 m/s, about 1,430 J
- 1800kv: about 22,640 rpm, 301 m/s, about 2,740 J (Repeat warns against excessive tip speed; not recommended on this 10 in bar)

## DFM (one line per part)
- Chassis (UHMW): 1/2 in EM (1-1/4 in LOC) for pocket, pad and profile + drills (3.4, 4.0, 4.5, 5.5, 5/16, 10 mm) + 90 deg countersink; smallest inside radius 0.260 in (R6.604) everywhere; narrowest passage 16 mm (>= 1/2 in tool + 3.3 mm); no islands except the 1.5 in pad, no thin arms; 4 setups: OP1 top (face, pocket, pad, profile 1.20 in deep, all vertical holes), OP2 bottom (finish profile 0.30 in, 5 countersinks), OP3/OP4 left/right sides (drill motor webs, O10 + 4x O3.4 per wheel; one setup on a 4th axis).
- Lid (1/8 UHMW): 1/4 in EM profile and O64 bore + drills 3.4 / 1/4 in; smallest inside radius 0.260 in; 1 setup.
- Blade (Ti Gr5 0.187): laser cut by SendCutSend, no in-house machining; no inside corners (convex outline); 0 setups.
- Wheels: bought molded rubber; TPU fallback is a print (no machining).
- No tapped holes anywhere: M3 heat-set inserts in the wall tops, motor screws into the bought motors' own threads.

## Open choices for Cosmo
1. Weapon kv: 800kv (in stock, 134 m/s) or wait for 1300kv (217 m/s, "extremely fast"). 1800kv is too fast for a 10 in bar on 4S.
2. Shaft support: keep the cantilevered shaft (simplest, blade fully open) or add a Ti top hoop / move to a front-mounted hub between two rails (proven, but a different bot).
3. Blade: 10 in x 0.187 in, 186 g. With 256 g spare it could go 0.250 in (about 248 g) or longer.
4. Drive: 4 brushless gearmotors + 2 dual ESCs costs $290; that is the main cost line.

## Files
spinner.py (CadQuery model, exports, interference + mass check), render3d.py (VTK renders, same method as rev4/render3d.py), dfm_check.py (radius listing), bom.csv, out/*.step, out/blade_ti64_0p187in.dxf (SCS upload), out/render_*.png. Run with /workspace/challenge-block/cadvenv/bin/python.
