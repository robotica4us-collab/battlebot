
import cadquery as cq, math, json, os
from cadquery.selectors import BoxSelector
os.makedirs('out', exist_ok=True)
IN=25.4
# ---------------- parameters (mm) ----------------
W=152.4; L=146.0      # 6.0 x 5.75 in
H=38.1               # 1.5 in stock thickness
WALL=6.35            # 1/4 in walls / motor webs
FLOOR=7.94           # 5/16 in floor -> pocket depth 30.16 (1.1875 in)
NX,NY0=16.0,23.0     # wheel notch: 18 deep in X, from |y|=23 out to the front/back face (open corner)
R12=0.260*IN         # 1/2 in EM rule radius 6.604
R4=0.130*IN          # 1/4 in EM rule radius 3.302
PAD_R,PAD_TOP=19.05,11.1   # hub-motor seat island (1.5 in dia), top 0.437 in above bottom
WHEEL_D,WHEEL_T=44.45,10.2
CLR=0.0625*IN        # floor clearance
ZW=WHEEL_D/2-CLR     # axle height above chassis bottom = 20.64
YW=48.0              # wheel / drive motor rows
XWEB=W/2-NX          # 55 outer face of motor web
MOT_Z0=PAD_TOP; MOT_L=1.375*IN; MOT_R=2.28*IN/2
BLADE_T=0.187*IN; BLADE_L=254.0; BLADE_W=38.0
LID_T=0.125*IN
hw=W/2; hy=L/2
# ---------------- chassis ----------------
ch=cq.Workplane().box(W,L,H,centered=(True,True,False))
for sx in (-1,1):
  for sy in (-1,1):
    n=cq.Workplane().box(40,60,H+2,centered=False).translate((XWEB if sx>0 else -XWEB-40, NY0 if sy>0 else -NY0-60,-1))
    n=n.edges(BoxSelector((sx*XWEB-0.1,sy*NY0-0.1,-5),(sx*XWEB+0.1,sy*NY0+0.1,H+5))).fillet(R12)
    ch=ch.cut(n)
PI=hw-WALL; PY=hy-WALL
P=cq.Workplane().box(2*PI,2*PY,H,centered=(True,True,False)).translate((0,0,FLOOR))
for sx in (-1,1):
  for sy in (-1,1):
    cx,cy=XWEB-WALL,NY0-WALL   # 48.65,16.65
    c=cq.Workplane().box(40,70,H+2,centered=False).translate((cx if sx>0 else -cx-40, cy if sy>0 else -cy-70,FLOOR-1))
    c=c.edges(BoxSelector((sx*cx-0.1,sy*cy-0.1,-5),(sx*cx+0.1,sy*cy+0.1,H+5))).fillet(R12+WALL)
    P=P.cut(c)
for (x,y) in [(PI,NY0-WALL),(PI,-(NY0-WALL)),(-PI,NY0-WALL),(-PI,-(NY0-WALL)),(XWEB-WALL,PY),(-(XWEB-WALL),PY),(XWEB-WALL,-PY),(-(XWEB-WALL),-PY)]:
  P=P.edges(BoxSelector((x-0.1,y-0.1,-5),(x+0.1,y+0.1,H+50))).fillet(R12)
P=P.cut(cq.Workplane().circle(PAD_R).extrude(PAD_TOP-FLOOR).translate((0,0,FLOOR)))
ch=ch.cut(P)
# hub motor seat holes (OP1 drill from top, OP2 countersink from bottom)
ch=ch.cut(cq.Workplane().circle(7.94/2).extrude(PAD_TOP-3.0).translate((0,0,3.0)))       # 5/16 Ti shaft seat
ch=ch.cut(cq.Workplane().circle(5.5/2).extrude(5))                                       # M5 clearance
ch=ch.cut(cq.Workplane().circle(11.2/2).workplane(offset=(11.2-5.5)/2).circle(5.5/2).loft())  # 90 deg csk M5
MPAT=18.5/2
for x,y in [(MPAT,MPAT),(-MPAT,MPAT),(MPAT,-MPAT),(-MPAT,-MPAT)]:
  ch=ch.cut(cq.Workplane().circle(4.5/2).extrude(20).translate((x,y,-1)))
  ch=ch.cut(cq.Workplane().circle(9.0/2).workplane(offset=(9.0-4.5)/2).circle(4.5/2).loft().translate((x,y,0)))
# lid insert bores (O4.0 x 7 deep from top)
INS=[(30,hy-WALL/2),(-30,hy-WALL/2),(30,-(hy-WALL/2)),(-30,-(hy-WALL/2)),(hw-WALL/2,0),(-(hw-WALL/2),0)]
for x,y in INS: ch=ch.cut(cq.Workplane().circle(2.0).extrude(7).translate((x,y,H-7)))
# drive motor webs (OP3/OP4 side drilling): O10 + 4x O3.4 on 18 mm square
def cylx(r,x0,l,y,z): return cq.Workplane("YZ").circle(r).extrude(l).translate((x0,y,z))
for sx in (-1,1):
  for sy in (-1,1):
    x0=XWEB-WALL-1 if sx>0 else -XWEB-1
    ch=ch.cut(cylx(5.0,x0,WALL+2,sy*YW,ZW))
    for dy in (-9,9):
      for dz in (-9,9): ch=ch.cut(cylx(1.7,x0,WALL+2,sy*YW+dy,ZW+dz))
# ---------------- lid ----------------
lid=cq.Workplane().box(W,L,LID_T,centered=(True,True,False))
for sx in (-1,1):
  for sy in (-1,1):
    n=cq.Workplane().box(40,60,LID_T+2,centered=False).translate((XWEB if sx>0 else -XWEB-40, NY0 if sy>0 else -NY0-60,-1))
    n=n.edges(BoxSelector((sx*XWEB-0.1,sy*NY0-0.1,-5),(sx*XWEB+0.1,sy*NY0+0.1,10))).fillet(R12)
    lid=lid.cut(n)
lid=lid.cut(cq.Workplane().circle(32.0).extrude(10).translate((0,0,-1)))
for x,y in INS: lid=lid.cut(cq.Workplane().circle(1.7).extrude(10).translate((x,y,-1)))
SW=(37.0,24.0)
lid=lid.cut(cq.Workplane().circle(6.35/2).extrude(10).translate((SW[0],SW[1],-1)))
lid=lid.translate((0,0,H))
# ---------------- blade (SCS laser cut Ti-6Al-4V 0.187) ----------------
hL,hW=BLADE_L/2,BLADE_W/2
pts=[(-105,hW),(hL,hW),(hL,2),(105,-hW),(-hL,-hW),(-hL,-2)]
blade=cq.Workplane().polyline(pts).close().extrude(BLADE_T)
blade=blade.cut(cq.Workplane().circle(10.0).extrude(10).translate((0,0,-1)))
for x in (-20,20): blade=blade.cut(cq.Workplane().circle(5.3/2).extrude(10).translate((x,0,-1)))
blade_flat=blade
ZB=MOT_Z0+MOT_L
blade_pl=blade.rotate((0,0,0),(0,0,1),35).translate((0,0,ZB))
# ---------------- wheels ----------------
def wheel_tpu():
  w=cq.Workplane("YZ").circle(WHEEL_D/2).extrude(WHEEL_T).faces(">X or <X").edges().fillet(1.6)
  w=w.cut(cq.Workplane("YZ").circle(7.0).extrude(WHEEL_T))      # O14 bore over the 6 mm clamp hub
  for k in range(6):
    a=2*math.pi*k/6; w=w.cut(cq.Workplane("YZ").circle(3.0).extrude(WHEEL_T).translate((0,13*math.cos(a),13*math.sin(a))))
  return w
wtpu=wheel_tpu()
# ---------------- bought-part envelopes ----------------
parts={}
rotor=cq.Workplane().circle(MOT_R).extrude(MOT_L-1.5).translate((0,0,MOT_Z0+1.5)).faces(">Z").edges().fillet(1.5)
base=cq.Workplane().circle(15).extrude(1.5).translate((0,0,MOT_Z0))
shaft=cq.Workplane().circle(7.94/2).extrude(50.8).translate((0,0,3.0))
gms=[];whs=[];hubs=[]
for sx in (-1,1):
  for sy in (-1,1):
    x0=XWEB-WALL-40 if sx>0 else -(XWEB-WALL)
    gms.append(cylx(12.0,x0,40,sy*YW,ZW))
    gms.append(cylx(3.0,XWEB-WALL if sx>0 else -(XWEB-WALL)-18.6,18.6,sy*YW,ZW))
    wx=XWEB+2 if sx>0 else -XWEB-2-WHEEL_T
    whs.append(wtpu.translate((wx,sy*YW,ZW)))
batt=cq.Workplane().box(21,63,30,centered=False).translate((-(XWEB-WALL)+0.5,-31.5,FLOOR)).edges().fillet(1.5)
vortex=cq.Workplane().box(9,36.2,24.3,centered=False).translate((38,-18,FLOOR))
am1=cq.Workplane().box(8,26,22,centered=False).translate((49,-13,FLOOR))
am2=cq.Workplane().box(8,26,22,centered=False).translate((57.5,-13,FLOOR))
rx=cq.Workplane().box(11,25,5,centered=False).translate((-5.5,33,FLOOR))
sw=cq.Workplane().box(10,8,10,centered=False).translate((SW[0]-5,SW[1]-4,FLOOR))
# ---------------- interference check ----------------
inside=[("rotor",rotor),("batt",batt),("vortex",vortex),("am1",am1),("am2",am2),("rx",rx),("sw",sw)]+[("gm%d"%i,g) for i,g in enumerate(gms[0::2])]+[("wheel%d"%i,w) for i,w in enumerate(whs)]
bad={}
for nm,s in inside:
  for tn,t in (("chassis",ch),("lid",lid),("blade",blade_pl)):
    v=s.intersect(t).val().Volume() if True else 0
    if v>0.5: bad[nm+"/"+tn]=round(v,1)
# electronics vs rotor
for nm,s in inside[1:]:
  v=s.intersect(rotor).val().Volume()
  if v>0.5: bad[nm+"/rotor"]=round(v,1)
print("interference", bad)
# ---------------- masses ----------------
RHO={"uhmw":0.94e-3,"ti":4.43e-3}
m_ch=ch.val().Volume()*RHO["uhmw"]; m_lid=lid.val().Volume()*RHO["uhmw"]; m_bl=blade.val().Volume()*RHO["ti"]
Ib=0
# blade inertia about z (thin plate, uniform density): use OCC
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
gp=GProp_GProps(); BRepGProp.VolumeProperties_s(blade_flat.val().wrapped,gp)
Iz=gp.MatrixOfInertia().Value(3,3)*RHO["ti"]*1e-9  # kg m^2 (mm^5*g/mm^3 -> g mm^2 ->kg m^2)
cg=gp.CentreOfMass()
mins={"wheel_top_above_chassis_bottom":WHEEL_D-CLR,"blade_bottom":ZB,"lid_top":H+LID_T}
print("mass chassis %.1f lid %.1f blade %.1f g; blade Iz %.3e kg m2; blade CG (%.3f,%.3f)"%(m_ch,m_lid,m_bl,Iz,cg.X(),cg.Y()))
print(mins, "pocket depth in", (H-FLOOR)/IN)
json.dump({"chassis_g":m_ch,"lid_g":m_lid,"blade_g":m_bl,"blade_Iz":Iz,"blade_R_mm":hL,"clearances":mins,"interference":bad},open("out/massprops.json","w"),indent=1)
# ---------------- exports ----------------
cq.exporters.export(ch,"out/chassis_uhmw_1p5in.step")
cq.exporters.export(lid,"out/lid_uhmw_0p125in.step")
cq.exporters.export(blade_flat,"out/blade_ti64_0p187in.step")
cq.exporters.export(blade_flat.section(),"out/blade_ti64_0p187in.dxf")
cq.exporters.export(wtpu,"out/wheel_1p75in_tpu_fallback.step")
asm=cq.Assembly()
cols={"uhmw":cq.Color(0.93,0.93,0.9),"ti":cq.Color(0.6,0.62,0.66),"motor":cq.Color(0.2,0.2,0.22),"rubber":cq.Color(0.1,0.1,0.1)}
asm.add(ch,name="chassis",color=cols["uhmw"]); asm.add(lid,name="lid",color=cols["uhmw"]); asm.add(blade_pl,name="blade",color=cols["ti"])
asm.add(rotor,name="hubmotor",color=cols["motor"]); asm.add(shaft,name="ti_shaft",color=cols["ti"])
for i,g in enumerate(gms): asm.add(g,name="gm%d"%i,color=cols["motor"])
for i,w in enumerate(whs): asm.add(w,name="wheel%d"%i,color=cols["rubber"])
for nm,s in inside[1:7]: asm.add(s,name=nm,color=cq.Color(0.3,0.45,0.7))
asm.save("out/spinner_3lb_assembly.step")
# stash shapes for rendering
import pickle
groups={"uhmw":[ch,lid],"ti":[blade_pl,shaft],"motor":[rotor,base]+gms,"rubber":whs,"elec":[batt,vortex,am1,am2,rx,sw]}
for k,v in groups.items():
  cq.exporters.export(cq.Workplane().add([x.val() for x in v]).combine() if False else cq.Assembly().add(v[0]).toCompound() if False else cq.Workplane().newObject([x.val() for x in v]),"out/g_%s.step"%k)
print("done")
