
# 3 lb drum beetle - parametric CadQuery model (mm).  v2: clean chassis + STL export for renderer
import cadquery as cq, math, json, os, sys
OUT="/workspace/battlebot/out_files"; STL=OUT+"/stl"; os.makedirs(STL,exist_ok=True)
P=os.path.join
# ---------------- parameters ----------------
W,D,H,CH = 140.0,100.0,38.0,15.0      # octagon body 1.4:1, 38 mm tall
FLOOR,WALL,R_MIN = 3.2,6.0,3.0         # floor, wall, min internal corner radius (O6 end mill)
CAV_X,CAV_Y = 49.0,44.0                # cavity half sizes (6 mm outer wall at front/back)
POCK_X0,POCK_Y,POCK_L = 55.0,34.0,16.0 # wheel pocket: inner wall at |x|=55 (6 mm wall), 68 long
WHEEL_D,WHEEL_T,WHEEL_XC = 44.45,10.2,62.5
ZW = H/2
ARM_IN,ARM_T,ARM_H = 51.0,10.0,52.0
YD,ZD = 90.0,31.0                      # drum axis (y,z)
DRUM_OD,PUL_T = 46.0,11.0
PX1 = -48.5; DRUM_X0 = PX1+PUL_T; DRUM_X1 = 48.5   # pulley -48.5..-37.5, drum -37.5..48.5
BRG_D,BRG_W,SHAFT_D = 22.0,7.0,8.0
IMP_W,IMP_T,IMP_L,SEAT = 12.0,8.0,80.0,3.0
WM_D,WM_L,WM_Z = 28.0,36.0,17.4
C_BELT = 63.9
YM = YD - math.sqrt(C_BELT**2-(ZD-WM_Z)**2)
LID_T = 1.6                            # 0.063 in
RIB_X0 = -36.5
LS = [(-55.5,-39.5),(55.5,-39.5),(42.3,37.3),(0.0,-18.0)]   # lid screws: 2 rear corner bosses, front-right boss, centre-brace boss
RX_X0,RX_Y0,RX_W,RX_L,RX_H = 23.0,-30.0,25.0,11.0,5.0       # Flysky FS2A footprint (owned)
DRUM_CLOCK = float(os.environ.get('DRUM_CLOCK','90'))   # deg: rotation of drum + impactors (+screws, pulley) about the drum-shaft axis; 0 = impactors top/bottom, 90 = front/back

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
body = body.faces(">Z").edges().chamfer(1.0).faces("<Z").edges().chamfer(1.0)
def make_arm(sx):
    x0 = ARM_IN if sx>0 else -(ARM_IN+ARM_T)
    a = cq.Workplane("YZ").polyline([(40,0),(104,0),(110,6),(110,32),(92,52),(40,52)]).close().extrude(ARM_T).translate((x0,0,0))
    try: a = a.edges("not(<Y)").chamfer(1.0)
    except Exception as e: print("arm chamfer skipped",e)
    bx = (ARM_IN+ARM_T) if sx>0 else -(ARM_IN+ARM_T+3.0)
    boss = cylx(10.0,bx,3.0,YD,ZD)
    boss = boss.faces(">X" if sx>0 else "<X").edges().chamfer(0.8)
    return a.union(boss)
for sx in (-1,1): body = body.union(make_arm(sx))
cav = box(-CAV_X,-CAV_Y,FLOOR,2*CAV_X,2*CAV_Y,H).edges("|Z").fillet(R_MIN)
body = body.cut(cav)
for sx in (-1,1):                      # wheel pockets, R3 internal corners
    pk = box(0,-POCK_Y,-1,POCK_L,2*POCK_Y,H+2).edges("|Z").fillet(R_MIN).translate((POCK_X0 if sx>0 else -POCK_X0-POCK_L,0,0))
    body = body.cut(pk)
for sx in (-1,1):                      # triangular gusset ribs in the pocket corners
    for sy in (-1,1):
        tri = cq.Workplane("XY").polyline([(sx*POCK_X0,sy*POCK_Y),(sx*POCK_X0,sy*25.0),(sx*66.0,sy*POCK_Y)]).close().extrude(H)
        body = body.union(tri)
# bosses: front-right inner-corner boss and centre-brace boss, centre brace + motor mount plates
body = body.union(cylz(6.5,FLOOR,H-FLOOR,LS[2][0],LS[2][1]))
brace = box(-2,-24,FLOOR,4,36.8,H-FLOOR).union(box(-9,-12.8,FLOOR,18,25.6,H-FLOOR))
body = body.union(brace).union(cylz(6.0,FLOOR,H-FLOOR,LS[3][0],LS[3][1]))
# weapon-motor rib (slotted for belt tension), joins the front wall
body = body.union(box(RIB_X0,14.0,FLOOR,4,31.0,H-FLOOR))
rel=[]
for (x,y) in [(RIB_X0,44.0),(-9.0,-12.8),(9.0,-12.8)]:
    try:
        body = body.edges(cq.selectors.BoxSelector((x-0.3,y-0.3,FLOOR+2),(x+0.3,y+0.3,H-2))).edges("|Z").fillet(R_MIN); rel.append((x,y))
    except Exception as e: print("junction fillet skipped at",(x,y))
print("junction fillets R3 at",rel)
# drive gearmotor mounting: O10 shaft hole + 4xM3 clearance on 18 mm square, motor rear bolts into plate
for sx in (-1,1):
    x0 = 47.5 if sx>0 else -57.5
    body = body.cut(cylx(5.0,x0,10,0,ZW))
    for dy in (-9,9):
        for dz in (-9,9):
            body = body.cut(cylx(1.7,x0,10,dy,ZW+dz))
            body = body.cut(cylx(1.25,(3.0 if sx>0 else -9.0),6,dy,ZW+dz))
body = body.cut(cq.Workplane("YZ").slot2D(16,12,0).extrude(6).translate((RIB_X0-1,YM,WM_Z)))   # motor pilot slot
body = body.cut(box(-49,43,6.5,12,9,H))                       # belt notch in front wall (open to top)
body = body.cut(cylx(SHAFT_D/2+0.05,-80,160,YD,ZD))           # drum shaft hole through arms/bosses
for (x,y) in LS:                                               # O6 standoff bores (brass hex M3 standoff pressed in)
    body = body.cut(cylz(3.0,H-8,9,x,y))
# receiver pocket: low rail frame, footprint +1 mm clearance each side, 4 mm wire notches
rails = box(RX_X0-4,RX_Y0-4,FLOOR,RX_W+8,RX_L+8,4.0).cut(box(RX_X0-1,RX_Y0-1,FLOOR-1,RX_W+2,RX_L+2,6.0))
for wy in (RX_Y0-4,RX_Y0+RX_L+1):
    rails = rails.cut(box(RX_X0+RX_W/2-2,wy,FLOOR+1.0,4.0,3.0,6.0))
body = body.union(rails)
chassis = body.clean()

# ================= LID: Ti-6Al-4V 0.063 in =================
def lid_blank(csk):
    l = cq.Workplane("XY").polyline(oct_pts(W-2.4,D-2.4,CH-0.7)).close().extrude(LID_T).edges("|Z").fillet(2.0)
    for sx in (-1,1):
        n = box(0,-25.5,-1,20,51,LID_T+2).edges("|Z").fillet(R_MIN).translate((POCK_X0 if sx>0 else -POCK_X0-20,0,0))   # around the wheels
        l = l.cut(n)
        a = box(50.5,39.5,-1,30,30,LID_T+2).translate((0 if sx>0 else -131.0,0,0))                                      # around the arms
        l = l.cut(a)
    l = l.cut(box(-49,41,-1,12,12,LID_T+2).edges("|Z").fillet(R_MIN))       # belt notch
    l = l.cut(cylz(4.0,-1,LID_T+2,29,-39))                                    # switch access O8
    if csk: l = l.faces(">Z").workplane(centerOption="ProjectedOrigin",origin=(0,0,0)).pushPoints(LS).cskHole(3.4,6.2,90)
    else:   l = l.cut(cq.Workplane("XY").pushPoints(LS).circle(1.7).extrude(LID_T+2).translate((0,0,-1)))
    return l
lid_flat = lid_blank(False); lid0 = lid_blank(True)
lid = lid0.translate((0,0,H))

# ================= DRUM 7075-T6 + AR500 impactors =================
L = DRUM_X1-DRUM_X0; DR = DRUM_OD/2
drum = cylx(DR,DRUM_X0,L,0,0).faces(">X or <X").edges().chamfer(1.0)
drum = drum.cut(cylx(10.0,DRUM_X0-1,L+2,0,0))
for x0 in (DRUM_X0-0.1,DRUM_X1-BRG_W): drum = drum.cut(cylx(BRG_D/2,x0,BRG_W+0.1,0,0))
ix0 = DRUM_X0+(L-IMP_L)/2; bolt_x=[ix0+12,ix0+IMP_L/2,ix0+IMP_L-12]
def seat_cut(w):
    s = box(ix0-0.2,-IMP_W/2-0.1,DR-SEAT,IMP_L+0.4,IMP_W+0.2,10).edges("|Z").fillet(R_MIN)
    w = w.cut(s)
    for bx in bolt_x: w = w.cut(cylz(1.65,DR-SEAT-8,8.1,bx,0))
    return w
drum = seat_cut(drum)
drum = seat_cut(drum.rotate((0,0,0),(1,0,0),180))   # 2nd seat 180 deg opposite (also rotates the 1st; both end up symmetric)
drum = seat_cut(drum.rotate((0,0,0),(1,0,0),180)) if False else drum
for k in range(3):                                   # pulley bolt holes M3 tap, PCD 28
    a=2*math.pi*k/3+math.pi/6
    drum = drum.cut(cylx(1.25,DRUM_X0-0.1,8,14*math.cos(a),14*math.sin(a)))
def make_imp():
    b = box(-IMP_L/2,-IMP_W/2,0,IMP_L,IMP_W,IMP_T).edges("|Z").fillet(R_MIN)
    b = b.faces(">Z").edges().chamfer(1.0)
    b = b.faces(">Z").workplane(centerOption="CenterOfBoundBox").pushPoints([(-28,0),(0,0),(28,0)]).cboreHole(4.5,7.5,4.2)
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
        for k in range(3):
            a=2*math.pi*k/3+math.pi/6
            p = p.cut(cylx(1.7,x0-1,PUL_T+2,y+14*math.cos(a),z+14*math.sin(a)))
    return p
dpul = clk(pulley(36,33.6,38.0,PX1,0,0,10.0,True))     # drum-side 36T HTD3M pulley (local frame), clocked with the drum
shaft = cylx(SHAFT_D/2,-70,140,0,0).faces(">X or <X").edges().chamfer(0.5)
brgs = [cylx(BRG_D/2,x0,BRG_W,0,0,SHAFT_D/2) for x0 in (DRUM_X0,DRUM_X1-BRG_W)]
rings = [cylx(8.0,x0,5.0,0,0,SHAFT_D/2) for x0 in (-69.0,64.0)]
washers= [cylx(7.0,x0,1.0,0,0,SHAFT_D/2) for x0 in (DRUM_X0-11.0-1.0,DRUM_X1)]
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
wmotor = cylx(WM_D/2,RIB_X0+4,WM_L,YM,WM_Z).faces(">X").edges().fillet(1.0)
wmshaft = cylx(2.5,PX1,(RIB_X0+4)-PX1+1,YM,WM_Z)
mpul = pulley(18,16.4,21.0,PX1,YM,WM_Z,5.0)
batt = box(-47,-43,FLOOR,64,18,26).edges().fillet(1.5)
esc_d = box(8,16,FLOOR,26,22,8).edges().fillet(0.8)
esc_w = box(10,18,FLOOR+9,22,13,6).edges().fillet(0.8)
rx = box(RX_X0,RX_Y0,FLOOR+1.5,RX_W,RX_L,RX_H).edges().fillet(0.6)
sw = box(24,-43,FLOOR,10,8,10).edges().fillet(0.8)
stand = [cq.Workplane("XY").polygon(6,6.35).extrude(8).faces(">Z").workplane().hole(2.5,7).translate((x,y,H-8)) for (x,y) in LS]
lscrews = []
for (x,y) in LS:
    head = cq.Workplane("XY").circle(1.5).workplane(offset=1.5).circle(3.0).loft().translate((x,y,H+LID_T-0.1-1.5))
    lscrews.append(head.union(cylz(1.5,H-6.5,6.5+LID_T-1.4,x,y)))
iscrews = []
for s,(rot) in ((1,0),(-1,180)):
    for bx in bolt_x:
        sc = cylz(3.5,DR-SEAT+IMP_T-4.2+0.2,4.0,bx,0).union(cylz(2.0,DR-SEAT-8,8.0,bx,0))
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
belt = hull(16.8+BT,8.2+BT,-47.5,9.0).cut(hull(16.8,8.2,-48.5,11.0))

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
        "pulley_36T":vol(dpul)*RHO["alp"],"pulley_18T":vol(mpul)*RHO["alp"],"impactor_screws_x6":sum(vol(s) for s in iscrews)*RHO["steel"]}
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
for a,b in (("batt","esc_d"),("wmotor","esc_d"),("wmotor","gm0"),("rx","esc_d")):
    pass
print("INTERFERENCE (chassis vs parts, >0.5 mm3):",bad)
print("DRUM_CLOCK deg:",DRUM_CLOCK)
print("lid~chassis:",round(inter(chassis,lid),3)," chassis solids:",len(chassis.val().Solids())," valid:",chassis.val().isValid())
print(json.dumps(dict(mass=mass,J=J,YM=YM)))
exp=lambda w,f: cq.exporters.export(w,P(OUT,f))
exp(chassis,"chassis_uhmw.step"); exp(lid,"lid_ti64_0p063in.step"); exp(drum,"drum_7075.step"); exp(imp1.translate((-ix0-IMP_L/2,0,0)),"impactor_ar500.step"); exp(shaft,"drum_shaft_8mm.step")
cq.exporters.export(lid_flat.section(LID_T/2),P(OUT,"lid_ti64_0p063in.dxf"))
mats = {}
def add(name,w,mat): mats[name]=(w,mat)
add("chassis",chassis,"uhmw"); add("lid",lid,"ti")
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
