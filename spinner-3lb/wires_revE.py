import cadquery as cq, math
from cadquery import Vector
exec(open('spinner_revE.py').read().split('# ---------------- CLASH CHECK')[0])

def tube(pts, r):
    vs = []
    for p in pts:
        v = Vector(*p)
        if not vs or (v - vs[-1]).Length > 1e-3: vs.append(v)
    parts = [cq.Solid.makeCylinder(r, (b-a).Length, a, (b-a).normalized()) for a,b in zip(vs,vs[1:])]
    parts += [cq.Solid.makeSphere(r, v, angleDegrees1=-90, angleDegrees2=90) for v in vs[1:-1]]
    s = parts[0]
    if len(parts) > 1: s = s.fuse(*parts[1:]).clean()
    return cq.Workplane(obj=s)

WR = {}
def wire(name, pts, r, mat, label): WR[name] = dict(s=tube(pts, r), mat=mat, label=label)
PH = ['yel','org','grn']

# --- Power harness (16 AWG silicone, modeled r 1.25) ---
# XT30 pair sits beside the +X end of the GNB 1100 pack. + lead leaves the XT30 rearward; - lead leaves it forward,
# crosses the front bay ahead of the battery and comes back down the -X side -> UNDER the front drive motors (motor underside Z 9.19, floor 4.2)
# -> over the bracing rib at mid-side -> UNDER the rear drive motors -> rear bay -> up to the FingerTech switch terminals.
wire('w_batt_pos', [(37.0,61.5,21.0),(38.3,60.0,12.0),(38.5,56.0,7.0),(38.5,54,6.5),(38.5,42,6.5),(38.5,22,6.5),
                    (38.5,13,8.0),(38.5,7,19.3),(38.5,0,19.3),(38.5,-7,19.3),(38.5,-13,8.0),(38.5,-22,6.5),(38.5,-42,6.5),(38.5,-54,6.5),
                    (38,-62,7.0),(35,-72,8.0),(32,-80,11),(29,-85.5,18),(22,-87.5,26),(14,-87.3,31),(10,-87.6,33.8)], 1.25, 'red', 'Battery + (16 AWG): XT30 -> under drive motors -> FingerTech switch')
wire('w_batt_neg', [(37.0,78.3,24.0),(33.0,82.0,25.0),(24,85.3,26),(10,86.8,27),(-5,86.8,27),(-20,85.8,27),(-31.0,82.8,27.0),(-36.0,77.0,24.0),(-38.3,70.0,15.0),(-38.5,62.0,7.0),(-38.5,54,6.5),(-38.5,42,6.5),(-38.5,22,6.5),
                    (-38.5,13,8.0),(-38.5,7,19.3),(-38.5,0,19.3),(-38.5,-7,19.3),(-38.5,-13,8.0),(-38.5,-22,6.5),(-38.5,-42,6.5),(-38.5,-54,6.5),
                    (-40,-62,7.0),(-41,-72,9.0),(-36,-84,13),(-24,-88,24),(-12,-87.5,31),(-10,-87.6,33.8)], 1.25, 'black', 'Battery - (16 AWG): XT30 -> under drive motors -> FingerTech switch')
# switch -> Vortex 80A (weapon) and Dominion (drive) power, along the rear wall
wire('w_sw_vtx_p', [(-10,-78.5,33.8),(-16,-73,30.5),(-24,-67.5,29.9)], 1.2, 'red', 'Switch -> Vortex 80A +')
wire('w_sw_vtx_n', [(-10,-77.5,33.8),(-20,-72,30.5),(-30,-67.5,29.9)], 1.2, 'black', 'Switch -> Vortex 80A -')
wire('w_bus_dom_p', [(10,-78.5,32.4),(17,-82,28),(21,-86.5,14),(21,-86.3,7.0)], 1.0, 'red', 'Switch -> Dominion BAT+ (16 AWG)')
wire('w_bus_dom_n', [(10,-77.5,33.8),(14,-84,28),(17.5,-87,14),(18,-86.3,7.0)], 1.0, 'black', 'Switch -> Dominion BAT- (16 AWG)')

# --- Weapon phases: 2812 wire slot -> channel in the boss top -> down the back of the boss -> UNDER the rear-left drive motor -> Vortex ---
for i, k in enumerate((-1, 0, 1)):           # three 2.4 mm leads side by side, scaled from Repeat's photos
    wire('w_wphase%d'%i, [(2.6*k,-9.3,27.4),(2.6*k,-25.4,27.4),(2.6*k,-28.1,25.0),(2.6*k,-28.2,11.5),(-4+1.9*k,-33.5-1.8*k,6.4),(-12+1.9*k,-42-1.8*k,6.0),
                          (-20+2.0*k,-51.5-1.6*k,6.0),(-22+2.3*k,-57.5-0.8*k,10.0),(-22+2.6*k,-62.3,10.5)], 1.2, PH[i], '2812 weapon phase %d (boss channel, down the boss, then under rear-left drive motor)'%(i+1))

# --- Brushed drive motor leads (2 per motor, 20 AWG) -> Dominion motor pads ---
for sx in (-1, 1):
    for sy in (-1, 1):
        for k, col in enumerate(('red','black')):
            o = 1.0 if k == 0 else -1.0
            if sy < 0 and sx > 0:     # rear right motor: rear cap -> back to Dominion front pads
                pts = [(3.1, -54.0, 19.0+2.0*o), (4.0, -57, 13.0+1.5*k), (8.0+2.5*k, -61, 8.0), (9.0+2.5*k, -65.3, 7.0)]
            elif sy < 0:              # rear left motor: rear cap -> across center gap -> Dominion
                pts = [(-2.2, -42+2.5*o, 20.2), (-1.5, -50, 15.0), (1.0+2.5*k, -57, 8.0), (4.0+2.5*k, -65.3, 7.0)]
            else:                     # front motors: rear cap -> down beside boss -> under same-side rear motor -> Dominion
                x0 = sx*3.1
                pts = [(sx*2.2, 42+2.5*o, 20.2), (sx*2.0, 33, 9.0), (sx*12, 27.5, 6.4), (sx*25, 26.5, 6.4),
                       (sx*(32.5+2.2*k), 18, 6.4), (sx*(32.5+2.2*k), 10, 12.0), (sx*(32.5+2.2*k), 6, 18.1), (sx*(32.5+2.2*k), 0, 18.3), (sx*(32.5+2.2*k), -6, 18.1), (sx*(32.5+2.2*k), -10, 12.0), (sx*(32.5+2.2*k), -18, 6.4),
                       (sx*(30+2.2*k), -30, 6.4), (sx*(28+2.2*k), -42, 6.4), (sx*(26+2.2*k), -54, 6.4)]
                if sx > 0:
                    pts += [(23+1.5*k, -61, 6.8), (21+1.5*k, -65.3, 7.0)]
                else:
                    pts += [(-14, -59, 6.8), (2.0+2.5*k, -62, 7.6), (13.0+2.0*k, -65.3, 7.0)]
            wire('w_drv_%d%d%d'%(sx>0, sy>0, k), pts, 0.8, col, 'Compact Brushed drive motor lead (%s)'%('+' if k==0 else '-'))

# --- FS2A receiver signal leads (flat 3-wire servo leads, modeled r 0.9) ---
wire('w_sig_vtx', [(0.1,-81.4,12.0),(-3,-86,14),(-7,-88,20),(-10,-85,27),(-12,-76,29.9)], 0.9, 'white', 'FS2A -> Vortex 80A signal lead')
wire('w_sig_domA', [(20,-82.3,13.4),(20,-84.5,11.0),(14,-86.0,7.0)], 0.9, 'white', 'FS2A -> Dominion ch A signal lead')
wire('w_sig_domB', [(17,-82.3,13.4),(17,-85.0,11.0),(12,-86.0,7.0)], 0.9, 'white', 'FS2A -> Dominion ch B signal lead')

# --- ONE clash check: wires vs every solid part, and clearances ---
parts = [("chassis",ch),("lid",lid),("skirt",skirt),("rotor",rotor),("base",base),("batt",batt),("xt30",xt30),("vortex",vortex),
         ("dominion",dominion),("rx",rx),("sw",sw),("blade",blade_pl),("plate",plate),("bolt",bolt)] + \
        [("gm%d"%i,g) for i,g in enumerate(gms)] + [("wh%d"%i,w) for i,w in enumerate(whs)] + [("whub%d"%i,u) for i,u in enumerate(whubs)] + \
        [("gsh%d"%i,u) for i,u in enumerate(gshs)] + [("dmm%d"%i,u) for i,u in enumerate(dm_mounts)]
wbad = []; wnear = []
for k, v in WR.items():
    ws = v['s'].val(); wb = ws.BoundingBox()
    for nm, s in parts:
        sb = s.val().BoundingBox()
        if wb.xmax<sb.xmin-1 or sb.xmax<wb.xmin-1 or wb.ymax<sb.ymin-1 or sb.ymax<wb.ymin-1 or wb.zmax<sb.zmin-1 or sb.zmax<wb.zmin-1: continue
        vol = ws.intersect(s.val()).Volume()
        if vol > 0.3: wbad.append((k, nm, round(vol,1))); continue
        # endpoint contact is intended at terminals; report near misses only for moving parts
        if nm in ("rotor","blade") or nm.startswith("wh"):
            d = ws.distance(s.val())
            if d < 1.0: wnear.append((k, nm, round(d,2)))
print("WIRE CLASHES:", wbad)
print("WIRE <1mm to moving parts (rotor/blade/wheels):", wnear)

for k, nm, v in wbad:
    s = dict(parts)[nm].val()
    c = WR[k]['s'].val().intersect(s).Center()
    print("  where", k, nm, "at (%.1f, %.1f, %.1f)"%(c.x, c.y, c.z))
