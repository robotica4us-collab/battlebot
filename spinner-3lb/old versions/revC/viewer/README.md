# Spinner rev B viewer model (components, wires, exploded view)

Viewer data for the Page "3 lb spinner, rev B: components and wiring", built on rev B with the wheel-slot sliver fix (c4991da).
The chassis, lid, blade and hub come straight from ../out (c4991da). The chassis is not changed.

- spinner_revB_viewer_model.json: per-part meshes (zlib + base64: uint32 nv, nt; int16 xyz * 100; uint16 indices), with material, group (toggle) and explode offset.
- parts.py, wires.py, routes.py, export.py: build scripts (CadQuery). Run export.py in this folder with the cadquery venv to rebuild the JSON.
- viewer_source.js: the WebGL viewer used on the Page.
- check_*.png: standalone phone-size (420 px) check renders.

## Component dimensions used (mm)
| Part | Size | Source |
|---|---|---|
| Repeat 2812 hubmotor | 2.28 in (57.9) dia x 1.375 in (34.9), M4 x 18.5 mm square | Repeat product page (rev B model) |
| Repeat Compact 1806 Mk2 | dia 22 x length 40 | dia from reseller title "22mm"; length ESTIMATED (prior envelope) |
| AM32 dual drive ESC | 28 x 20 x 5 | Repeat product page |
| Vortex 80A weapon ESC | 36.2 x 24.3, 9 thick with heatsink | Repeat product page |
| FingerTech mini switch | 12.7 x 12.7 x 6.35, terminals 3.5 x 1 x 6.35 | Repeat product page |
| GNB 4S 650 LiPo | 63 x 30 x 21 | Rotor Village listing (beetle BOM) |
| Flysky FS2A | 25 x 11, height 5 | Cosmo spec; height ESTIMATED |
| Wheels | 44.45 dia x 10.2 | Repeat product page |
| Gold clamp hub | OD ~14 x 3 thick | ESTIMATED |
| XT30 | 14 x 7 x 8 | ESTIMATED |
| M5 blade bolt head | dia 8.5 x 5 | ESTIMATED |

## Placement / fit notes
- Vortex moved: the rev B placeholder spot (x -24..-15, beside the left rear gearmotor) is inside a real 22 mm gearmotor body. It now stands on edge along the rear wall, x -59..-22.8, y -75.7..-66.7.
- AM32s stand on edge in the rear centre channel, x -12..-7 and 7..12.
- Switch mounted under the lid, centred on the lid switch hole (0, -66).
- Battery top 37.94 vs lid underside 38.1: 0.16 mm gap, very tight.
- Gap between web outer face and wheel inner face is 1.5 mm; an M3 button head is 1.65 mm. Modelled heads at 1.5 mm.
- Gap under the 2812 rotor overhang above the pad is 1.5 mm, so the 3 weapon phase wires are modelled 1.4 mm dia there.
- Gold clamp hubs sit outboard of the wheels; only ~0.15 mm to the outer wall inner face, so hub screws are modelled as low heads.

## Viewer update (bottom visibility)
- Orbit elevation is no longer clamped to +/-1.5 rad; it goes to +/-(pi - 0.02), so the camera can pass straight under the bot. The camera up vector flips past the poles so the view stays upright.
- The opaque ground shadow plane at z = -2.0 was removed; it blocked the view from underneath.
- Added underside fill light (faces pointing down) and a camera headlight so the bottom is lit.
- check_underside.png: phone-size view straight from below.
- Battery: not moved. See audit: the 4S 650 battery in the front bay overlaps both front 1806 gearmotors.
