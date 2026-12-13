
# 3 lb drum beetle - parametric CadQuery model (mm).  v2: clean chassis + STL export for renderer
import cadquery as cq, math, json, os, sys
OUT=os.environ.get("BATTLE_OUT","/workspace/battlebot/out_files"); STL=OUT+"/stl"; os.makedirs(STL,exist_ok=True)
P=os.path.join
# ---------------- parameters ----------------
W,D,H,CH = 140.0,100.0,38.0,15.0      # octagon body 1.4:1, 38 mm tall
FLOOR,WALL,R_MIN = 3.2,6.0,3.2         # floor, wall, R_MIN = shallow-feature radius (1/4 in tool R3.175 + 0.025)
R_DEEP,R_ARM = 5.0,6.35                # deep features (O10 tool), arm/front-face corner (O12.7 tool)
CAV_X,CAV_Y = 49.0,44.0                # cavity half sizes (6 mm outer wall at front/back)
POCK_X0,POCK_Y,POCK_L = 55.0,34.0,16.0 # wheel pocket: inner wall at |x|=55 (6 mm wall), 68 long
WHEEL_D,WHEEL_T,WHEEL_XC = 44.45,10.2,62.5
ZW = H/2
ARM_IN,ARM_T,ARM_H = 49.0,12.0,52.0
YD,ZD = 90.0,31.0                      # drum axis (y,z)
DRUM_OD,PUL_T = 46.0,11.0
PX1 = -48.0; DRUM_X0 = PX1+PUL_T; DRUM_X1 = 48.0   # pulley -48..-37, drum -37..48 (1 mm thrust washers to arms at +-49)
BRG_D,BRG_W,SHAFT_D = 22.0,7.0,8.0
IMP_W,IMP_T,IMP_L,SEAT = 12.0,8.0,76.0,3.0
WM_D,WM_L,WM_Z = 28.0,36.0,17.4
C_BELT = 63.9
YM = YD - math.sqrt(C_BELT**2-(ZD-WM_Z)**2)
LID_T = 1.6                            # 0.063 in
RIB_X0 = -34.5; RIB_T = 6.0
LS = [(-55.5,-39.5),(55.5,-39.5),(42.0,37.0),(0.0,-18.0)]   # lid screws: 2 rear corner bosses, front-right boss, centre-brace boss
RX_X0,RX_Y0,RX_W,RX_L,RX_H = 23.0,-30.0,25.0,11.0,5.0       # Flysky FS2A footprint (owned)
BORE_DEEP = float(os.environ.get("SS_BORE","6.5")); CONE_TIP = os.environ.get("SS_CONE","1")=="1"   # insert bore floor z=26.5: clear of the drum-shaft hole (z 26.95..35.05) + guard holes so no hole straddles a profile band plane; extra depth = heat-set melt relief
INS_D,INS_DEEP,INS_L = 4.0,6.5,5.5      # M3 heat-set insert bore (assumed OD~4.6, confirm vs JLCMC EMLZ drawing), 6.5 deep, insert 5.5 long
DRUM_CLOCK = float(os.environ.get('DRUM_CLOCK','90'))   # deg: rotation of drum + impactors (+screws, pulley) about the drum-shaft axis; 0 = impactors top/bottom, 90 = front/back

# ---- Ti rear/side guard (2026-12-13): one bent sheet, 6 x 45 deg bends, 8 x M3 on the four 45 deg chassis faces ----
GUARD_T = float(os.environ.get('GUARD_T','1.016'))          # 1.6 mm = 0.063 in; 1.016 = 0.040 in
GUARD_TAG = '0p063in' if GUARD_T>1.3 else '0p040in'
G_GAP = 3.5                                                # standoff: guard inner face 3.5 mm off the chassis face (UHMW bosses)
G_RIN = 4.5*GUARD_T; G_K = 0.40                            # inside bend radius 4.5 t, k-factor 0.40 (Ti-6Al-4V annealed, R/t 4.5)
G_Z0,G_Z1 = 1.0,41.0                                       # guard bottom 1.0 mm (4.2 mm above ground at z=-3.2), top 41.0
G_ZREAR = (11.5,24.0)   # rear screw heights: upper one stays >3 mm below the lid inserts (z>=31.5)
G_ZFRONT = (17.4,33.0) # front screw heights: avoid the weapon-motor mount holes (z 7.2-11.7 and 23.2-27.7 at y 33-38 on the left side)
G_SREAR,G_SFRONT,G_SEND = 5.0,4.6,14.5                    # distance along the 45 deg face from the octagon vertex: rear screws, front screws, front end of guard
BOSS_D,GHOLE_D = 10.0,3.4
R2 = math.sqrt(2)/2
def guard_pts():
    out=[]
    for sx in (1,-1):
        for z in G_ZREAR: out.append(("rear",sx,z,(sx*(55+G_SREAR*R2),-50+G_SREAR*R2),(sx*R2,-R2)))
        for z in G_ZFRONT: out.append(("front",sx,z,(sx*(70-G_SFRONT*R2),35+G_SFRONT*R2),(sx*R2,R2)))
    return out
def cyl_n(pt,n,z,r,d0,d1):
    pl=cq.Plane(origin=(pt[0]+n[0]*d0,pt[1]+n[1]*d0,z),xDir=(0,0,1),normal=(n[0],n[1],0))
    return cq.Workplane(pl).circle(r).extrude(d1-d0)

def oct_pts(w,d,c):
    x,y=w/2,d/2
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def box(x0,y0,z0,dx,dy,dz): return cq.Workplane("XY").box(dx,dy,dz,centered=False).translate((x0,y0,z0))
def cylx(r,x0,L,y,z,r_in=0.0):
    w=cq.Workplane("YZ").circle(r)
    if r_in: w=w.circle(r_in)
    return w.extrude(L).translate((x0,y,z))
def cylz(r,z0,h,x,y): return cq.Workplane("XY").circle(r).extrude(h).translate((x,y,z0))

# ================= CHASSIS (one UHMW block) =================
body = cq.Workplane("XY").polyline(oct_pts(W,D,CH)).close().extrude(H).edges("|Z").fillet(3.0)
# 2026-12-13 SS fix: no 1 mm top/bottom chamfers (cosmetic, bottom one is an undercut band, needs a chamfer mill)
def make_arm(sx):   # vertical-walled arm (no sloped top: the slope made the TCS profile-band outline ambiguous)
    x0 = ARM_IN if sx>0 else -(ARM_IN+ARM_T)
    a = cq.Workplane("YZ").polyline({"slope":[(40,0),(110,0),(110,32),(92,52),(40,52)]}.get(os.environ.get("SS_ARMVAR",""),[(40,0),(110,0),(110,52),(40,52)])).close().extrude(ARM_T).translate((x0,0,0))
    return a
for sx in (-1,1):
    if os.environ.get("SS_ARMVAR")!="none": body = body.union(make_arm(sx))
# arm / front-face concave corners (R6.35 = O12.7 tool). Right one full height; left one only below the belt-notch floor (z<6.5)
def arm_filler(sx,zt):
    f = box(0,0,0,R_ARM,R_ARM,zt).cut(cq.Workplane("XY").circle(R_ARM).extrude(zt).translate((R_ARM,R_ARM,0)))
    return f.mirror("YZ").translate((ARM_IN,D/2,0)) if sx>0 else f.translate((-ARM_IN,D/2,0))
body = body.union(arm_filler(1,H)).union(arm_filler(-1,6.5))
# cavity R5 (O10 tool) - islands are added after the cavity is cut
cav = box(-CAV_X,-CAV_Y,FLOOR,2*CAV_X,2*CAV_Y,H).edges("|Z").fillet(R_DEEP)
body = body.cut(cav)
for sx in (-1,1):                      # wheel pockets, through, R5
    pk = box(0,-POCK_Y,-1,POCK_L,2*POCK_Y,H+2).edges("|Z").fillet(R_DEEP).translate((POCK_X0 if sx>0 else -POCK_X0-POCK_L,0,0))
    body = body.cut(pk)
# front-right corner block (lid-screw boss), inner corner fully rounded R7; concave junctions R5
blk = box(35.0,30.0,FLOOR,14.0,14.0,H-FLOOR); blk = blk.edges(cq.selectors.BoxSelector((34.5,29.5,0),(35.5,30.5,H+1))).fillet(7.0)
body = body.union(blk)
fl=[]
for (x,y) in [(49.0,30.0),(35.0,44.0)]:
    try: body = body.edges(cq.selectors.BoxSelector((x-0.3,y-0.3,FLOOR+1),(x+0.3,y+0.3,H-1))).edges("|Z").fillet(R_DEEP); fl.append((x,y))
    except Exception as e: print("block junction fillet FAILED",(x,y),str(e)[:60])
# centre brace: wall x+-6, y -24..12.8, full-round rear end R6 around the lid-screw bore (0,-18)
brace = box(-6,-18,FLOOR,12,30.8,H-FLOOR).union(cylz(6.0,FLOOR,H-FLOOR,0,-18))
body = body.union(brace)
# weapon-motor rib (6 thick) joins the front wall; free corners R3; relief drill at the motor-side wall corner (motor clears the R5 cutter radius)
rib = box(RIB_X0,17.0,FLOOR,RIB_T,28.0,H-FLOOR).union(cylz(RIB_T/2,FLOOR,H-FLOOR,RIB_X0+RIB_T/2,17.0))   # full-round free end R3
body = body.union(rib)
body = body.cut(cylz(3.175,FLOOR,H,RIB_X0+RIB_T,43.0))          # O6.35 (1/4 in) corner relief (drilled or plunged, 35 deep)
# gearmotor mounting (side-on from the wheel-pocket side): O10 shaft hole + 4 x O3.4 on 18 mm square through the 6 mm wall
for sx in (-1,1):
    if sx>0 and os.environ.get('SS_NOPX','0')=='1': continue
    x0 = 47.5 if sx>0 else -57.5
    body = body.cut(cylx(5.0,x0,10,0,ZW))
    for dy in (-9,9):
        for dz in (-9,9): body = body.cut(cylx(1.7,x0,10,dy,ZW+dz))
# weapon-motor mount: O12 pilot + 4 x O4.5 (M3 clearance, +-0.6 mm belt-tension float) on a 16 mm square, drilled side-on from the -X pocket through wall+rib
wx0 = -61.0; wlen = (RIB_X0+RIB_T)-wx0+1
body = body.cut(cylx(6.0,wx0,wlen,YM,WM_Z))
WM_HX0 = -72.0   # 2026-12-13 DFM fix: the 4 O4.5 mount holes start OUTSIDE the stock on the -X side (the two at y=YM+8 sit beyond the wheel pocket, so from x=-61 they were blind inside solid)
for dy in (-8,8):
    for dz in (-8,8): body = body.cut(cylx(2.25,WM_HX0,(RIB_X0+RIB_T)-WM_HX0+1,YM+dy,WM_Z+dz))
notch_cut = box(-49,43,6.5,14.5,9,H)
body = body.cut(notch_cut)                    # belt notch in front wall (open to top)
if os.environ.get("SS_NOSHAFT","0")!="1": body = body.cut(cylx(SHAFT_D/2+0.05,-80,(80 if os.environ.get("SS_NOPX","0")!="1" else 45)+80,YD,ZD))           # drum shaft hole through arms (side-on)
for (x,y) in LS:                                               # heat-set M3 insert bores
    body = body.cut(cylz(INS_D/2,H-BORE_DEEP,BORE_DEEP+1,x,y))
    if CONE_TIP: body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCone(INS_D/2,0.0,INS_D/2/math.tan(math.radians(59)),cq.Vector(x,y,H-BORE_DEEP),cq.Vector(0,0,-1))))   # 118 deg drill point: no flat floor, so no extra profile band plane
# receiver pocket: low rail frame, inner corners R3 (O6), 6 mm full-height wire notches
rails = box(RX_X0-4,RX_Y0-4,FLOOR,RX_W+8,RX_L+8,4.0).cut(box(RX_X0-1,RX_Y0-1,FLOOR-1,RX_W+2,RX_L+2,6.0).edges("|Z").fillet(R_MIN))
for wy in (RX_Y0-4,RX_Y0+RX_L+1):
    rails = rails.cut(box(RX_X0+RX_W/2-3,wy,FLOOR,6.0,3.0,6.0))
body = body.union(rails)
# battery bay relief (2026-12-13, GNB 4S 650 120C HV pack 63 x 21 x 30): rear wall thinned 6 -> 3 mm behind the battery only,
# x -48..18 (bay 66 wide = 63 + 1 mm clearance each side + corner radii), y -47..-40, full cavity depth; inner corners R5 (O10)
batt_bay = box(-48.0,-47.0,FLOOR,66.0,17.0,H).edges("|Z").fillet(R_DEEP)   # cutter runs to y -30 (open cavity) so the R5 corners fit
body = body.cut(batt_bay)
# guard fasteners (2026-12-13 SS fix): NO standoff bosses (they are overhang bands). 3.5 mm loose spacers, M3 through-bolts + nyloc nuts.
# O3.4 clearance hole along each 45 deg face normal; rear holes exit into the cavity (x=49 wall), front holes exit into the wheel-pocket ceiling (y=34).
def g_exit(nm_,pt_):
    return ((abs(pt_[0])-CAV_X)/R2) if nm_=="rear" else ((pt_[1]-POCK_Y)/R2)
GPATH=[]; GDB=[]
for (nm_,sx_,z_,pt_,n_) in guard_pts():
    te=g_exit(nm_,pt_); GPATH.append(te)
    if os.environ.get("SS_GHOLES","0")=="1": body = body.cut(cyl_n(pt_,n_,z_,GHOLE_D/2,-(te+1.0),1.0))   # 2026-12-13 hand holes: guard bolt holes are hand-drilled, NOT in the machining chassis
    # hex nut trap (6.1 AF so the nut corners clear 1/8 in corner radii) cut along the bolt axis from the exit side, seat square to the bolt
    db_ = -max(3.0, te-6.0)
    pl_ = cq.Plane(origin=(pt_[0]+n_[0]*(-(te+1.5)),pt_[1]+n_[1]*(-(te+1.5)),z_),xDir=(0,0,1),normal=(n_[0],n_[1],0))
    if os.environ.get("SS_GHOLES","0")=="1": body = body.cut(cq.Workplane(pl_).polygon(6,6.1/0.8660254).extrude(db_+(te+1.5)))
    GDB.append(db_)
GBOSS_VOID=[]
# 2026-12-13 hand-holes: the guard bolt holes + hex nut traps are hand-drilled; build a fit-reference copy WITH them (assembly only)
fit = body
for (nm_,sx_,z_,pt_,n_) in guard_pts():
    te=g_exit(nm_,pt_)
    fit = fit.cut(cyl_n(pt_,n_,z_,GHOLE_D/2,-(te+1.0),1.0))
    db_ = -max(3.0, te-6.0)
    pl_ = cq.Plane(origin=(pt_[0]+n_[0]*(-(te+1.5)),pt_[1]+n_[1]*(-(te+1.5)),z_),xDir=(0,0,1),normal=(n_[0],n_[1],0))
    fit = fit.cut(cq.Workplane(pl_).polygon(6,6.1/0.8660254).extrude(db_+(te+1.5)))
chassis_fit = fit.clean()
# 2026-12-13: round the sharp internal vertical corners (R3.2 = 1/4 in end mill): belt-notch back-left corner, rib / front-wall corner below the notch floor, receiver-rail / right-wall corners
SHARP=[(-49.0,43.0,6.5,H),(-34.5,44.0,FLOOR,6.5),(49.0,-34.0,FLOOR,7.2),(49.0,-15.0,FLOOR,7.2)]
SHARP_DONE=[]
for tgt,lab in ((body,"mach"),(chassis_fit,"fit")):
    for (x_,y_,z0_,z1_) in SHARP:
        try:
            tgt = tgt.edges(cq.selectors.BoxSelector((x_-0.3,y_-0.3,z0_+0.2),(x_+0.3,y_+0.3,z1_-0.2))).edges("|Z").fillet(3.2); SHARP_DONE.append((lab,x_,y_,"ok"))
        except Exception as e: SHARP_DONE.append((lab,x_,y_,"FAIL "+str(e)[:50]))
    if lab=="mach": body=tgt
    else: chassis_fit=tgt.clean()
print("sharp-corner fillets:",SHARP_DONE)
# belt-notch back-left corner (-49, 43): the notch back wall is only 2 mm wide (wheel-pocket R5 corner cuts it), so a fillet fails; union an R3.2 quarter-round instead
def notch_round(tgt):
    R_=3.2
    q = box(-49.0,43.0,6.5,R_,R_,H-6.5).cut(cylz(R_,6.0,H-6.0+1,-49.0+R_,43.0+R_))
    return tgt.union(q)
body = notch_round(body); chassis_fit = notch_round(chassis_fit)
chassis = body.clean(); chassis_fit = chassis_fit.clean()

# ================= LID: Ti-6Al-4V 0.063 in =================
def lid_blank(csk=False):
    l = cq.Workplane("XY").polyline(oct_pts(W-2.4,D-2.4,CH-0.7)).close().extrude(LID_T).edges("|Z").fillet(2.0)
    for sx in (-1,1):
        n = box(0,-25.5,-1,20,51,LID_T+2).edges("|Z").fillet(R_MIN).translate((POCK_X0 if sx>0 else -POCK_X0-20,0,0))   # around the wheels
        l = l.cut(n)
        a = box(47.5,38.5,-1,33,31,LID_T+2).edges('|Z').fillet(3.0).translate((0 if sx>0 else -128.0,0,0))                                      # around the arms
        l = l.cut(a)
    l = l.cut(box(-49.5,41,-1,15.5,12,LID_T+2).edges("|Z").fillet(R_MIN))       # belt notch
    l = l.cut(cylz(4.0,-1,LID_T+2,29,-39))                                    # switch access O8
    l = l.cut(cq.Workplane("XY").pushPoints(LS).circle(1.7).extrude(LID_T+2).translate((0,0,-1)))
    return l
lid_flat = lid_blank(False); lid0 = lid_blank(True)
lid = lid0.translate((0,0,H))

# ================= GUARD: Ti-6Al-4V sheet, one wrap =================
def make_guard(t,rin,g=G_GAP):
    X,Y = W/2+g, D/2+g; ci = CH+g*(2-math.sqrt(2))
    Xo,Yo = W/2+g+t, D/2+g+t; co = CH+(g+t)*(2-math.sqrt(2))
    hz = G_Z1-G_Z0
    inner = cq.Workplane("XY").polyline(oct_pts(2*X,2*Y,ci)).close().extrude(hz+2).edges("|Z").fillet(rin).translate((0,0,G_Z0-1))
    outer = cq.Workplane("XY").polyline(oct_pts(2*Xo,2*Yo,co)).close().extrude(hz).edges("|Z").fillet(rin+t).translate((0,0,G_Z0))
    ring = outer.cut(inner)
    kr = cq.Workplane("XY").polyline([(0,-300),(300,-300),(300,300-G_SEND),(0,-G_SEND)]).close().extrude(hz+4).translate((0,0,G_Z0-2))
    kl = kr.mirror("YZ")
    ring = ring.intersect(kr.union(kl))
    for (nm_,sx_,z_,pt_,n_) in guard_pts(): ring = ring.cut(cyl_n(pt_,n_,z_,GHOLE_D/2,g-1.0,g+t+1.0))
    # flat pattern (neutral length, k-factor G_K); u measured from the rear centre line, right half
    T = rin*math.tan(math.radians(22.5)); BA = math.radians(45)*(rin+G_K*t); sv = g*(1-math.sqrt(2))
    u_rh = (X-ci)-T; u1 = u_rh+BA; Lch = ci*math.sqrt(2)-2*T; u2 = u1+Lch; u3 = u2+BA; Ls = 2*(Y-ci)-2*T; u4 = u3+Ls; u5 = u4+BA
    fl = dict(T=T,BA=BA,K=G_K,rin=rin,t=t,
              bends=[u_rh+BA/2,u2+BA/2,u4+BA/2], hole_rear=u1+(G_SREAR-sv)-T, hole_front=u5+(G_SFRONT-sv)-T, end=u5+(G_SEND-sv)-T, width=hz)
    return ring, fl
guard, GFL = make_guard(GUARD_T,G_RIN)
g_ins=[]; g_scr=[]; g_nut=[]
G_SCREW_L=[]
for k_,(nm_,sx_,z_,pt_,n_) in enumerate(guard_pts()):
    te=GPATH[k_]
    spc_ = cyl_n(pt_,n_,z_,3.25,0.0,G_GAP).cut(cyl_n(pt_,n_,z_,GHOLE_D/2,-1,G_GAP+1))               # loose spacer O6.5 x 3.5
    hd_ = cyl_n(pt_,n_,z_,2.85,G_GAP+GUARD_T,G_GAP+GUARD_T+1.65)                                      # ISO 7380 head
    db_=GDB[k_]
    wsh_ = cyl_n(pt_,n_,z_,3.0,db_-0.5,db_).cut(cyl_n(pt_,n_,z_,1.6,db_-1,db_+1))                    # O6 x 0.5 (DIN 433 small washer) on the trap floor
    nut_ = cq.Workplane(cq.Plane(origin=(pt_[0]+n_[0]*(db_-0.5),pt_[1]+n_[1]*(db_-0.5),z_),xDir=(0,0,1),normal=(-n_[0],-n_[1],0))).polygon(6,5.5/0.8660254).extrude(4.0).cut(cyl_n(pt_,n_,z_,1.5,db_-6,db_))   # M3 nyloc 5.5 AF x 4
    Lneed = (G_GAP+GUARD_T)-(db_-5.5)
    Lstd = min(l_ for l_ in (6,8,10,12,16,20,25,30,35,40) if l_>=Lneed); G_SCREW_L.append(Lstd)
    sh_ = cyl_n(pt_,n_,z_,1.5,G_GAP+GUARD_T-Lstd,G_GAP+GUARD_T)
    g_ins.append(spc_.union(wsh_)); g_scr.append(hd_.union(sh_)); g_nut.append(nut_)
print("guard through-hole path (mm):",[round(x,1) for x in GPATH],"screw lengths:",G_SCREW_L)

# ================= DRUM 7075-T6 + AR500 impactors =================
L = DRUM_X1-DRUM_X0; DR = DRUM_OD/2
drum = cylx(DR,DRUM_X0,L,0,0).faces(">X or <X").edges().chamfer(1.0)   # 2 ops on the NLX
drum = drum.cut(cylx(10.0,DRUM_X0-1,L+2,0,0))
for x0 in (DRUM_X0-0.1,DRUM_X1-BRG_W): drum = drum.cut(cylx(BRG_D/2,x0,BRG_W+0.1,0,0))
ix0 = DRUM_X0+(L-IMP_L)/2; bolt_x=[ix0+IMP_L/2-26,ix0+IMP_L/2,ix0+IMP_L/2+26]
def seat_cut(w):
    s = box(ix0-0.2,-IMP_W/2-0.1,DR-SEAT,IMP_L+0.4,IMP_W+0.2,10).edges("|Z").fillet(R_MIN)
    w = w.cut(s)
    for bx in bolt_x: w = w.cut(cylz(1.65,DR-SEAT-8,8.1,bx,0))
    return w
drum = seat_cut(drum)
drum = seat_cut(drum.rotate((0,0,0),(1,0,0),180))   # 2nd seat 180 deg opposite (also rotates the 1st; both end up symmetric)
drum = seat_cut(drum.rotate((0,0,0),(1,0,0),180)) if False else drum
for k in range(4):                                   # 4 x M2.5 tapped (O2.05), 7 deep, PCD 28, bolt-on pulley (clear of the O22 bearing seat by 2 mm)
    a=2*math.pi*k/4+math.pi/4
    drum = drum.cut(cylx(1.025,DRUM_X0-0.1,7.1,14*math.cos(a),14*math.sin(a)))
def make_imp():
    b = box(-IMP_L/2,-IMP_W/2,0,IMP_L,IMP_W,IMP_T).edges("|Z").fillet(R_MIN)
    b = b.faces(">Z").workplane(centerOption="CenterOfBoundBox").pushPoints([(-26,0),(0,0),(26,0)]).cboreHole(4.5,7.5,4.2)
    return b.translate((ix0+IMP_L/2,0,DR-SEAT))
imp1 = make_imp(); imp2 = imp1.rotate((0,0,0),(1,0,0),180)
# drum clocking: rotate drum, impactors (and their screws, pulley bolt holes) about the shaft axis X
clk = lambda w: w.rotate((0,0,0),(1,0,0),DRUM_CLOCK) if DRUM_CLOCK else w
drum = clk(drum); imp1 = clk(imp1); imp2 = clk(imp2)
def pulley(n,band_od,fl_od,x0,y,z,bore,holes=False):
    p = cylx(band_od/2,x0,PUL_T,y,z)
    p = p.union(cylx(fl_od/2,x0,1.0,y,z)).union(cylx(fl_od/2,x0+PUL_T-1.0,1.0,y,z))
    teeth = cq.Workplane("YZ").workplane(offset=x0+1.0).polarArray(band_od/2,0,360,n).circle(0.75).extrude(PUL_T-2.0).translate((0,y,z))
    p = p.cut(teeth).cut(cylx(bore/2,x0-1,PUL_T+2,y,z))
    if holes:
        for k in range(4):
            a=2*math.pi*k/4+math.pi/4
            p = p.cut(cylx(1.45,x0-1,PUL_T+2,y+14*math.cos(a),z+14*math.sin(a)))
    return p
dpul = clk(pulley(36,33.6,38.0,PX1,0,0,10.0,True))     # drum-side 36T HTD3M pulley (local frame), clocked with the drum
shaft = cylx(SHAFT_D/2,-66.5,133,0,0).faces(">X or <X").edges().chamfer(0.5)   # plain turned O8 h7, no grooves (set-screw locking rings clamp it)
brgs = [cylx(BRG_D/2,x0,BRG_W,0,0,SHAFT_D/2) for x0 in (DRUM_X0,DRUM_X1-BRG_W)]
rings = [cylx(8.0,x0,5.0,0,0,SHAFT_D/2) for x0 in (-66.0,61.0)]   # JLCMC set-screw locking rings, bore 8, 5 wide, outside the arms
washers= [cylx(7.0,x0,1.0,0,0,SHAFT_D/2+0.1) for x0 in (PX1-1.0,DRUM_X1)]
place = lambda w: w.translate((0,YD,ZD))

# ================= bought parts (envelopes) =================
gm=[];gshaft=[];wheels=[];hubs=[]
for sx in (-1,1):
    gm.append(cylx(12.0,9.0 if sx>0 else -49.0,40,0,ZW))
    gshaft.append(cylx(3.0,49.0 if sx>0 else -67.6,18.6,0,ZW))
    wx = WHEEL_XC-WHEEL_T/2 if sx>0 else -WHEEL_XC-WHEEL_T/2
    tire = cylx(WHEEL_D/2,wx,WHEEL_T,0,ZW,16.0).faces(">X or <X").edges().fillet(1.6)
    core = cylx(16.0,wx+2.1,6.0,0,ZW,7.0)
    for k in range(6):
        a=2*math.pi*k/6; core = core.cut(cylx(3.0,wx,WHEEL_T,11.5*math.cos(a),ZW+11.5*math.sin(a)))
    wheels.append(tire.union(core))
    hubs.append(cylx(7.0,wx+1.0,8.2,0,ZW,3.0))
wmotor = cylx(WM_D/2,RIB_X0+RIB_T,WM_L,YM,WM_Z).faces(">X").edges().fillet(1.0)
wmshaft = cylx(2.5,PX1,(RIB_X0+RIB_T)-PX1+1,YM,WM_Z)
mpul = pulley(18,16.4,21.0,PX1,YM,WM_Z,5.0)
batt = box(-46.5,-46,FLOOR,63,21,30).edges().fillet(1.5)   # GNB 4S 650 mAh 120C HV XT30: 63 L x 21 W x 30 H (was GNB 4S 450: 64 x 18 x 26 at y -43)
esc_d = box(8,16,FLOOR,26,22,8).edges().fillet(0.8)
esc_w = box(10,18,FLOOR+9,22,13,6).edges().fillet(0.8)
rx = box(RX_X0,RX_Y0,FLOOR+1.5,RX_W,RX_L,RX_H).edges().fillet(0.6)
sw = box(24,-43,FLOOR,10,8,10).edges().fillet(0.8)
stand = [cq.Workplane("XY").circle(2.3).extrude(INS_L).faces(">Z").workplane().hole(3.0,INS_L).translate((x,y,H-INS_DEEP+0.5)) for (x,y) in LS]   # M3 heat-set brass inserts
lscrews = []
for (x,y) in LS:   # ISO 7380 M3x6 button head: O5.7 x 1.65 head, 6 mm under head
    head = cq.Workplane("XY").circle(2.85).extrude(1.65).faces(">Z").edges().fillet(0.7).translate((x,y,H+LID_T))
    lscrews.append(head.union(cylz(1.5,H+LID_T-6.0,6.0,x,y)))
iscrews = []
for s,(rot) in ((1,0),(-1,180)):
    for bx in bolt_x:
        sc = cylz(3.5,DR-SEAT+IMP_T-4.2,4.0,bx,0).union(cylz(2.0,DR-SEAT+IMP_T-4.2-10.0,10.0,bx,0))   # M4x10 12.9 SHCS
        iscrews.append(clk(sc if rot==0 else sc.rotate((0,0,0),(1,0,0),180)))
# belt = outer hull - inner hull (tangent-line loop)
def hull(R1,R2,x0,wid):
    p1=cq.Vector(0,YD,ZD); p2=cq.Vector(0,YM,WM_Z); d=p1-p2; Lc=d.Length; u=d.normalized(); n=cq.Vector(0,-u.z,u.y)
    s=(R1-R2)/Lc; c=math.sqrt(1-s*s)
    res=cylx(R1,x0,wid,YD,ZD).union(cylx(R2,x0,wid,YM,WM_Z))
    for sg in (1,-1):
        nn=n*(c*sg)+u*s; q1=p1+nn*R1; q2=p2+nn*R2
        res=res.union(cq.Workplane("YZ").polyline([(q1.y,q1.z),(q2.y,q2.z),(p2.y,p2.z),(p1.y,p1.z)]).close().extrude(wid).translate((x0,0,0)))
    return res
BT=1.6
belt = hull(16.8+BT,8.2+BT,-47.0,9.0).cut(hull(16.8,8.2,-48.0,11.0))

# ================= checks, mass, exports =================
def vol(w): return w.val().Volume()/1000.0
def inter(a,b): return a.intersect(b).val().Volume() if a.intersect(b).vals() else 0.0
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir
def Ix(w,rho):
    p=GProp_GProps(); BRepGProp.VolumeProperties_s(w.val().wrapped,p)
    return p.MomentOfInertia(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)))*rho*1e-15
RHO=dict(uhmw=0.94,ti64=4.43,al=2.81,steel=7.85,alp=2.70)
mass = {"chassis_UHMW":vol(chassis)*RHO["uhmw"],"lid_Ti6Al4V":vol(lid)*RHO["ti64"],"drum_7075":vol(drum)*RHO["al"],
        "impactors_AR500_x2":(vol(imp1)+vol(imp2))*RHO["steel"],"shaft_8mm_steel":vol(shaft)*RHO["steel"],
        "guard_Ti6Al4V":vol(guard)*RHO["ti64"],"pulley_36T":vol(dpul)*RHO["alp"],"pulley_18T":vol(mpul)*RHO["alp"],"impactor_screws_x6":sum(vol(s) for s in iscrews)*RHO["steel"]}
J = Ix(drum,2810)+Ix(imp1,7850)+Ix(imp2,7850)+Ix(dpul,2700)+sum(Ix(s,7850) for s in iscrews)
json.dump(dict(mass_g=mass,J_kgm2=J,YM=YM,drum_tip_r_mm=DR-SEAT+IMP_T),open(OUT+"/massprops.json","w"),indent=1)
# interference report
placed = {"drum":place(drum),"imp1":place(imp1),"imp2":place(imp2),"dpul":place(dpul),"shaft":place(shaft),"brg0":place(brgs[0]),"brg1":place(brgs[1])}
bad=[]
for nm,w in list(placed.items())+[("lid",lid),("gm0",gm[0]),("gm1",gm[1]),("wheel0",wheels[0]),("wheel1",wheels[1]),("wmotor",wmotor),("mpul",mpul),("batt",batt),("esc_d",esc_d),("esc_w",esc_w),("rx",rx),("sw",sw),("belt",belt)]:
    v=inter(chassis,w)
    if v>0.5: bad.append((nm,round(v,1)))
for nm,w in placed.items():
    if nm not in("shaft","brg0","brg1"):
        v=inter(w,belt)
        if v>0.5: bad.append((nm+"~belt",round(v,1)))
allp={**placed,"gm0":gm[0],"gm1":gm[1],"wmotor":wmotor,"mpul":mpul,"batt":batt,"esc_d":esc_d,"esc_w":esc_w,"rx":rx,"sw":sw,"belt":belt,"wheel0":wheels[0],"wheel1":wheels[1],"lid":lid}
for i,s_ in enumerate(lscrews): allp["ls%d"%i]=s_
for i,s_ in enumerate(stand): allp["ins%d"%i]=s_
for i,s_ in enumerate(rings): allp["ring%d"%i]=place(s_)
for i,s_ in enumerate(washers): allp["wash%d"%i]=place(s_)
for i,s_ in enumerate(iscrews): allp["is%d"%i]=place(s_)
nm_=list(allp); pairs=[]
for i in range(len(nm_)):
    for j in range(i+1,len(nm_)):
        a_,b_=nm_[i],nm_[j]
        if {a_,b_}<= {"shaft","brg0","brg1"} or (a_=="shaft" and b_.startswith(("brg","ring","wash"))) or (b_=="shaft" and a_.startswith(("brg","ring","wash"))): continue
        v=inter(allp[a_],allp[b_])
        if v>0.5: pairs.append((a_,b_,round(v,1)))
print("PAIR INTERFERENCE:",pairs)
# ---- guard checks ----
gv=guard.val(); gbad=[]
for nm,w in list(allp.items())+[("chassis",chassis)]:
    v=inter(guard,w)
    if v>0.01: gbad.append((nm,round(v,2)))
GHW=[]
for i,(a_,b_,c_) in enumerate(zip(g_ins,g_scr,g_nut)):
    for hn,hw in (("spc",a_),("scr",b_),("nut",c_)):
        for nm,w in list(allp.items())+[("chassis",chassis)]:
            v=inter(w,hw)
            if v>0.01 and not (nm=="guard"): GHW.append(("g_%s%d~%s"%(hn,i,nm),round(v,2)))
print("GUARD HARDWARE interference (>0.01 mm3):",GHW)
armL=box(-61,40,0,12,70,52); armR=box(49,40,0,12,70,52)
gd={"wheel0":gv.distance(wheels[0].val()),"wheel1":gv.distance(wheels[1].val()),"lid":gv.distance(lid.val()),"drum":gv.distance(placed["drum"].val()),
    "imp1":gv.distance(placed["imp1"].val()),"imp2":gv.distance(placed["imp2"].val()),"drum_pulley":gv.distance(placed["dpul"].val()),
    "belt":gv.distance(belt.val()),"arm_L":gv.distance(armL.val()),"arm_R":gv.distance(armR.val()),"ring0":gv.distance(allp["ring0"].val()),"ring1":gv.distance(allp["ring1"].val())}
gbb=gv.BoundingBox()
print("GUARD t=%.3f mass=%.1f g vol=%.2f cm3 bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f valid=%s solids=%d"%(GUARD_T,vol(guard)*RHO["ti64"],vol(guard),gbb.xmin,gbb.xmax,gbb.ymin,gbb.ymax,gbb.zmin,gbb.zmax,gv.isValid(),len(gv.Solids())))
print("GUARD interference (>0.01 mm3):",gbad)
print("GUARD min distances mm:",{k:round(v,2) for k,v in gd.items()})
print("ground clearance (guard bottom z=%.2f vs tyre bottom z=%.3f): %.2f mm"%(G_Z0,ZW-WHEEL_D/2,G_Z0-(ZW-WHEEL_D/2)))
print("FLAT",json.dumps({k:(round(v,3) if not isinstance(v,list) else [round(x,3) for x in v]) for k,v in GFL.items()}))
print("INTERFERENCE (chassis vs parts, >0.5 mm3):",bad)
print("DRUM_CLOCK deg:",DRUM_CLOCK)
print("lid~chassis:",round(inter(chassis,lid),3)," chassis solids:",len(chassis.val().Solids())," valid:",chassis.val().isValid())
print(json.dumps(dict(mass=mass,J=J,YM=YM)))
exp=lambda w,f: cq.exporters.export(w,P(OUT,f))
HOLES=[]
def _h(name,grp,p0,u,r,p_end=None): HOLES.append(dict(name=name,group=grp,p0=list(p0),u=list(u),r=r))
for dy in (-8,8):
    for dz in (-8,8): _h("wm_mount_y%+d_z%+d"%(dy,dz),"weapon motor mount O4.5",(-50.0,YM+dy,WM_Z+dz),(1,0,0),2.25)
_h("wm_pilot_O12","weapon motor pilot O12",(-50.0,YM,WM_Z),(1,0,0),6.0)
for sx in (1,-1):
    xc = 52.5 if sx>0 else -52.5
    _h("gm_shaft_%s"%("R" if sx>0 else "L"),"gearmotor shaft O10",(xc,0,ZW),(1,0,0),5.0)
    for dy in (-9,9):
        for dz in (-9,9): _h("gm_mount_%s_y%+d_z%+d"%("R" if sx>0 else "L",dy,dz),"gearmotor mount O3.4",(xc,dy,ZW+dz),(1,0,0),1.7)
    _h("drum_shaft_arm_%s"%("R" if sx>0 else "L"),"drum shaft hole O8.05",(sx*55.0,YD,ZD),(1,0,0),SHAFT_D/2+0.05)
for i,(x,y) in enumerate(LS): _h("lid_insert_%d"%i,"lid insert O4.0 x 11.5 (insert 5.5 at top)",(x,y,H-INS_DEEP+1.0),(0,0,1),INS_D/2)
_h("corner_relief_O6","corner relief O6.35",(RIB_X0+RIB_T,43.0,20.0),(0,0,1),3.175)
for k_,(nm_,sx_,z_,pt_,n_) in enumerate(guard_pts()):
    _h("guard_hole_%s_%s_z%.1f"%(nm_,"R" if sx_>0 else "L",z_),"guard through-bolt O3.4 (45 deg face normal)",(pt_[0]-n_[0]*1.0,pt_[1]-n_[1]*1.0,z_),(n_[0],n_[1],0),GHOLE_D/2)
json.dump(HOLES,open(P(OUT,"holes.json"),"w"),indent=1)
exp(chassis,"chassis_uhmw.step"); exp(chassis_fit,"chassis_uhmw_fit_reference_handholes.step"); exp(lid,"lid_ti64_0p063in.step"); exp(drum,"drum_7075.step"); exp(imp1.translate((-ix0-IMP_L/2,0,0)),"impactor_ar500.step"); exp(shaft,"drum_shaft_8mm.step")
cq.exporters.export(lid_flat.section(LID_T/2),P(OUT,"lid_ti64_0p063in.dxf"))
exp(guard,"guard_ti64_%s.step"%GUARD_TAG)
import ezdxf
def guard_dxf(path):
    f=GFL; Lt=2*f["end"]; Hh=f["width"]; c=Lt/2
    d=ezdxf.new("R2010"); d.units=4; m=d.modelspace()
    d.layers.add("CUT",color=7); d.layers.add("BEND",color=1,linetype="DASHED"); d.layers.add("NOTES",color=3)
    m.add_lwpolyline([(0,0),(Lt,0),(Lt,Hh),(0,Hh)],close=True,dxfattribs={"layer":"CUT"})
    for (nm_,sx_,z_,pt_,n_) in guard_pts():
        u = f["hole_rear"] if nm_=="rear" else f["hole_front"]
        m.add_circle((c+sx_*u, z_-G_Z0),GHOLE_D/2,dxfattribs={"layer":"CUT"})
    for ub in f["bends"]:
        for sg in (1,-1): m.add_line((c+sg*ub,-4),(c+sg*ub,Hh+4),dxfattribs={"layer":"BEND"})
    m.add_text("Ti-6Al-4V sheet %.3f mm (%.3f in); flat %.2f x %.2f mm"%(f["t"],f["t"]/25.4,Lt,Hh),height=3,dxfattribs={"layer":"NOTES"}).set_placement((0,-14))
    m.add_text("6 bends, all 45 deg, same direction, inside radius %.2f mm (4.5 t) on the chassis side; k-factor %.2f; bend allowance %.2f mm; setback %.2f mm"%(f["rin"],f["K"],f["BA"],f["T"]),height=2.5,dxfattribs={"layer":"NOTES"}).set_placement((0,-20))
    m.add_text("8 x O3.4 clearance for M3 ISO 7380 button head; hole centres: rear 8.5 and 23.0, front 16.4 and 32.0 mm from the bottom edge. Dashed = bend centre lines (mid bend zone)",height=2.5,dxfattribs={"layer":"NOTES"}).set_placement((0,-25))
    d.saveas(path)
guard_dxf(P(OUT,"guard_ti64_%s_flat.dxf"%GUARD_TAG))
print("flat length %.2f x %.2f mm"%(2*GFL["end"],GFL["width"]))
mats = {}
def add(name,w,mat): mats[name]=(w,mat)
add("chassis",chassis_fit,"uhmw")   # assembly shows the hand-drilled guard holes/traps + bolts for fit reference; chassis_uhmw.step is machining-only
add("lid",lid,"ti")
add("drum",place(drum),"drum"); add("imp1",place(imp1),"steel"); add("imp2",place(imp2),"steel")
add("drum_pulley",place(dpul),"drum"); add("shaft",place(shaft),"steel")
for i,b in enumerate(brgs): add(f"bearing{i}",place(b),"steel")
for i,b in enumerate(rings): add(f"ring{i}",place(b),"steel")
for i,b in enumerate(washers): add(f"washer{i}",place(b),"steel")
for i,s in enumerate(iscrews): add(f"imp_screw{i}",place(s),"steel")
for i in range(2): add(f"gearmotor{i}",gm[i],"motor"); add(f"gshaft{i}",gshaft[i],"steel"); add(f"wheel{i}",wheels[i],"rubber"); add(f"hub{i}",hubs[i],"gold")
add("weapon_motor",wmotor,"red"); add("weapon_shaft",wmshaft,"steel"); add("motor_pulley",mpul,"drum"); add("belt",belt,"rubber")
add("battery",batt,"blue"); add("drive_esc",esc_d,"pcb"); add("weapon_esc",esc_w,"pcb"); add("receiver",rx,"dark"); add("switch",sw,"silver")
for i,s in enumerate(stand): add(f"standoff{i}",s,"brass")
for i,s in enumerate(lscrews): add(f"lid_screw{i}",s,"steel")
add("guard",guard,"ti")
for i,s in enumerate(g_ins): add(f"guard_spacer{i}",s,"steel")
for i,s in enumerate(g_nut): add(f"guard_nut{i}",s,"steel")
for i,s in enumerate(g_scr): add(f"guard_screw{i}",s,"steel")
asm=cq.Assembly(name="beetle_drum")
COL=dict(uhmw=(.95,.38,.05),ti=(.55,.56,.58),drum=(1,.78,.05),steel=(.6,.62,.66),motor=(.25,.26,.3),rubber=(.04,.04,.04),gold=(.85,.65,.2),red=(.75,.1,.08),blue=(.1,.25,.8),pcb=(.1,.45,.25),dark=(.12,.12,.14),silver=(.8,.8,.82),brass=(.8,.6,.2))
for nm,(w,m) in mats.items(): asm.add(w,name=nm,color=cq.Color(*COL[m]))
asm.save(P(OUT,"beetle_drum_assembly.step"))
man={}
for nm,(w,m) in mats.items():
    cq.exporters.export(w,P(STL,nm+".stl"),tolerance=0.03,angularTolerance=0.1)
    man[nm]=m
json.dump(man,open(P(STL,"manifest.json"),"w"))
print("done parts",len(man))
