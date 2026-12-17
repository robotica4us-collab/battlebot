
import cadquery as cq, math, json, os
from cadquery.selectors import BoxSelector
os.makedirs('outb', exist_ok=True)
IN=25.4
W=165.1; L=165.1          # 6.5 x 6.5 in
H=38.1; WALL=6.35; FLOOR=7.94
R12=0.260*IN; R38=0.195*IN
XW_OUT=76.2; XWI=55.0; XWO=61.35; XOW=74.5    # web inner/outer faces, well outer wall inner face
YWI=23.0; YOW=72.5                # well inner end, front/back wall inner face
PAD_R=25.4; PAD_TOP=11.1
WHEEL_D,WHEEL_T=44.45,10.2
CLR=0.0625*IN; ZW=WHEEL_D/2-CLR; YW=48.0
MOT_Z0=PAD_TOP; MOT_L=1.375*IN; MOT_R=2.28*IN/2
BLADE_T=0.187*IN; BLADE_L=254.0; BLADE_W=38.0
LID_T=0.125*IN
hw=W/2; hy=L/2
ZB=MOT_Z0+MOT_L
def Bx(x0,y0,z0,dx,dy,dz): return cq.Workplane().box(dx,dy,dz,centered=False).translate((x0,y0,z0))
def C(r,z0,h,x=0.0,y=0.0): return cq.Workplane().circle(r).extrude(h).translate((x,y,z0))
def ring(ro,ri,z0,h): return C(ro,z0,h).cut(C(ri,z0-1,h+2))
def cylx(r,x0,l,y,z): return cq.Workplane("YZ").circle(r).extrude(l).translate((x0,y,z))
def fillet_near(obj,pts,r):
    for p in pts:
        obj=obj.edges("|Z").edges(cq.selectors.NearestToPointSelector(p)).fillet(r)
    return obj

# ---------------- chassis ----------------
ch=Bx(-hw,-hy,0,W,L,H)
P=Bx(-(hw-WALL),-(hy-WALL),FLOOR,2*(hw-WALL),2*(hy-WALL),H)
for sx in (-1,1):
    P=P.cut(Bx(XWI if sx>0 else -hw, -YWI, FLOOR-1, hw-XWI, 2*YWI, H+2))
P=fillet_near(P,[(sx*(hw-WALL),sy*(hy-WALL),H/2) for sx in (-1,1) for sy in (-1,1)],R12)
inner=[]
for sx in (-1,1):
    for sy in (-1,1):
        inner += [(sx*XWI, sy*YWI, H/2)]
P=fillet_near(P,inner,R38)
P=P.cut(C(PAD_R,FLOOR,PAD_TOP-FLOOR))
ch=ch.cut(P)
# wheel wells (through floor), 1/4 in outer wall left outside
for sx in (-1,1):
  for sy in (-1,1):
    # slot lined up with the well walls: outer wall inner face XW_OUT, front/back wall inner face hy-WALL
    x0=XWO if sx>0 else -XW_OUT
    y0=YWI if sy>0 else -(hy-WALL)
    wl=Bx(x0,y0,-1,XW_OUT-XWO,(hy-WALL)-YWI,H+2)
    wl=fillet_near(wl,[(sx*XW_OUT, sy*(hy-WALL), H/2)], R12)
    ch=ch.cut(wl)
# bracing ribs from boss to left/right walls (along X, clear of battery and ESCs)
RIB_W=8.0; RIB_TOP=FLOOR+12.0
for sx in (-1,1):
    x0=MOT_R+0.5 if sx>0 else -(hw-WALL)
    ch=ch.union(Bx(x0,-RIB_W/2,FLOOR,(hw-WALL)-(MOT_R+0.5),RIB_W,RIB_TOP-FLOOR))
# hub motor bolts: 4x O4.5 on 18.5 square, countersunk from below; O8 shaft through
ch=ch.cut(C(4.0,-1,PAD_TOP+2))
MPAT=18.5/2
for x,y in [(MPAT,MPAT),(-MPAT,MPAT),(MPAT,-MPAT),(-MPAT,-MPAT)]:
    ch=ch.cut(C(4.5/2,-1,PAD_TOP+2,x,y))
    ch=ch.cut(cq.Workplane().circle(9.0/2).workplane(offset=(9.0-4.5)/2).circle(4.5/2).loft().translate((x,y,0)))
# round concave vertical corners: R0.195 (3/8 EM) slot/well corners, R0.130 (1/4 EM) rib roots
cc=[]
for sx in (-1,1):
  for sy in (-1,1):
    cc += [((sx*61.35, sy*23.0, 4), R38), ((sx*61.35, sy*76.2, 4), R38), ((sx*76.2, sy*23.0, 20), R38)]
for sx in (-1,1):
  for y in (-4.0,4.0): cc.append(((sx*55.0, y, 14), 0.130*IN))
for p,r in cc:
    try: ch=ch.edges(cq.selectors.NearestToPointSelector(p)).fillet(r)
    except Exception as ex: print("fillet fail",[round(v,1) for v in p],round(r,2))
print("fillets",len(cc), ch.val().ShapeType(), ch.val().isValid())
INS=[(30,hy-WALL/2),(-30,hy-WALL/2),(30,-(hy-WALL/2)),(-30,-(hy-WALL/2)),(hw-WALL/2,0),(-(hw-WALL/2),0)]
for x,y in INS: ch=ch.cut(C(2.0,H-7,7,x,y))
for sx in (-1,1):
  for sy in (-1,1):
    x0=XWI-1 if sx>0 else -XWO-1
    ch=ch.cut(cylx(5.0,x0,WALL+2,sy*YW,ZW))
    for dy in (-9,9):
      for dz in (-9,9): ch=ch.cut(cylx(1.7,x0,WALL+2,sy*YW+dy,ZW+dz))

# ---------------- lid ----------------
lid=Bx(-hw,-hy,H,W,L,LID_T)
for sx in (-1,1):
  for sy in (-1,1):
    lid=lid.cut(Bx(XWO-1 if sx>0 else -hw-1, YWI-1 if sy>0 else -hy-1, H-1, hw-XWO+2, hy-YWI+2, LID_T+2))
lid=lid.cut(C(33.0,H-1,LID_T+2))
for x,y in INS: lid=lid.cut(C(1.7,H-1,LID_T+2,x,y))
SW=(0.0,-66.0)
lid=lid.cut(C(6.35/2,H-1,LID_T+2,*SW))

# ---------------- blade with hardened hub + HK0810 ----------------
hL,hW=BLADE_L/2,BLADE_W/2
pts=[(-105,hW),(hL,hW),(hL,2),(105,-hW),(-hL,-hW),(-hL,-2)]
blade=cq.Workplane().polyline(pts).close().extrude(BLADE_T)
blade=blade.cut(C(21.0/2,-1,10))
for x in (-20,20): blade=blade.cut(C(5.3/2,-1,10,x,0))
blade_flat=blade
blade_pl=blade.translate((0,0,ZB))
HUB_TOP=ZB+BLADE_T+10.0
hub=ring(10.5,6.0,ZB+BLADE_T,10.0).union(ring(10.45,6.0,ZB-1.0,BLADE_T+1.0))   # hub + pilot into blade bore
hk=ring(6.0,4.0,HUB_TOP-10.0,10.0)
ir=ring(4.0-0.0,3.0,HUB_TOP-10.2,10.5)   # IR6x8x10.5 placeholder? replaced below
# ---------------- shaft + thrust stack ----------------
# stack above hub: AS0821 / AXK0821 / AS0821 (lower), spacer, AS / AXK / AS (upper), collar, nut
TW=1.0; AT=2.0
z=HUB_TOP
lt=[ring(10.5,4.05,z,TW), ring(10.5,4.5,z+TW,AT), ring(10.5,4.05,z+2*TW,TW)]
z2=z+2*TW+AT
spacer=ring(10.0,4.2,z2,3.0)
z3=z2+3.0
ut=[ring(10.5,4.05,z3,TW), ring(10.5,4.5,z3+TW,AT), ring(10.5,4.05,z3+2*TW,TW)]
z4=z3+2*TW+AT
collar=ring(8.0,4.05,z4,5.0)
nut=ring(6.5,4.05,z4+5.0,6.5)
shaft=C(3.97,2.0,z4+11.5-2.0)
STACK_TOP=z4+11.5

# ---------------- wheels / bought ----------------
def wheel_tpu():
  w=cq.Workplane("YZ").circle(WHEEL_D/2).extrude(WHEEL_T).faces(">X or <X").edges().fillet(1.6)
  w=w.cut(cq.Workplane("YZ").circle(7.0).extrude(WHEEL_T))
  for k in range(6):
    a=2*math.pi*k/6; w=w.cut(cq.Workplane("YZ").circle(3.0).extrude(WHEEL_T).translate((0,13*math.cos(a),13*math.sin(a))))
  return w
wtpu=wheel_tpu()
rotor=C(MOT_R,MOT_Z0+1.5,MOT_L-1.5).faces(">Z").edges().fillet(1.5)
base=C(15,MOT_Z0,1.5)
gms=[];whs=[]
WX0=XWO+1.5
for sx in (-1,1):
  for sy in (-1,1):
    x0=XWI-40 if sx>0 else -XWI
    gms.append(cylx(12.0,x0,40,sy*YW,ZW))
    gms.append(cylx(3.0,XWO if sx>0 else -XWO-14.0,14.0,sy*YW,ZW))
    wx=WX0 if sx>0 else -WX0-WHEEL_T
    whs.append(wtpu.translate((wx,sy*YW,ZW)))
batt=Bx(-31.5,YOW-1.0-21.0,FLOOR,63,21,30)
vortex=Bx(-24,-YOW+1.0,FLOOR,9,36.2,24.3)
am1=Bx(-12,-YOW+1.0,FLOOR,8,26,22)
am2=Bx(-1,-YOW+1.0,FLOOR,8,26,22)
rx=Bx(14,-YOW+1.0,FLOOR,25,11,5)
sw=Bx(SW[0]-5,SW[1]-4,FLOOR,10,8,10)

bad={}
named={"chassis":ch,"lid":lid,"blade":blade_pl,"hub":hub}
parts=[("rotor",rotor),("batt",batt),("vortex",vortex),("am1",am1),("am2",am2),("rx",rx),("sw",sw)]+[("gm%d"%i,g) for i,g in enumerate(gms[0::2])]+[("wheel%d"%i,w) for i,w in enumerate(whs)]
for nm,s in parts:
  for tn,t in named.items():
    if tn=="hub" and nm=="rotor": continue
    v=s.intersect(t).val().Volume()
    if v>0.5: bad[nm+"/"+tn]=round(v,1)
for nm,s in parts[1:]:
    v=s.intersect(rotor).val().Volume()
    if v>0.5: bad[nm+"/rotor"]=round(v,1)
# wheels inside outer wall?
wb=whs[0].val().BoundingBox()
print("wheel x", round(wb.xmin,2), round(wb.xmax,2), "y", round(wb.ymin,2), round(wb.ymax,2), "outer wall inner", XOW, "front wall inner", YOW, "wheel top", round(wb.zmax,2))
print("interference", bad)
rho={"uhmw":0.94e-3,"ti":4.43e-3,"st":7.85e-3,"al":2.81e-3}
m={"chassis":ch.val().Volume()*rho["uhmw"],"lid":lid.val().Volume()*rho["uhmw"],"blade":blade.val().Volume()*rho["ti"],
   "hub":hub.val().Volume()*rho["st"],"shaft_collar_nut":(shaft.val().Volume()+collar.val().Volume()+nut.val().Volume())*rho["st"],"spacer":spacer.val().Volume()*rho["al"]}
print({k:round(v,1) for k,v in m.items()}, "stack top", round(STACK_TOP,2))
json.dump({"masses":m,"interference":bad},open("outb/massprops_revB.json","w"),indent=1)

cq.exporters.export(ch,"outb/chassis_uhmw_revB.step")
print("chassis export", cq.importers.importStep("outb/chassis_uhmw_revB.step").val().ShapeType())
cq.exporters.export(lid,"outb/lid_uhmw_revB.step")
cq.exporters.export(blade_flat,"outb/blade_ti64_0p187in_revB.step")
cq.exporters.export(blade_flat.section(),"outb/blade_ti64_0p187in_revB.dxf")
cq.exporters.export(hub,"outb/blade_hub_hardened_steel_revB.step")
cq.exporters.export(wtpu,"outb/wheel_1p75in_tpu_fallback_revB.step")
asm=cq.Assembly()
U=cq.Color(0.93,0.93,0.9); T=cq.Color(0.6,0.62,0.66); MO=cq.Color(0.2,0.2,0.22); RU=cq.Color(0.1,0.1,0.1); ST=cq.Color(0.45,0.45,0.5); BE=cq.Color(0.85,0.7,0.3); AL=cq.Color(0.75,0.78,0.82)
for n,s,c in [("chassis",ch,U),("lid",lid,U),("blade",blade_pl,T),("hub",hub,ST),("hk0810",hk,BE),("shaft",shaft,ST),("collar",collar,ST),("nut",nut,ST),("spacer",spacer,AL),("rotor",rotor,MO),("base",base,MO)]:
    asm.add(s,name=n,color=c)
for i,t in enumerate(lt+ut): asm.add(t,name="thrust%d"%i,color=BE)
for i,g in enumerate(gms): asm.add(g,name="gm%d"%i,color=MO)
for i,w in enumerate(whs): asm.add(w,name="wheel%d"%i,color=RU)
for nm,s in [("batt",batt),("vortex",vortex),("am1",am1),("am2",am2),("rx",rx),("sw",sw)]: asm.add(s,name=nm,color=cq.Color(0.3,0.45,0.7))
asm.save("outb/spinner_3lb_assembly_revB.step")
groups={"uhmw":[ch,lid],"ti":[blade_pl],"steel":[hub,shaft,collar,nut],"bearing":[hk]+lt+ut,"alu":[spacer],"motor":[rotor,base]+gms,"rubber":whs,"elec":[batt,vortex,am1,am2,rx,sw]}
for k,v in groups.items():
    cq.exporters.export(cq.Workplane().newObject([x.val() for x in v]),"outb/g_%s.step"%k)
print("done")
