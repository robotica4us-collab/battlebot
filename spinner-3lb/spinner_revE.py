# 3 lb horizontal bar spinner, rev E (edited from rev D, commit bc2964d)
#
# Rev C and D drew the weapon motor as a plain cylinder with two M5 screws on top. The real motor, on Repeat's drawing
# HUB-2812-V1.0, takes the blade over its 45 mm can and seats it on two side lugs. The rev D blade holes, hub, post and
# chassis motor holes do not fit it. Rev E rebuilds the weapon from that drawing:
#   blade    45 mm bore, two 8 mm key notches, 4x M5 holes, 70 mm center. Bar, tips and thickness are unchanged.
#   chassis  30.0 mm tall motor boss, so the blade clears the lid at the same height as rev D. 4x M4 on the 18.5 mm
#            bolt circle (rev D had an 18.5 mm square). One round pocket from below for the screw heads.
#   hold     stock 5/16 x 2 in shoulder screw with a 1/4-20 locknut. Repeat says the motor must have one.
#   removed  needle bearing, hub, post, thrust bearings, spacer, collar, shaft. The motor's own bearings carry the blade.
# The lid halves are the same cut file as rev D (out/lid_half_0p040in_revD.dxf, qty 2).
import cadquery as cq, ezdxf, math, json, os
os.makedirs('oute', exist_ok=True)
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

# Weapon motor, from Repeat's drawing HUB-2812-V1.0. Heights are measured up from its mounting face.
HM_SEAT = 15.88; HM_LEN = 38.10           # blade seat on the lugs; overall length with the motor's top washer fitted
HM_CAN = 45.0                             # can OD, which pilots the blade
HM_KEY_D = 8.0; HM_KEY_R = 22.0           # two half-round blade keys, one on each lug
HM_M5X = math.sqrt(24.5**2 - 10.0**2); HM_M5Y = 10.0   # 4x M5 tapped in the lugs: 49.0 bolt circle, 20.0 apart -> 22.366, 10.0
HM_M4 = 18.5 / 2.0 * math.sqrt(0.5)       # 4x M4 x 5 deep on an 18.5 bolt circle, turned 45 deg so a wire slot faces -Y -> 6.541
MOT_R = 29.0                              # lug swing radius (58.0 dia)

# Weapon boss. The blade seat sets its height: 30.0 + 15.88 = 45.88 to the blade underside (rev D: 46.03)
PAD_R = 25.4; PAD_TOP = 30.0
MOT_Z0 = PAD_TOP
BLADE_T = 0.187 * IN; BLADE_L = 254.0; BLADE_W = 38.0
ZB = MOT_Z0 + HM_SEAT

# Hold-down, bottom to top: shoulder screw head, clamp plate, boss, motor, washer, locknut
SS_R = 0.3095 * IN / 2.0; SS_L = 2.0 * IN                 # 5/16 x 2 in shoulder screw (shoulders run 2 to 4 thou under)
SS_HEAD_R = 0.4375 * IN / 2.0; SS_HEAD_H = 0.21875 * IN   # head 7/16 x 7/32 in
SS_THR_L = 0.4375 * IN                                    # thread 1/4-20 x 7/16 in
PLATE_R = 16.0; PLATE_T = 0.125 * IN                      # aluminum clamp plate, 32.0 dia x 1/8 in
CAP_T = 8.7                                               # UHMW left between the plate and the motor
POCK_R = 16.25; POCK_Z = PAD_TOP - CAP_T                  # pocket from the belly: 32.5 dia x 21.3 deep
ZP = POCK_Z - PLATE_T                                     # plate underside, where the screw heads seat
M4_L = 16.0; M5_L = 12.0                                  # M4 x 16 flat head (motor), M5 x 12 cap screw (blade)
WASH_T = 1.6; NUT_H = 0.3125 * IN                         # M8 washer 16 x 1.6, 1/4-20 nylon insert locknut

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

# Weapon phase wire channel in the boss top, from the motor's wire slot out to the -Y bay. The motor's three leads are about
# 2.4 mm thick (scaled from Repeat's photos), so they need 10.4 x 4.0 mm side by side. Corners take a 1/4" EM.
CH_W = 10.4; CH_D = 4.0
chan = Bx(-CH_W / 2.0, -32.0, PAD_TOP - CH_D, CH_W, 24.4, CH_D + 1.0)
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
extra += [((sx * CH_W / 2.0, -math.sqrt(PAD_R**2 - CH_W**2 / 4.0), PAD_TOP - CH_D / 2.0), 3.29) for sx in (-1, 1)]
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

# Weapon motor mount: O8 hole for the shoulder screw, 4x O4.5 for M4 on the 18.5 mm bolt circle, one round pocket from below
M4_XY = [(sx * HM_M4, sy * HM_M4) for sx in (-1, 1) for sy in (-1, 1)]
ch = ch.cut(C(4.0, -1, PAD_TOP + 2))
for x, y in M4_XY:
    ch = ch.cut(C(4.5 / 2.0, -1, PAD_TOP + 2, x, y))
ch = ch.cut(C(POCK_R, -1, POCK_Z + 1))

# Lid M3 heat-set insert bores (8x O4.0 x 6.5 deep in outer wall)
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
for sy in (-1, 1):                        # the cut file has the switch hole in both halves
    lid = lid.cut(C(6.35 / 2.0, H - 1, LID_T + 2, 0.0, sy * SW[1]))
lid_full = lid
lid_half_pos = lid.intersect(Bx(-R_OUT - 1, 0.0, H - 1, 2 * R_OUT + 2, R_OUT + 1, LID_T + 2))
lid_half_neg = lid.intersect(Bx(-R_OUT - 1, -R_OUT - 1, H - 1, 2 * R_OUT + 2, R_OUT + 1, LID_T + 2))
lid = cq.Workplane(obj=cq.Compound.makeCompound([lid_half_pos.val(), lid_half_neg.val()]))
print("lid halves:", len(lid_half_pos.solids().vals()), len(lid_half_neg.solids().vals()), "vol mm3", round(lid_half_pos.val().Volume(),1), round(lid_half_neg.val().Volume(),1))

# ---------------- BLADE ----------------
# One list of lines and arcs makes both the solid and the cut file. A line is (p0, p1). An arc is (center, r, a0, a1).
# The long axis runs over the lugs: Repeat wants the teeth in line with the lug screws.
HUB_R = 35.0; HUB_FIL = 15.0                      # 70 mm center, blended into the 38 mm bar with R15
PILOT_D = HM_CAN + 0.25; KEY_D = HM_KEY_D + 0.25  # 0.25 mm over the can and the keys
M5_D = 5.3
hL, hW = BLADE_L / 2.0, BLADE_W / 2.0

def on(c, r, a): return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
def ends(s): return (s[0], s[1]) if len(s) == 2 else (on(s[0], s[1], s[2]), on(s[0], s[1], s[3]))

xf = math.sqrt((HUB_R + HUB_FIL)**2 - (hW + HUB_FIL)**2); af = math.atan2(hW + HUB_FIL, xf)
half = [((hL, 2.0), (hL, hW)), ((hL, hW), (xf, hW)),
        ((xf, hW + HUB_FIL), HUB_FIL, -math.pi / 2, af - math.pi),
        ((0.0, 0.0), HUB_R, af, math.pi - af),
        ((-xf, hW + HUB_FIL), HUB_FIL, -af, -math.pi / 2),
        ((-xf, hW), (-105.0, hW)), ((-105.0, hW), (-hL, -2.0))]
def turn(s):                                      # the same segment turned 180 deg
    if len(s) == 2: return ((-s[0][0], -s[0][1]), (-s[1][0], -s[1][1]))
    return ((-s[0][0], -s[0][1]), s[1], s[2] + math.pi, s[3] + math.pi)
outline = half + [turn(s) for s in half]

# Center cutout: the can pilot, opened by the two keys and the four M5 holes, which all break into it
rp = PILOT_D / 2.0; a5 = math.atan2(HM_M5Y, HM_M5X); d5 = math.hypot(HM_M5X, HM_M5Y)
bites = [(0.0, HM_KEY_R, KEY_D / 2.0), (a5, d5, M5_D / 2.0), (math.pi - a5, d5, M5_D / 2.0)]
bites += [(t + math.pi, d, r) for t, d, r in bites]
cutout = []
for i, (t, d, r) in enumerate(bites):
    b = math.acos((d * d + rp * rp - r * r) / (2 * d * rp)); a = math.acos((d * d + r * r - rp * rp) / (2 * d * r))
    t2, d2, r2 = bites[(i + 1) % 6]; t2 += 2 * math.pi if i == 5 else 0.0
    b2 = math.acos((d2 * d2 + rp * rp - r2 * r2) / (2 * d2 * rp))
    cutout += [(on((0.0, 0.0), d, t), r, t + math.pi + a, t + 3 * math.pi - a), ((0.0, 0.0), rp, t + b, t2 - b2)]

def plate_of(segs, t):
    w = cq.Workplane().moveTo(*ends(segs[0])[0])
    for s in segs:
        w = w.lineTo(*s[1]) if len(s) == 2 else w.threePointArc(on(s[0], s[1], (s[2] + s[3]) / 2.0), ends(s)[1])
    return w.close().extrude(t)

def write_dxf(path, loops):                       # mm, LINE and ARC only, same as the lid file
    doc = ezdxf.new("R2010"); doc.header["$INSUNITS"] = 4; doc.header["$MEASUREMENT"] = 1; msp = doc.modelspace()
    for s in [s for segs in loops for s in segs]:
        if len(s) == 2: msp.add_line(s[0], s[1])
        else:
            lo, hi = sorted((math.degrees(s[2]), math.degrees(s[3])))   # DXF arcs run counterclockwise
            msp.add_arc(s[0], s[1], lo % 360.0, hi % 360.0)
    doc.saveas(path)

blade_flat = plate_of(outline, BLADE_T).cut(plate_of(cutout, BLADE_T + 2).translate((0, 0, -1)))
blade_pl = blade_flat.translate((0, 0, ZB))

# ---------------- WEAPON MOTOR + HOLD-DOWN ----------------
M5_XY = [(sx * HM_M5X, sy * HM_M5Y) for sx in (-1, 1) for sy in (-1, 1)]
# Standing still: mount and center tube, and the motor's own top washer (Repeat: "washer must be installed")
base = C(12.5, MOT_Z0, 8.0).union(C(5.0, MOT_Z0, 37.8)).cut(C(3.97, MOT_Z0 - 1, 41.0))
mwash = ring(9.525, 5.1, MOT_Z0 + 36.13, HM_LEN - 36.13)
# Spinning: can, shoulder, neck, lugs and keys. Sizes the drawing does not label are scaled from it.
rotor = C(HM_CAN / 2.0, MOT_Z0 + 2.05, 26.0)
rotor = rotor.union(cq.Workplane().circle(HM_CAN / 2.0).workplane(offset=4.0).circle(16.9).loft().translate((0, 0, MOT_Z0 + 28.05)))
rotor = rotor.union(C(16.9, MOT_Z0 + 32.05, 4.05))
rotor = rotor.union(rbox(-26.9, -14.54, MOT_Z0 + 6.91, 53.8, 29.08, HM_SEAT - 6.91, 4.54))
for sx in (-1, 1):
    rotor = rotor.union(C(HM_KEY_D / 2.0, ZB, 6.4, sx * HM_KEY_R, 0.0))
for x, y in M5_XY:
    rotor = rotor.cut(C(4.3, ZB, 14.0, x, y))     # screw head reliefs in the can
rotor = rotor.cut(C(12.7, MOT_Z0 + 2, 6.2)).cut(C(5.2, MOT_Z0, 40.0))

plate = C(PLATE_R, ZP, PLATE_T).cut(C(4.0, ZP - 1, PLATE_T + 2))
for x, y in M4_XY:
    plate = plate.cut(C(4.5 / 2.0, ZP - 1, PLATE_T + 2, x, y))
    plate = plate.cut(cq.Workplane().circle(9.0/2.0).workplane(offset=(9.0-4.5)/2.0).circle(4.5/2.0).loft().translate((x, y, ZP)))
bolt = C(SS_HEAD_R, ZP - SS_HEAD_H, SS_HEAD_H).union(C(SS_R, ZP, SS_L)).union(C(0.125 * IN, ZP + SS_L, SS_THR_L))
MTOP = MOT_Z0 + HM_LEN                            # 68.10 mm, top of the motor
washer = ring(8.0, 4.2, MTOP, WASH_T)
NUT_Z = MTOP + WASH_T
nut = ring(5.83, 0.125 * IN, NUT_Z, NUT_H)        # 7/16 hex drawn as a ring of the same area
STACK_TOP = ZP + SS_L + SS_THR_L

# Screws, so the clash check sees them
mscrews = [C(2.0, ZP, M4_L, x, y).union(cq.Workplane().circle(4.2).workplane(offset=2.2).circle(2.0).loft().translate((x, y, ZP))) for x, y in M4_XY]
bscrews = [C(2.5, ZB + BLADE_T - M5_L, M5_L, x, y).union(C(4.25, ZB + BLADE_T, 5.0, x, y)) for x, y in M5_XY]
lscrews = [C(1.5, H + LID_T - 6.0, 6.0, x, y).union(C(2.85, H + LID_T, 1.65, x, y)) for x, y in INS]   # M3 x 6 button head. x 8 bottoms out under this lid
inserts = [ring(2.0, 1.5, H - 5.5, 5.5).translate((x, y, 0)) for x, y in INS]

# ---------------- WHEELS / BOUGHT COMPONENTS ----------------
def wheel_tpu():
    w = cq.Workplane("YZ").circle(WHEEL_D / 2.0).extrude(WHEEL_T).faces(">X or <X").edges().fillet(1.6)
    w = w.cut(cq.Workplane("YZ").circle(7.0).extrude(WHEEL_T))
    for k in range(6):
        a = 2 * math.pi * k / 6.0
        w = w.cut(cq.Workplane("YZ").circle(3.0).extrude(WHEEL_T).translate((0, 13 * math.cos(a), 13 * math.sin(a))))
    return w
wtpu = wheel_tpu()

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
                sh = cylx(1.0, -XWO + 2.0, WALL + 1.0, sy*YW + dy, ZW + dz)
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
    ("chassis", ch), ("lid", lid), ("skirt", skirt), ("blade", blade_pl), ("rotor", rotor), ("base", base), ("mwash", mwash),
    ("plate", plate), ("bolt", bolt), ("washer", washer), ("nut", nut),
    ("batt", batt), ("xt30", xt30), ("vortex", vortex), ("dominion", dominion), ("rx", rx), ("sw", sw)
]
for nm, group in [("gm", gms), ("gsh", gshs), ("wh", whs), ("whub", whubs), ("hscr", hscrews), ("gscr", gscrews),
                  ("mscr", mscrews), ("bscr", bscrews), ("lscr", lscrews), ("ins", inserts)]:
    check_parts += [("%s%d" % (nm, i), g) for i, g in enumerate(group)]

bad = {}
# Only real thread engagement may overlap (plus the gearmotor shaft, which runs inside its own body)
meant = {frozenset(p) for p in [("mscr", "base"), ("bscr", "rotor"), ("lscr", "ins"), ("gscr", "gm"), ("gsh", "gm")]}
fam = lambda n: n if n == "xt30" else n.rstrip("0123456789")
for i, (na, sa) in enumerate(check_parts):
    ba = sa.val().BoundingBox()
    for nb, sb in check_parts[i+1:]:
        if frozenset((fam(na), fam(nb))) in meant: continue
        bb = sb.val().BoundingBox()
        if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin: continue
        v = sa.val().intersect(sb.val()).Volume()
        if v > 0.3: bad[na + "/" + nb] = round(v, 2)
print("CLASHES:", bad)
print("batt clearances: GM=", round(min(batt.val().distance(g.val()) for g in gms), 2), "lid=", round(batt.val().distance(lid.val()), 2), "wall=", round(R_IN - math.hypot(31.5, 76.0), 2))
fit = {
    "blade above lid screw heads": ZB - (H + LID_T + 1.65),
    "lugs inside lid opening": 33.0 - MOT_R,
    "M4 thread in motor (5.0 max)": ZP + M4_L - PAD_TOP,
    "M5 thread in lugs": M5_L - BLADE_T,
    "shoulder stops below nut (must be > 0)": NUT_Z - (ZP + SS_L),
    "thread past nut": STACK_TOP - (NUT_Z + NUT_H),
    "screw head above belly": ZP - SS_HEAD_H,
    "lid screw tip above bore bottom": (H + LID_T - 6.0) - (H - 6.5),
}
print("FITS (mm):", {k: round(v, 2) for k, v in fit.items()})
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
    "clamp_plate_al": plate.val().Volume() * rho["al"],
    "shoulder_screw_washer_nut": (bolt.val().Volume() + washer.val().Volume() + nut.val().Volume()) * rho["st"],
}
print("MASSES (g):", {k: round(v, 1) for k, v in m.items()})
bought_fixed = 195.6 + 4*45.5 + (37.0 + 13.0) + 72 + 20 + 9 + 2.15 + 2.0 + 75   # 2812 800kv 195.6 with its blade screws; 4x Compact Brushed 45.5; wheels 37 + 4mm hubs 13; GNB 4S 650 72; Vortex 20; Dominion 9; switch 2.15; FS2A 2; fasteners+wire 75
tot_print = bought_fixed + sum(v for k, v in m.items() if k != "skirt_solid")
tot_solid = tot_print - m["skirt_print_40pct"] + m["skirt_solid"]
print(f"TOTAL (40% gyroid TPU skirt): {tot_print:.1f} g (margin {1361 - tot_print:.1f} g)")
print(f"TOTAL (100% solid TPU skirt): {tot_solid:.1f} g (margin {1361 - tot_solid:.1f} g)")
json.dump({"masses": m, "bought_fixed_g": bought_fixed, "total_print_skirt_g": round(tot_print, 1), "total_solid_skirt_g": round(tot_solid, 1), "fits_mm": fit, "clashes": bad}, open("oute/massprops_revE.json", "w"), indent=1)

# Export STEPs
cq.exporters.export(ch, "oute/chassis_uhmw_revE.step")
cq.exporters.export(lid_half_pos, "oute/lid_half_ti_0p040in_revE.step")   # qty 2, the halves are identical
cq.exporters.export(skirt, "oute/skirt_tpu_revE.step")
cq.exporters.export(blade_flat, "oute/blade_ti64_0p187in_revE.step")
write_dxf("oute/blade_ti64_0p187in_revE.dxf", [outline, cutout])
cq.exporters.export(plate, "oute/weapon_clamp_plate_al_revE.step")
cq.exporters.export(wtpu, "oute/wheel_1p75in_tpu_fallback_revE.step")

asm = cq.Assembly()
U=cq.Color(0.93,0.93,0.9); T=cq.Color(0.6,0.62,0.66); MO=cq.Color(0.2,0.2,0.22); RU=cq.Color(0.1,0.1,0.1); ST=cq.Color(0.45,0.45,0.5); BE=cq.Color(0.85,0.7,0.3); AL=cq.Color(0.75,0.78,0.82); SK=cq.Color(0.9,0.35,0.1)
for n,s,c in [("chassis",ch,U),("lid",lid,T),("skirt",skirt,SK),("blade",blade_pl,T),("rotor",rotor,MO),("base",base,MO),("motor_washer",mwash,ST),("clamp_plate",plate,AL),("shoulder_screw",bolt,ST),("washer",washer,ST),("locknut",nut,ST)]:
    asm.add(s, name=n, color=c)
for i,g in enumerate(gms): asm.add(g, name="gm%d"%i, color=MO)
for i,g in enumerate(gshs): asm.add(g, name="gsh%d"%i, color=ST)
for i,w in enumerate(whs): asm.add(w, name="wheel%d"%i, color=RU)
for i,u in enumerate(whubs): asm.add(u, name="whub%d"%i, color=BE)
for nm, group in [("wheel_screw", hscrews), ("gearmotor_screw", gscrews), ("motor_screw", mscrews), ("blade_screw", bscrews), ("lid_screw", lscrews)]:
    for i, u in enumerate(group): asm.add(u, name="%s%d" % (nm, i), color=ST)
for i, u in enumerate(inserts): asm.add(u, name="insert%d" % i, color=BE)
for nm,s in [("batt",batt),("xt30",xt30),("vortex",vortex),("dominion",dominion),("rx",rx),("sw",sw)]:
    asm.add(s, name=nm, color=cq.Color(0.25,0.45,0.7))
asm.save("oute/spinner_3lb_assembly_revE.step")
print("DONE rev E exports")
