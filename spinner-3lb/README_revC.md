# 3 lb Titanium-Blade Horizontal Bar Spinner — Rev C (Fabrication Release)

## Overview
Rev C is a ground-up redesign around a **25 mm class needle roller bearing** (`JLCMC J-BCWE-K25X29X13`) inside a **round CNC-milled UHMW-PE billet chassis** protected by a **3D-printed 95A TPU skirt** glued and mechanically pinned with **8x 1/8 in Grade 2 titanium dowel pins**.

- **Overall Diameter (UHMW chassis):** **198.0 mm (7.795 in)**
- **Overall Diameter (with 3 mm TPU skirt):** **204.0 mm (8.031 in)**
- **Blade Swing Diameter:** **254.0 mm (10.00 in)** — gives **25.0 mm (0.98 in)** blade reach past the TPU skirt per side
- **Chassis + Lid Height:** **41.275 mm (1.625 in)** (38.1 mm chassis + 3.175 mm lid)
- **Overall Height (bottom of wheels to top of weapon shaft/nut):** **88.5 mm (3.48 in)** (from Z=0 chassis floor to nut top: 86.5 mm / 3.40 in; wheels extend 2.032 mm below chassis floor)
- **Ground Clearance:** **2.032 mm (0.080 in)** (upgraded from 0.0625 in in Rev B)
- **Total Weight:** **1,357.9 g** of the **1,361.0 g (3.00 lb)** limit (**3.1 g margin** with 40% gyroid 95A TPU skirt; if printed 100% solid TPU, skirt adds +24.0 g -> 1,381.9 g, easily offset by 3/32 in PC/UHMW lid -15 g + floor pocket lightening -12 g)
- **Clash Check (All Components + Routed Wires):** **0 clashes** (`CLASHES: {}`, `WIRE CLASHES: []`)

---

## Material Stock to Purchase (With Machining Allowance)
| Part | Finished Size | Minimum Raw Stock to Buy | Notes |
|---|---|---|---|
| **UHMW-PE Chassis** | Ø 198.0 mm (7.795 in) × 38.1 mm (1.500 in) H | **Ø 8.00 in × 1.625–1.75 in round bar** (or **8.00 × 8.00 × 1.625–1.75 in plate**) | Gives ≥ 0.10 in radial cleanup and 0.125–0.250 in Z facing/workholding allowance |
| **UHMW-PE Lid** | Ø 198.0 mm (7.795 in) × 3.175 mm (0.125 in) T | **8.00 × 8.00 × 0.125 in sheet** (use 0.1875 in if facing) | Drilled holes + cutouts only |
| **95A TPU Skirt** | Ø 204.0 mm OD × Ø 198.0 mm ID × 31.0 mm H | **~50 g 95A TPU filament** (≥ 210 × 210 mm print bed) | Print 40% gyroid infill, 3–4 walls; glue to UHMW + pin with 8x 1/8×3/8 in Ti pins |
| **Ti-6Al-4V Blade** | 254.0 × 38.0 × 4.75 mm (10.0 × 1.50 × 0.187 in) | **10.25 × 2.00 × 0.1875 in Gr 5 Ti** (or waterjet via SendCutSend) | DXF included: `blade_ti64_0p187in_revC.dxf` |
| **Hardened Hub + Sleeve** | Hub Ø 33 × 18 mm; Sleeve Ø 25 × 13 mm | **Ø 1.50 in × 2 in 4140/52100** (HRC 58–62) + **Ø 1.0 in × 1 in 7075-T6** | K25X29X13 requires HRC 58–64 raceways (25g6 inner / 29G6 outer) |

---

## Bearing Selection (Bearing-First Design)
- **Primary Radial Bearing:** **JLCMC `J-BCWE-K25X29X13`** (INA K25X29X13 needle roller & cage assembly, **25 × 29 × 13 mm**, 11.4 g)
  - **Vendor Link:** https://jlcmc.com/product/J-BCWE-K25X29X13
  - **Price:** **$2.18** each (**IN STOCK** as of 2026-12-17)
  - **Load Ratings:** `Cr = 11.3 kN` dynamic, `C0r = 18.4 kN` static
  - **Limiting Speed:** **`nG = 18,100 rpm`**
  - **RPM Margin:**
    - At **1300kv** on 4S loaded (14.8 V × 85% = **16,354 rpm**): **1.11× margin** (18,100 / 16,354). *Note:* Free-spinning unloaded 1300kv on fresh 4S (16.8 V) can briefly reach ~21,800 rpm — if running unloaded full-throttle bench spins at 1300kv, consider dropping to **JLCMC `BCWE-K20X24X13`** ($1.18, 20×24×13 mm, **`nG = 21,300 rpm`**, in stock) or using the **800kv** stator (~10,060 rpm loaded, **1.80× margin**).
- **Thrust Bearings:** **2× JLCMC `BCWD-0821`** (AXK0821, 8 × 21 × 2 mm, **$0.35 each**, IN STOCK, `nG = 17,800 rpm`, `Ca = 7.8 kN`) + **4× AS0821** race washers (8 × 21 × 1 mm).

---

## Key Rev C Fixes & Packaging Verification
- **GNB 4S 650 mAh Battery (63 × 21 × 30 mm):** Dedicated front bay with **2.0 mm** clearance to front gearmotors, **3.9 mm** headroom to lid, and **10.38 mm** clearance to front curved wall.
- **Vortex 80A Weapon ESC (36.2 × 24.3 × 9 mm):** Dedicated rear-left bay (**10 mm** clear of rear gearmotors).
- **Countersunk Gearmotor Screws:** 16× M3 flat-head countersunk screws sit flush on the wheel-well face of the structural webs (**1.5 mm** clearance to wheels).
- **Milled Weapon Wire Floor Channel:** 6.6 mm wide × 3.0 mm deep channel milled under the 2812 boss routes all 3 weapon phase wires cleanly to the Vortex ESC with zero contact to the spinning rotor or chassis.
- **Wheel Hub Screws:** > 11 mm clearance from gold clamp hubs to curved outer wall.
- **DFM Rules Preserved:** 1/4 in min end mill; inside pocket radii `R12 = 0.260 in`, `R38 = 0.195 in`, `R14 = 0.130 in`; drilled holes only (zero tapped UHMW holes; 6× M3 brass heat-set inserts in outer wall for lid).

---

## Live Stock Check & Assumed Dimensions (VERIFY BEFORE CUTTING METAL)
### Vendor Stock (Checked 2026-12-17)
- **IN STOCK:** JLCMC `J-BCWE-K25X29X13` ($2.18), JLCMC `BCWD-0821` ($0.35), Repeat Compact 1806 Mk2 ($50), Repeat AM32 Dual Drive ESC ($45), Repeat Vortex 80A ($35), Repeat FingerTech Switch ($9), Repeat Rubber Flex Wheels 1.75 in ($6.50/pair), Repeat Gold Clamp Hub 6 mm ($10/2-pack), Repeat 2812 Hubmotor **800kv** ($75) & **1800kv** ($75) & **1300kv replacement stator** ($30).
- **OUT OF STOCK:** Repeat 2812 Hubmotor **1300kv complete unit** (verify restock, buy 800kv unit + $30 1300kv stator, or run 800kv).
- **Login Required for Price:** McMaster-Carr `97395A863` (1/8 × 3/8 in Gr 2 Ti dowel pins; backup: MSC Industrial 1/8 in Ti rod cut to 3/8 in).

### Assumed / Unverified Dimensions (Measure Physical Parts Before Final CNC Program!)
1. **Repeat 2812 Hubmotor mounting pattern:** Modeled as 4× M4 on **18.5 mm square** (26.16 mm bolt circle), Ø 2.28 in × 1.375 in tall. Verify exact base bolt pattern, stator wire exit angle, and rotor skirt clearance on physical unit.
2. **Repeat Compact 1806 Mk2 gearmotor:** Modeled as Ø 22 mm × 42 mm body, 4× M3 on **18 mm square**, 6 mm shaft protruding 14.5 mm. Verify exact faceplate bolt pattern and shaft shoulder length.
3. **Repeat Gold Clamp Hub (6 mm) & 1.75 in Flex Wheel:** Modeled as Ø 44.45 mm × 10.16 mm wheel, Ø 16 mm × 8 mm hub. Verify exact hub screw head protrusion and wheel offset on shaft.
4. **Vortex 80A ESC, AM32 Dual Drive ESC, Flysky FS2A RX:** Modeled from published envelope dims (36.2×24.3×9 mm; 28×20×5 mm; 25×11×5 mm) without solder-joint/heatshrink bulges; bays have extra clearance, but check physical wire exit bend radii.
5. **GNB 4S 650 mAh LiPo:** Modeled as 63 × 21 × 30 mm (standing on 21 mm edge). LiPo puff/wrap tolerance varies ±1.5 mm; bay allows 67 × 23 × 33.9 mm.
6. **Hardened bearing races:** K25X29X13 has no inner or outer rings — the 25 mm post sleeve OD and 29 mm hub bore MUST be hardened (HRC 58–64) and ground to g6/G6 tolerances.

---

## Files in This Folder
- `chassis_uhmw_revC.step` — Round 198 mm UHMW chassis
- `lid_uhmw_revC.step` — Round 198 mm × 1/8 in UHMW lid
- `skirt_tpu_revC.step` — 204 mm OD 95A TPU skirt (for 3D printing)
- `blade_ti64_0p187in_revC.step` & `blade_ti64_0p187in_revC.dxf` — 10 in Ti-6Al-4V bar blade
- `blade_hub_hardened_steel_revC.step` — Flanged hardened steel hub (29 mm outer race bore)
- `bearing_post_sleeve_25mm_revC.step` & `bearing_post_core_7075_revC.step` — Fixed 25 mm bearing post
- `wheel_1p75in_tpu_fallback_revC.step` — 1.75 in TPU wheel fallback
- `spinner_3lb_assembly_revC.step` — Full assembly STEP
- `render_assembly_iso_revC.png` & `render_chassis_interior_revC.png` — VTK renders
- `bom_revC.csv` — Full BOM with part numbers, pricing, mass, and live stock status
- `spinner_revC.py` — Parametric CadQuery generator + clash checker
