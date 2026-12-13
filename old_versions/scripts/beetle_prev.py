
import cadquery as cq, math, json, os
OUT="/workspace/battlebot/out_files"; os.makedirs(OUT, exist_ok=True)
# ---------------- parameters (mm) ----------------
W,D,H = 140.0, 100.0, 38.0      # chassis body: width (X), depth (Y), height (Z)
CH = 15.0                        # plan-view corner chamfer
FLOOR = 3.2                      # 1/8 in floor
WALL = 6.0
WHEEL_D, WHEEL_T = 44.45, 10.2   # Repeat 1.75in rubber flex wheel
POCK_X0, POCK_Y = 55.0, 31.0     # wheel pocket from x=+-55 to edge, y +-31
CAV_X, CAV_Y = 49.0, 44.0        # internal cavity half sizes
ARM_IN, ARM_T, ARM_H = 51.0, 10.0, 52.0
DRUM_OD, DRUM_X0, DRUM_X1 = 46.0, -39.0, 50.0
YD, ZD = 90.0, 31.0              # drum axis
PUL_T = 11.0; PUL_OD = 33.6      # 36T HTD3M pulley (PD 34.38)
MPUL_OD = 16.4                   # 18T HTD3M motor pulley (PD 17.19)
BRG_D, BRG_W, SHAFT_D = 22.0, 7.0, 8.0   # 608 bearing / 8 mm shaft
IMP_W, IMP_T, IMP_L, SEAT = 12.0, 8.0, 80.0, 3.0
ZW = H/2                          # wheel / gearmotor axis height
WM_D, WM_L, WM_Z = 28.0, 36.0, 17.0      # 2836 weapon motor
C_BELT = 63.9                     # centre distance for 210-3M (70T) belt, 18T:36T
YM = YD - math.sqrt(C_BELT**2 - (ZD-WM_Z)**2)
LID_T = 1.27                      # 0.050 in Ti-6Al-4V
BOSS = [(sx*41.0, sy*36.0) for sx in (-1,1) for sy in (-1,1)]

def plan_outline(w,d,c):
    x,y=w/2,d/2
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]

# ---------------- chassis: one UHMW block ----------------
body = cq.Workplane("XY").polyline(plan_outline(W,D,CH)).close().extrude(H)
arm_prof = lambda: (cq.Workplane("YZ").polyline([(D/2-6,0),(YD+20,0),(YD+20,ARM_H-18),(YD+2,ARM_H),(D/2-6,ARM_H)]).close())
for sx in (-1,1):
    x0 = ARM_IN if sx>0 else -(ARM_IN+ARM_T)
    arm = arm_prof().extrude(ARM_T).translate((x0,0,0))
    body = body.union(arm)
# cavity
body = body.cut(cq.Workplane("XY").box(2*CAV_X,2*CAV_Y,H,centered=(True,True,False)).translate((0,0,FLOOR)))
# wheel pockets (open to the side, top and bottom)
for sx in (-1,1):
    body = body.cut(cq.Workplane("XY").box(30,2*POCK_Y,H+2,centered=(False,True,False)).translate((sx*POCK_X0 if sx>0 else -POCK_X0-30,0,-1)))
# corner gussets with lid bosses
for (bx,by) in BOSS:
    sx,sy = math.copysign(1,bx), math.copysign(1,by)
    cx,cy = sx*CAV_X, sy*CAV_Y
    tri = cq.Workplane("XY").polyline([(cx,cy),(cx-sx*16,cy),(cx,cy-sy*16)]).close().extrude(H-FLOOR).translate((0,0,FLOOR))
    boss = cq.Workplane("XY").circle(5.5).extrude(H-FLOOR).translate((bx,by,FLOOR))
    body = body.union(tri).union(boss)
    body = body.cut(cq.Workplane("XY").circle(1.7).extrude(H+2).translate((bx,by,-1)))
    body = body.cut(cq.Workplane("XY").polygon(6, 5.5/math.cos(math.pi/6)).extrude(10).translate((bx,by,H-10)))  # brass standoff pocket from top
# centre brace wall between drive motors
body = body.union(cq.Workplane("XY").box(4,32,H-FLOOR,centered=(True,True,False)).translate((0,0,FLOOR)))
# gearmotor mount holes in side walls (shaft + 4x M3 on 18 mm square - CONFIRM vs Repeat STEP)
for sx in (-1,1):
    wall_x = sx*(CAV_X+3)
    body = body.cut(cq.Workplane("YZ").circle(5.0).extrude(10).translate((wall_x-5,0,ZW)))
    for dy in (-9,9):
        for dz in (-9,9):
            body = body.cut(cq.Workplane("YZ").circle(1.7).extrude(10).translate((wall_x-5,dy,ZW+dz)))
# weapon-motor mount rib (slotted holes for belt tension)
RIB_X0 = -37.0
body = body.union(cq.Workplane("XY").box(4,34,H-FLOOR,centered=(False,True,False)).translate((RIB_X0,YM,FLOOR)))
body = body.cut(cq.Workplane("YZ").slot2D(16,12,0).extrude(6).translate((RIB_X0-1,YM,WM_Z)))
# belt slot through front wall
body = body.cut(cq.Workplane("XY").box(12.5,10,H,centered=(False,False,False)).translate((-50.5,CAV_Y-1,6)))
# drum shaft holes through arms
body = body.cut(cq.Workplane("YZ").circle(SHAFT_D/2+0.05).extrude(200).translate((-100,YD,ZD)))
chassis = body

# ---------------- lid: Ti-6Al-4V flat plate ----------------
lid2d = cq.Workplane("XY").polyline(plan_outline(W,D,CH)).close().extrude(LID_T)
for sx in (-1,1):
    lid2d = lid2d.cut(cq.Workplane("XY").box(30,2*(POCK_Y+2),10,centered=(False,True,True)).translate((54 if sx>0 else -84,0,0)))
for (bx,by) in BOSS:
    lid2d = lid2d.cut(cq.Workplane("XY").circle(1.7).extrude(10).translate((bx,by,-1)))
lid2d = lid2d.cut(cq.Workplane("XY").circle(4.0).extrude(10).translate((41,-36,-1)))   # switch access
lid2d = lid2d.cut(cq.Workplane("XY").rect(10,6).extrude(10).translate((-44.25,CAV_Y-3,-1)))  # belt clearance
lid = lid2d.translate((0,0,H))

# ---------------- drum (7075-T6) ----------------
L = DRUM_X1-DRUM_X0
drum = cq.Workplane("YZ").circle(DRUM_OD/2).extrude(L).translate((DRUM_X0,0,0))
drum = drum.cut(cq.Workplane("YZ").circle(10.0).extrude(L+2).translate((DRUM_X0-1,0,0)))
for x0 in (DRUM_X0-0.1, DRUM_X1-BRG_W):
    drum = drum.cut(cq.Workplane("YZ").circle(BRG_D/2).extrude(BRG_W+0.1).translate((x0,0,0)))
ix0 = DRUM_X0+5
seat_bolt_x = [ix0+12, ix0+IMP_L/2, ix0+IMP_L-12]
for s in (1,-1):
    drum = drum.cut(cq.Workplane("XY").box(IMP_L,IMP_W,10,centered=(False,True,False)).translate((ix0,0, s*(DRUM_OD/2-SEAT) if s>0 else -(DRUM_OD/2-SEAT)-10)))
    for bx in seat_bolt_x:
        drum = drum.cut(cq.Workplane("XY").circle(1.65).extrude(8).translate((bx,0,(DRUM_OD/2-SEAT-8) if s>0 else -(DRUM_OD/2-SEAT))))
for k in range(3):   # pulley bolt holes M3 on 18 mm PCD (between bearing and OD)
    a=2*math.pi*k/3
    drum = drum.cut(cq.Workplane("YZ").circle(1.25).extrude(10).translate((DRUM_X0-0.1,14*math.cos(a),14*math.sin(a))))
impactors=[]
for s in (1,-1):
    z0 = (DRUM_OD/2-SEAT) if s>0 else -(DRUM_OD/2-SEAT)-IMP_T
    imp = cq.Workplane("XY").box(IMP_L,IMP_W,IMP_T,centered=(False,True,False)).translate((ix0,0,z0))
    imp = imp.edges("|X").chamfer(1.5)
    for bx in seat_bolt_x:
        imp = imp.cut(cq.Workplane("XY").circle(2.25).extrude(20).translate((bx,0,z0-5)))
    impactors.append(imp)
pulley = (cq.Workplane("YZ").circle(PUL_OD/2).extrude(PUL_T).translate((DRUM_X0-PUL_T,0,0))
          .cut(cq.Workplane("YZ").circle(5).extrude(PUL_T+2).translate((DRUM_X0-PUL_T-1,0,0))))
shaft = cq.Workplane("YZ").circle(SHAFT_D/2).extrude(140).translate((-70,0,0))
bearings=[cq.Workplane("YZ").circle(BRG_D/2).circle(SHAFT_D/2).extrude(BRG_W).translate((x0,0,0)) for x0 in (DRUM_X0, DRUM_X1-BRG_W)]
rings=[cq.Workplane("YZ").circle(8).circle(4).extrude(8).translate((x0,0,0)) for x0 in (-ARM_IN-ARM_T-8, ARM_IN+ARM_T)]
place = lambda w: w.translate((0,YD,ZD))
drum_parts = dict(drum=drum, imp1=impactors[0], imp2=impactors[1], drum_pulley=pulley, shaft=shaft, brg1=bearings[0], brg2=bearings[1], ring1=rings[0], ring2=rings[1])

# ---------------- bought parts (envelopes) ----------------
gm=[]; wheels=[]
for sx in (-1,1):
    x0 = sx*CAV_X if sx<0 else 9.0
    gm.append(cq.Workplane("YZ").circle(12).extrude(40).translate((x0 if sx>0 else -CAV_X,0,ZW)))
    wx = sx*(62.5) - WHEEL_T/2
    wheels.append(cq.Workplane("YZ").circle(WHEEL_D/2).circle(8).extrude(WHEEL_T).translate((wx,0,ZW)))
wmotor = cq.Workplane("YZ").circle(WM_D/2).extrude(WM_L).translate((RIB_X0+4,YM,WM_Z))
mpul = cq.Workplane("YZ").circle(MPUL_OD/2).extrude(11).translate((DRUM_X0-PUL_T,YM,WM_Z))
batt = cq.Workplane("XY").box(64,18,26,centered=(True,False,False)).translate((0,-42,FLOOR))
esc_d = cq.Workplane("XY").box(30,22,8,centered=False).translate((14,18,FLOOR))
esc_w = cq.Workplane("XY").box(25,13,6,centered=False).translate((14,18,FLOOR+9))
rx = cq.Workplane("XY").box(25,15,8,centered=False).translate((14,-6+20,FLOOR+16)) if False else cq.Workplane("XY").box(25,12,8,centered=False).translate((15,-22,FLOOR))
sw = cq.Workplane("XY").box(10,12,10,centered=False).translate((36,-42,FLOOR))
# belt (simple tangent loop envelope)
def belt_solid():
    r1,r2 = 34.38/2, 17.19/2
    a1 = cq.Workplane("YZ").circle(r1+1.2).circle(r1).extrude(9).translate((DRUM_X0-PUL_T+1,YD,ZD))
    a2 = cq.Workplane("YZ").circle(r2+1.2).circle(r2).extrude(9).translate((DRUM_X0-PUL_T+1,YM,WM_Z))
    p1=cq.Vector(0,YD,ZD); p2=cq.Vector(0,YM,WM_Z); d=p1-p2; Lc=d.Length; u=d.normalized(); n=cq.Vector(0,-u.z,u.y)
    s=(r1-r2)/Lc; c=math.sqrt(1-s*s)
    res=a1.union(a2)
    for sgn in (1,-1):
        nn = n*(c*sgn) + u*s
        q1=p1+nn*r1; q2=p2+nn*r2
        seg = cq.Workplane("YZ").polyline([(q1.y,q1.z),(q2.y,q2.z),((q2+nn*1.2).y,(q2+nn*1.2).z),((q1+nn*1.2).y,(q1+nn*1.2).z)]).close().extrude(9).translate((DRUM_X0-PUL_T+1,0,0))
        res=res.union(seg)
    return res
belt = belt_solid()

# ---------------- mass properties ----------------
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir
def vol(w): return w.val().Volume()/1000.0  # cm3
def Ix(w, rho):  # kg m^2 about drum axis (local frame: x axis through origin)
    p=GProp_GProps(); BRepGProp.VolumeProperties_s(w.val().wrapped,p)
    return p.MomentOfInertia(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)))*rho*1e-15
RHO=dict(uhmw=0.94,ti64=4.43,al7075=2.81,steel=7.85)
mass = {
 "chassis_UHMW": vol(chassis)*RHO["uhmw"],
 "lid_Ti6Al4V": vol(lid)*RHO["ti64"],
 "drum_7075": vol(drum)*RHO["al7075"],
 "impactors_AR500_x2": (vol(impactors[0])+vol(impactors[1]))*RHO["steel"],
 "shaft_8mm_steel": vol(shaft)*RHO["steel"],
}
J = Ix(drum,2810)+Ix(impactors[0],7850)+Ix(impactors[1],7850)+Ix(pulley,2700)
json.dump(dict(mass_g=mass, J_kgm2=J, YM=YM, drum_tip_r_mm=DRUM_OD/2-SEAT+IMP_T, chassis_bbox=str(chassis.val().BoundingBox().__dict__)), open(OUT+"/massprops.json","w"), indent=1, default=str)

# ---------------- exports ----------------
P=os.path.join
cq.exporters.export(chassis, P(OUT,"chassis_uhmw.step"))
cq.exporters.export(lid2d, P(OUT,"lid_ti64_0p050in.step"))
cq.exporters.export(drum, P(OUT,"drum_7075.step"))
cq.exporters.export(impactors[0].translate((0,0,0)), P(OUT,"impactor_ar500.step"))
cq.exporters.export(shaft, P(OUT,"drum_shaft_8mm.step"))
cq.exporters.export(lid2d.faces("<Z").workplane().section() if False else lid2d.section(LID_T/2), P(OUT,"lid_ti64_0p050in.dxf"))
ORANGE=cq.Color(1.0,0.45,0.05); YEL=cq.Color(1.0,0.85,0.1); DARK=cq.Color(0.12,0.12,0.13); GREY=cq.Color(0.6,0.6,0.62); BLK=cq.Color(0.05,0.05,0.05)
asm = cq.Assembly(name="beetle_drum")
asm.add(chassis,name="chassis",color=ORANGE); asm.add(lid,name="lid",color=DARK)
for k,v in drum_parts.items(): asm.add(place(v),name=k,color=YEL if k in("drum","drum_pulley") else GREY)
for i,g in enumerate(gm): asm.add(g,name=f"gearmotor{i}",color=GREY)
for i,w in enumerate(wheels): asm.add(w,name=f"wheel{i}",color=BLK)
asm.add(wmotor,name="weapon_motor",color=cq.Color(0.8,0.1,0.1)); asm.add(mpul,name="motor_pulley",color=YEL)
asm.add(batt,name="battery",color=cq.Color(0.1,0.3,0.9)); asm.add(esc_d,name="drive_esc",color=cq.Color(0.1,0.7,0.2)); asm.add(esc_w,name="weapon_esc",color=cq.Color(0.1,0.6,0.2))
asm.add(rx,name="receiver",color=cq.Color(0.2,0.8,0.3)); asm.add(sw,name="switch",color=cq.Color(0.9,0.9,0.9)); asm.add(belt,name="belt",color=BLK)
asm.save(P(OUT,"beetle_drum_assembly.step"))

# ---------------- renders (matplotlib, tessellated) ----------------
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
parts=[(chassis,(1,.45,.05)),*[(place(v),(1,.85,.1) if k in("drum","drum_pulley") else (.6,.6,.62)) for k,v in drum_parts.items()],
       *[(g,(.55,.55,.58)) for g in gm],*[(w,(.08,.08,.08)) for w in wheels],(wmotor,(.8,.1,.1)),(mpul,(1,.85,.1)),(batt,(.1,.3,.9)),(esc_d,(.1,.7,.2)),(esc_w,(.1,.6,.2)),(rx,(.2,.8,.3)),(sw,(.9,.9,.9)),(belt,(.1,.1,.1))]
def render(items, fname, elev, azim, title):
    fig=plt.figure(figsize=(9,7),dpi=130); ax=fig.add_subplot(111,projection="3d")
    L=np.array([0.3,-0.5,0.8]); L/=np.linalg.norm(L)
    allT=[]; allC=[]
    for w,col in items:
        vs,tris=w.val().tessellate(0.4,0.3)
        V=np.array([[v.x,v.y,v.z] for v in vs]); T=np.array(tris)
        tri=V[T]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); nl=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n/=nl
        sh=0.45+0.55*np.abs(n@L); fc=np.clip(np.outer(sh,col),0,1)
        allT.append(tri); allC.append(fc)
    pc=Poly3DCollection(np.concatenate(allT),facecolors=np.concatenate(allC),edgecolors="none",linewidths=0); ax.add_collection3d(pc)
    ax.set_xlim(-80,80); ax.set_ylim(-60,130); ax.set_zlim(-20,80); ax.set_box_aspect((160,190,100))
    ax.view_init(elev=elev,azim=azim); ax.set_axis_off(); ax.set_title(title)
    fig.savefig(fname,bbox_inches="tight"); plt.close(fig)
render(parts+[(lid,(.15,.15,.17))], P(OUT,"render_lid_on_iso.png"), 28, 55, "3 lb drum beetle - lid on (Ti lid, UHMW chassis, 7075 drum)")
render(parts, P(OUT,"render_lid_off_top.png"), 89, -90, "Lid off - top view layout")
render(parts, P(OUT,"render_lid_off_iso.png"), 38, 120, "Lid off - isometric")
print(json.dumps(dict(mass_g=mass,J=J,YM=YM),default=str))
