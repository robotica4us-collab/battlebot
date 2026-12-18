import cadquery as cq, math, json, os
os.makedirs('outd', exist_ok=True)
IN = 25.4

# Round chassis outer dimensions
D_OUT = 198.0; R_OUT = D_OUT / 2.0        # 198.0 mm (7.795 in) UHMW OD
WALL = 6.35; R_IN = R_OUT - WALL          # 92.65 mm inner wall radius
H = 38.1; FLOOR = 4.2                     # 1.50 in stock, 4.2 mm (0.165 in) floor -> 33.9 mm internal height
LID_T = 0.040 * IN                        # 2-piece lid: two mirrored 0.040 in (1.016 mm) Ti halves split along Y=0
SKIRT_T = 3.0; SKIRT_Z0 = 4.0; SKIRT_H = 31.0  # TPU skirt OD 204.0 mm (8.03 in), 31 mm tall (Z=4..35)
PIN_D = 0.125 * IN; PIN_L = 0.375 * IN; PIN_Z = 19.5   # 1/8 x 3/8 in Grade 2 Ti pins (8x)
R12 = 0.260 * IN; R38 = 0.195 * IN; R14 = 0.130 * IN

# Ground clearance 0.08 in (2.032 mm)
WHEEL_D, WHEEL_T = 44.45, 10.2
CLR = 0.080 * IN                          # 2.032 mm
ZW = WHEEL_D / 2.0 - CLR                  # 20.193 mm
YW = 42.0
XWI = 45.0; XWO = XWI + WALL              # motor web inner 45.0, outer 51.35
YWI = 18.5                                # wheel well inner Y boundary

# Weapon boss + 2812 + blade + large needle bearing (JLCMC J-BCWE-K25X29X13: 25 x 29 x 13 mm)
PAD_R = 25.4; PAD_TOP = 11.1
MOT_Z0 = PAD_TOP; MOT_L = 1.375 * IN; MOT_R = 2.28 * IN / 2.0
BLADE_T = 0.187 * IN; BLADE_L = 254.0; BLADE_W = 38.0
ZB = MOT_Z0 + MOT_L                       # 46.025 mm

def Bx(x0,y0,z0,dx,dy,dz): return cq.Workplane().box(dx,dy,dz,centered=False).translate((x0,y0,z0))
def C(r,z0,h,x=0.0,y=0.0): return cq.Workplane().circle(r).extrude(h).translate((x,y,z0))
def ring(ro,ri,z0,h): return C(ro,z0,h).cut(C(ri,z0-1,h+2))
def cylx(r,x0,l,y,z): return cq.Workplane("YZ").circle(r).extrude(l).translate((x0,y,z))
def rbox(x0,y0,z0,dx,dy,dz,r=0.8):
    b = Bx(x0,y0,z0,dx,dy,dz)
    try: b = b.edges("|Z").fillet(r)
    except Exception: pass
    return b

# ---------------- CHASSIS ----------------
ch = C(R_OUT, 0, H)
P = C(R_IN, FLOOR, H)
for sx in (-1, 1):
    x0 = XWI if sx > 0 else -XWO
    P = P.cut(Bx(x0, -R_OUT, FLOOR - 1, WALL, 2 * R_OUT, H + 2))
    for sy in (-1, 1):
        xw0 = XWO - 1 if sx > 0 else -R_OUT
        yw0 = YWI - WALL if sy > 0 else -YWI
        P = P.cut(Bx(xw0, yw0, FLOOR - 1, R_OUT - XWO + 1, WALL, H + 2))
P = P.cut(C(PAD_R, FLOOR, PAD_TOP - FLOOR))
ch = ch.cut(P)

# Through-floor wheel slots lined up cleanly with web outer face (XWO), well inner Y (YWI), and circular wall (R_IN)
for sx in (-1, 1):
    for sy in (-1, 1):
        x0 = XWO if sx > 0 else -R_OUT
        y0 = YWI if sy > 0 else -R_OUT
        slot = Bx(x0, y0, -1, R_OUT - XWO, R_OUT - YWI, H + 2).intersect(C(R_IN, -2, H + 4))
        ch = ch.cut(slot)

# Through-floor lightening slots in the two unused center side pockets (|X| in [58, 86], |Y| <= 5.5, 3/8" EM ends)
for sx in (-1, 1):
    lx0 = 58.0 if sx > 0 else -86.0
    ls = Bx(lx0, -5.5, -1, 28.0, 11.0, FLOOR + 2)
    try: ls = ls.edges("|Z").fillet(R38)
    except Exception: pass
    ch = ch.cut(ls)

# Bracing ribs along X from weapon boss to motor webs (|X| = XWI)
RIB_W = 8.0; RIB_TOP = FLOOR + 12.0
# Ribs dropped (K.I.S.S., 2026-12-17 10:58 PM CT): after the rib gap cut, each rib was only a 7.5 mm stub
# island; the narrow slot between stub and center boss forced TCS to a 3/32 tool whose pocket link refused.
DROP_RIBS = True
if not DROP_RIBS:
    for sx in (-1, 1):
        x0 = MOT_R + 0.5 if sx > 0 else -XWI
        ch = ch.union(Bx(x0, -RIB_W / 2.0, FLOOR, XWI - (MOT_R + 0.5), RIB_W, RIB_TOP - FLOOR))

# Weapon phase wire floor channel: 6.6 mm wide (1/4" EM), 3.0 mm deep into boss pad (Z=8.1..11.1), running to -Y bay
chan = Bx(-3.3, -32.0, PAD_TOP - 3.0, 6.6, 20.0, 4.0)
try: chan = chan.edges("|Z").fillet(3.29)
except Exception: pass
ch = ch.cut(chan)

# Round concave vertical corners (DFM: R38 on well/web/pocket corners, R14 on rib roots)
cc = []
for sx in (-1, 1):
    for sy in (-1, 1):
        cc += [((sx*XWO, sy*YWI, 4), R38), ((sx*XWO, sy*YWI, 22), R38)]
        yc = math.sqrt(R_IN**2 - XWO**2)
        cc += [((sx*XWO, sy*yc, 4), R38), ((sx*XWO, sy*yc, 22), R38)]
        yci = math.sqrt(R_IN**2 - XWI**2)
        cc += [((sx*XWI, sy*yci, 22), R38)]
        cc += [((sx*XWO, sy*(YWI - WALL), 22), R38)]
        yp = math.sqrt(R_IN**2 - (YWI - WALL)**2)
        cc += [((sx*yp, sy*(YWI - WALL), 22), R38)]
for sx in (-1, 1):
    for y in (-4.0, 4.0):
        cc.append(((sx*XWI, y, 14), R14))
# Corner fix (Cosmo "Go" 2026-12-17 10:00 PM CT): the 8 failed attempts below were duplicate targets
# (same edge listed at z=4 and z=22), so those corners were already filleted. The real sharp interior
# corners were the 4 rib inner ends (+/-29.456, +/-4) and the 2 channel/boss junctions (+/-3.3, -25.185).
xr_in = MOT_R + 0.5
extra = [] if DROP_RIBS else [((sx * xr_in, sy * 4.0, 10.2), R14) for sx in (-1, 1) for sy in (-1, 1)]
extra += [((sx * 3.3, -25.185, 9.6), 3.29) for sx in (-1, 1)]
extra_ok = 0
for p, r in extra:
    try:
        ch = ch.edges("|Z").edges(cq.selectors.NearestToPointSelector(p)).fillet(r)
        extra_ok += 1
    except Exception as ex:
        print("corner fix FAILED at", p, ex)
print("corner fix fillets:", extra_ok, "/", len(extra))
fil_ok = 0
for p, r in cc:
    try:
        ch = ch.edges("|Z").edges(cq.selectors.NearestToPointSelector(p)).fillet(r)
        fil_ok += 1
    except Exception:
        pass

# Rib gap (TCS Op1 corner fix): the rib-root fillets where each bracing rib met the motor web left tangent
# cusps (radius 0) on the rib-top outline, which TCS reads as sharp. Cut the last 8.0 mm of each rib back
# from the web face (x = +/-37.0 to +/-45.0, flush, no overshoot) and round the new rib ends R 0.130 in.
RIB_GAP_X = 37.0
for sx in ([] if DROP_RIBS else (-1, 1)):
    gx0 = RIB_GAP_X if sx > 0 else -XWI
    ch = ch.cut(Bx(gx0, -8.5, FLOOR, XWI - RIB_GAP_X, 17.0, RIB_TOP - FLOOR + 0.05))
rib_end_ok = 0
for sx in ([] if DROP_RIBS else (-1, 1)):
    for sy in (-1, 1):
        try:
            ch = ch.edges("|Z").edges(cq.selectors.NearestToPointSelector((sx * RIB_GAP_X, sy * 4.0, 10.2))).fillet(R14)
            rib_end_ok += 1
        except Exception as ex:
            print("rib end fillet FAILED", sx, sy, ex)
print("rib end fillets:", rib_end_ok, "/ 4")

# Wheel-well outer corners (TCS Op1 corner fix): the 4 vertical edges where the well wall y = +/-18.5 meets the
# round inner wall at (+/-90.78, +/-18.5) were sharp 103.9 degree concave corners. Fillet R 0.130 in.
well_ok = 0
for sx in (-1, 1):
    for sy in (-1, 1):
        wx = sx * math.sqrt(R_IN ** 2 - YWI ** 2)
        try:
            ch = ch.edges("|Z").edges(cq.selectors.NearestToPointSelector((wx, sy * YWI, 19.0))).fillet(R14)
            well_ok += 1
        except Exception as ex:
            print("well outer corner fillet FAILED", sx, sy, ex)
print("well outer corner fillets:", well_ok, "/ 4")

# Hub motor mount holes: O8 shaft through, 4x O4.5 on 18.5 mm square, countersunk from below
ch = ch.cut(C(4.0, -1, PAD_TOP + 2))
MPAT = 18.5 / 2.0
for x, y in [(MPAT,MPAT),(-MPAT,MPAT),(MPAT,-MPAT),(-MPAT,-MPAT)]:
    ch = ch.cut(C(4.5 / 2.0, -1, PAD_TOP + 2, x, y))
    ch = ch.cut(cq.Workplane().circle(9.0/2.0).workplane(offset=(9.0-4.5)/2.0).circle(4.5/2.0).loft().translate((x,y,0)))

# Lid M3 heat-set insert bores (6x O4.0 x 6.5 deep in outer wall)
INS_ANG = [75, 105, 255, 285]   # 4 diagonal lid bolts; side bolts replaced by seam-edge bolts below
INS_R = R_OUT - WALL / 2.0
INS = [(INS_R * math.cos(math.radians(a)), INS_R * math.sin(math.radians(a))) for a in INS_ANG]
INS += [(sx * 95.30, sy * 10.00) for sx in (-1, 1) for sy in (-1, 1)]   # 2-piece lid seam bolts, R 95.825 BC
for x, y in INS:
    ch = ch.cut(C(2.0, H - 6.5, 7.0, x, y))

# Drive gearmotor mounting (Repeat Compact Brushed, datasheet drawing): O4 mm shaft, O14 mm x 2 mm pilot boss,
# 4x M2 tapped holes on O18 mm bolt circle (45 deg clocking). Drilled only: O15 boss recess 2.2 deep from inside face,
# O5 shaft clearance, 4x O2.4 M2 clearance, M2 flat-head countersinks on the wheel-well face.
GM_BC = 9.0
GM_HOLES = [(GM_BC*math.cos(math.radians(a)), GM_BC*math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
for sx in (-1, 1):
    for sy in (-1, 1):
        x0 = XWI - 1 if sx > 0 else -XWO - 1
        ch = ch.cut(cylx(2.5, x0, WALL + 2, sy * YW, ZW))
        # pilot boss recess from the motor (inside) face
        if sx > 0:
            ch = ch.cut(cylx(7.5, XWI - 0.01, 2.21, sy * YW, ZW))
        else:
            ch = ch.cut(cylx(7.5, -XWI - 2.2, 2.21, sy * YW, ZW))
        for dy, dz in GM_HOLES:
            ch = ch.cut(cylx(1.2, x0, WALL + 2, sy * YW + dy, ZW + dz))
            if sx > 0:
                cs = cq.Workplane("YZ").circle(2.1).workplane(offset=-0.9).circle(1.2).loft().translate((XWO + 0.05, sy*YW + dy, ZW + dz))
            else:
                cs = cq.Workplane("YZ").circle(2.1).workplane(offset=0.9).circle(1.2).loft().translate((-XWO - 0.05, sy*YW + dy, ZW + dz))
            ch = ch.cut(cs)

# Rev D: NO radial skirt pin holes in the UHMW chassis (clean outer rim, 3-axis milling in TCS).
# Optional locating pins can be drilled at assembly if desired.

sols = ch.solids().vals()
ch = cq.Workplane(obj=sols[0]) if len(sols) == 1 else ch
print("chassis:", ch.val().ShapeType(), ch.val().isValid(), "solids:", len(sols), "fillets:", fil_ok, "/", len(cc))

# ---------------- TPU SKIRT (glued; no pin holes in rev D) ----------------
skirt = ring(R_OUT + SKIRT_T, R_OUT, SKIRT_Z0, SKIRT_H)
pins_wp = cq.Workplane().newObject([])

# ---------------- LID ----------------
lid = C(R_OUT, H, LID_T)
for sx in (-1, 1):
    for sy in (-1, 1):
        x0 = XWO - 1 if sx > 0 else -R_OUT - 1
        y0 = YWI - 1 if sy > 0 else -R_OUT - 1
        cut = Bx(x0, y0, H - 1, R_OUT - XWO + 2, R_OUT - YWI + 2, LID_T + 2).intersect(C(R_IN - 0.5, H - 2, LID_T + 4))
        lid = lid.cut(cut)
# Lightening cutouts over the two unused side pockets (keeps lid light & lets you inspect/vent)
for sx in (-1, 1):
    lx0 = 58.0 if sx > 0 else -86.0
    ls = Bx(lx0, -5.5, H - 1, 28.0, 11.0, LID_T + 2)
    try: ls = ls.edges("|Z").fillet(R38)
    except Exception: pass
    lid = lid.cut(ls)
lid = lid.cut(C(33.0, H - 1, LID_T + 2))
for x, y in INS:
    lid = lid.cut(C(1.7, H - 1, LID_T + 2, x, y))
SW = (0.0, -81.0)
lid = lid.cut(C(6.35 / 2.0, H - 1, LID_T + 2, *SW))
lid_full = lid
lid_half_pos = lid.intersect(Bx(-R_OUT - 1, 0.0, H - 1, 2 * R_OUT + 2, R_OUT + 1, LID_T + 2))
lid_half_neg = lid.intersect(Bx(-R_OUT - 1, -R_OUT - 1, H - 1, 2 * R_OUT + 2, R_OUT + 1, LID_T + 2))
lid = cq.Workplane(obj=cq.Compound.makeCompound([lid_half_pos.val(), lid_half_neg.val()]))
print("lid halves:", len(lid_half_pos.solids().vals()), len(lid_half_neg.solids().vals()), "vol mm3", round(lid_half_pos.val().Volume(),1), round(lid_half_neg.val().Volume(),1))

# ---------------- BLADE + LARGE NEEDLE BEARING (JLCMC J-BCWE-K25X29X13) + THRUST STACK ----------------
hL, hW = BLADE_L / 2.0, BLADE_W / 2.0
pts = [(-105, hW), (hL, hW), (hL, 2), (105, -hW), (-hL, -hW), (-hL, -2)]
blade_flat = cq.Workplane().polyline(pts).close().extrude(BLADE_T)
blade_flat = blade_flat.cut(C(26.0 / 2.0, -1, 10))
for x in (-20, 20):
    blade_flat = blade_flat.cut(C(5.3 / 2.0, -1, 10, x, 0))
blade_pl = blade_flat.translate((0, 0, ZB))

POST_Z0 = ZB + BLADE_T + 0.2              # 50.97 mm
POST_H = 13.0                             # matches JLCMC J-BCWE-K25X29X13 (25 x 29 x 13 mm)
post_sleeve = ring(12.5, 10.2, POST_Z0, POST_H)   # hardened steel raceway sleeve (2.3 mm wall)
post_core = ring(10.2, 4.0, POST_Z0, POST_H)      # 7075-T6 lightweight core
k25 = ring(14.5, 12.5, POST_Z0, POST_H)           # JLCMC J-BCWE-K25X29X13 (25 x 29 x 13 mm needle cage)

# Racetrack flanged hardened steel hub bolted to blade (2x M5 at x=+-20), outer raceway barrel OD 33 x ID 29
HUB_Z0 = ZB + BLADE_T
flange = cq.Workplane().slot2D(50.0, 14.0).extrude(3.0).translate((0, 0, HUB_Z0)).union(C(16.5, HUB_Z0, 3.0))
flange = flange.cut(C(14.5, HUB_Z0 - 1, 5.0))
for x in (-20, 20):
    flange = flange.cut(C(5.3 / 2.0, HUB_Z0 - 1, 5.0, x, 0))
hub_barrel = ring(16.5, 14.5, HUB_Z0, POST_H + 0.2)
hub = flange.union(hub_barrel)

TW = 1.0; AT = 2.0
z = POST_Z0 + POST_H                      # 63.97
lt = [ring(10.5, 4.05, z, TW), ring(10.5, 4.5, z + TW, AT), ring(10.5, 4.05, z + TW + AT, TW)]
z2 = z + 2 * TW + AT                      # 67.97
spacer = ring(10.0, 4.2, z2, 3.0)
z3 = z2 + 3.0                             # 70.97
ut = [ring(10.5, 4.05, z3, TW), ring(10.5, 4.5, z3 + TW, AT), ring(10.5, 4.05, z3 + TW + AT, TW)]
z4 = z3 + 2 * TW + AT                     # 74.97
collar = ring(8.0, 4.05, z4, 5.0)
nut = ring(6.5, 4.05, z4 + 5.0, 6.5)
shaft = C(3.97, 2.0, z4 + 11.5 - 2.0)
STACK_TOP = z4 + 11.5

# ---------------- WHEELS / BOUGHT COMPONENTS ----------------
def wheel_tpu():
    w = cq.Workplane("YZ").circle(WHEEL_D / 2.0).extrude(WHEEL_T).faces(">X or <X").edges().fillet(1.6)
    w = w.cut(cq.Workplane("YZ").circle(7.0).extrude(WHEEL_T))
    for k in range(6):
        a = 2 * math.pi * k / 6.0
        w = w.cut(cq.Workplane("YZ").circle(3.0).extrude(WHEEL_T).translate((0, 13 * math.cos(a), 13 * math.sin(a))))
    return w
wtpu = wheel_tpu()
rotor = C(MOT_R, MOT_Z0 + 1.5, MOT_L - 1.5).faces(">Z").edges().fillet(1.5)
base = C(15.0, MOT_Z0, 1.5)

gms = []; gshs = []; whs = []; whubs = []; hscrews = []; gscrews = []
WX0 = XWO + 1.5
for sx in (-1, 1):
    for sy in (-1, 1):
        # Repeat Compact Brushed (datasheet): 41.9 mm body from rear can to mounting face, O22 flanges, pilot boss O14 x 2 into web,
        # O4 shaft 27 mm from mounting face (through 6.35 web + 1.5 gap + 10.2 wheel + 3 hub = 21.05 -> 5.9 mm spare)
        if sx > 0:
            body = cylx(11.0, XWI - 41.9, 41.9, sy * YW, ZW)
            boss = cylx(7.0, XWI - 0.01, 2.0, sy * YW, ZW)
        else:
            body = cylx(11.0, -XWI, 41.9, sy * YW, ZW)
            boss = cylx(7.0, -XWI - 1.99, 2.0, sy * YW, ZW)
        gms.append(body.union(boss))
        gshs.append(cylx(2.0, XWI if sx > 0 else -XWI - 27.0, 27.0, sy * YW, ZW))
        wx = WX0 if sx > 0 else -WX0 - WHEEL_T
        whs.append(wtpu.translate((wx, sy * YW, ZW)))
        hx0 = WX0 + WHEEL_T if sx > 0 else -WX0 - WHEEL_T - 3.0
        whubs.append(cylx(7.0, hx0, 3.0, sy * YW, ZW).cut(cylx(2.05, hx0 - 1, 5.0, sy * YW, ZW)))   # Gold Clamp Hub 4 mm
        for ang in (90, 270):
            yy = sy * YW + 6.35 * math.cos(math.radians(ang))
            zz = ZW + 6.35 * math.sin(math.radians(ang))
            hsx = hx0 + 3.0 if sx > 0 else hx0 - 1.5
            hscrews.append(cylx(2.75, hsx, 1.5, yy, zz))
        for dy, dz in GM_HOLES:
            # M2 flat-head screw, flush in the wheel-well face, through web + 2 mm flange into the motor's tapped M2 hole
            if sx > 0:
                hd = cq.Workplane("YZ").circle(1.9).workplane(offset=-0.9).circle(1.0).loft().translate((XWO - 0.05, sy*YW + dy, ZW + dz))
                sh = cylx(1.0, XWI - 3.0, WALL + 1.0, sy*YW + dy, ZW + dz)
            else:
                hd = cq.Workplane("YZ").circle(1.9).workplane(offset=0.9).circle(1.0).loft().translate((-XWO + 0.05, sy*YW + dy, ZW + dz))
                sh = cylx(1.0, -XWO - 2.0, WALL + 1.0, sy*YW + dy, ZW + dz)
            gscrews.append(hd.union(sh))

# Electronics (ALL clear with >= 2.0 mm margin!)
batt = rbox(-31.5, 55.0, FLOOR, 63.0, 21.0, 30.0, 1.5)         # Z=4.2..34.2 (3.9 mm lid headroom!), Y=55..76 (2 mm clear of front GMs)
xt30 = rbox(-7.0, 77.5, 18.0, 14.0, 7.0, 8.0, 0.6)             # front of battery (Y=77.5..84.5), clear of wall (92.65)
vortex = rbox(-38.0, -72.0, FLOOR, 36.2, 9.0, 24.3, 0.8)       # rear left bay, 10 mm clear of rear GMs
# Dominion Dual Brushed Drive ESC 21.2 x 21.2 x 2.5 mm, lying flat on the floor in the rear center-right bay
dominion = rbox(2.0, -86.5, FLOOR, 21.2, 21.2, 2.5, 0.5)       # Dominion DESC 21.2x21.2x2.5 flat on floor, rear center bay
am1 = dominion; am2 = None
rx = rbox(0.1, -81.4, FLOOR + 2.5 + 1.5, 25.0, 11.0, 5.0, 0.6)   # FS2A 25x11x5 on 1.5 mm foam tape above the Dominion (Z 8.2..13.2)
SZ0 = H - 6.35
sw = rbox(SW[0]-6.35, SW[1]-6.35, SZ0, 12.7, 12.7, 6.35, 0.6).union(C(2.5, H-0.3, 3.2, *SW))
sw = sw.union(Bx(SW[0]-12.7, SW[1]-1.75, SZ0+1.5, 6.35, 3.5, 1.0)).union(Bx(SW[0]+6.35, SW[1]-1.75, SZ0+1.5, 6.35, 3.5, 1.0))

# ---------------- CLASH CHECK ----------------
check_parts = [
    ("chassis", ch), ("lid", lid), ("skirt", skirt), ("blade", blade_pl), ("hub", hub),
    ("post_sleeve", post_sleeve), ("post_core", post_core), ("k25", k25), ("rotor", rotor), ("base", base),
    ("batt", batt), ("xt30", xt30), ("vortex", vortex), ("dominion", dominion), ("rx", rx), ("sw", sw)
] + [("gm%d"%i, g) for i, g in enumerate(gms)] + [("wh%d"%i, w) for i, w in enumerate(whs)] + [("whub%d"%i, u) for i, u in enumerate(whubs)] + [("hscr%d"%i, u) for i, u in enumerate(hscrews)]

bad = {}
ignore = {("hub","blade"),("hub","rotor"),("rotor","base"),("post_sleeve","k25"),("post_sleeve","post_core"),("k25","hub"),("lid","sw"),("wh0","whub0"),("wh1","whub1"),("wh2","whub2"),("wh3","whub3")}
for i, (na, sa) in enumerate(check_parts):
    ba = sa.val().BoundingBox()
    for nb, sb in check_parts[i+1:]:
        if (na,nb) in ignore or (nb,na) in ignore: continue
        bb = sb.val().BoundingBox()
        if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: continue
        v = sa.val().intersect(sb.val()).Volume()
        if v > 0.3: bad[na + "/" + nb] = round(v, 2)
print("CLASHES:", bad)
print("batt clearances: GM=", round(min(batt.val().distance(g.val()) for g in gms), 2), "lid=", round(batt.val().distance(lid.val()), 2), "wall=", round(R_IN - math.hypot(31.5, 76.0), 2))
print("ground clearance:", round(-whs[0].val().BoundingBox().zmin, 3), "mm =", round(-whs[0].val().BoundingBox().zmin/IN, 4), "in")

# ---------------- MASS ----------------
rho = {"uhmw": 0.94e-3, "ti": 4.43e-3, "st": 7.85e-3, "al": 2.81e-3, "tpu_print": 0.80e-3, "tpu_solid": 1.21e-3}
pins_vol = sum(s.Volume() for s in pins_wp.solids().vals())
m = {
    "chassis": ch.val().Volume() * rho["uhmw"],
    "lid": lid.val().Volume() * rho["ti"],   # 2x 0.040 in Ti halves
    "skirt_print_40pct": skirt.val().Volume() * rho["tpu_print"],
    "skirt_solid": skirt.val().Volume() * rho["tpu_solid"],
    "pins_8x_ti": pins_vol * rho["ti"],
    "blade": blade_flat.val().Volume() * rho["ti"],
    "hub": hub.val().Volume() * rho["st"],
    "post_sleeve_st": post_sleeve.val().Volume() * rho["st"],
    "post_core_7075": post_core.val().Volume() * rho["al"],
    "shaft_collar_nut": (shaft.val().Volume() + collar.val().Volume() + nut.val().Volume()) * rho["st"],
    "spacer": spacer.val().Volume() * rho["al"],
}
print("MASSES (g):", {k: round(v, 1) for k, v in m.items()})
bought_fixed = 195.6 + 4*45.5 + (37.0 + 13.0) + 72 + 20 + 9 + 2.15 + 2.0 + 75   # 2812 800kv 195.6; 4x Compact Brushed 45.5; wheels 37 + 4mm hubs 13; GNB 4S 650 72; Vortex 20; Dominion 9; switch 2.15; FS2A 2; fasteners+wire 75
bearings_g = 11.4 + 4.0 + 8.0 # J-BCWE-K25X29X13 (11.4 g) + 2x AXK0821 (4 g) + 4x AS0821 (8 g) = 23.4 g
tot_print = bought_fixed + bearings_g + m["chassis"] + m["lid"] + m["skirt_print_40pct"] + m["pins_8x_ti"] + m["blade"] + m["hub"] + m["post_sleeve_st"] + m["post_core_7075"] + m["shaft_collar_nut"] + m["spacer"]
tot_solid = tot_print - m["skirt_print_40pct"] + m["skirt_solid"]
print(f"TOTAL (40% gyroid TPU skirt): {tot_print:.1f} g (margin {1361 - tot_print:.1f} g)")
print(f"TOTAL (100% solid TPU skirt): {tot_solid:.1f} g (margin {1361 - tot_solid:.1f} g)")
json.dump({"masses": m, "bought_fixed_g": bought_fixed, "bearings_g": bearings_g, "total_print_skirt_g": round(tot_print, 1), "total_solid_skirt_g": round(tot_solid, 1), "clashes": bad}, open("outd/massprops_revD.json", "w"), indent=1)

# Export STEPs
cq.exporters.export(ch, "outd/chassis_uhmw_revD.step")
cq.exporters.export(lid_half_pos, "outd/lid_half_pos_ti_0p040in_revD.step")
cq.exporters.export(lid_half_neg, "outd/lid_half_neg_ti_0p040in_revD.step")
cq.exporters.export(skirt, "outd/skirt_tpu_revD.step")
cq.exporters.export(blade_flat, "outd/blade_ti64_0p187in_revD.step")
# blade DXF is the clean 2D export from commit bdcc257; do not overwrite with section()
# cq.exporters.export(blade_flat.section(), "outd/blade_ti64_0p187in_revD.dxf")
cq.exporters.export(hub, "outd/blade_hub_hardened_steel_revD.step")
cq.exporters.export(post_sleeve, "outd/bearing_post_sleeve_25mm_revD.step")
cq.exporters.export(post_core, "outd/bearing_post_core_7075_revD.step")
cq.exporters.export(wtpu, "outd/wheel_1p75in_tpu_fallback_revD.step")

asm = cq.Assembly()
U=cq.Color(0.93,0.93,0.9); T=cq.Color(0.6,0.62,0.66); MO=cq.Color(0.2,0.2,0.22); RU=cq.Color(0.1,0.1,0.1); ST=cq.Color(0.45,0.45,0.5); BE=cq.Color(0.85,0.7,0.3); AL=cq.Color(0.75,0.78,0.82); SK=cq.Color(0.9,0.35,0.1)
for n,s,c in [("chassis",ch,U),("lid",lid,U),("skirt",skirt,SK),("blade",blade_pl,T),("hub",hub,ST),("post_sleeve",post_sleeve,ST),("post_core",post_core,AL),("k25x29x13",k25,BE),("shaft",shaft,ST),("collar",collar,ST),("nut",nut,ST),("spacer",spacer,AL),("rotor",rotor,MO),("base",base,MO)]:
    asm.add(s, name=n, color=c)
for i,t in enumerate(lt+ut): asm.add(t, name="thrust%d"%i, color=BE)
for i,g in enumerate(gms): asm.add(g, name="gm%d"%i, color=MO)
for i,g in enumerate(gshs): asm.add(g, name="gsh%d"%i, color=ST)
for i,w in enumerate(whs): asm.add(w, name="wheel%d"%i, color=RU)
for i,u in enumerate(whubs): asm.add(u, name="whub%d"%i, color=BE)
for nm,s in [("batt",batt),("xt30",xt30),("vortex",vortex),("dominion",dominion),("rx",rx),("sw",sw)]:
    asm.add(s, name=nm, color=cq.Color(0.25,0.45,0.7))
asm.save("outd/spinner_3lb_assembly_revD.step")
print("DONE rev C STEP exports")
