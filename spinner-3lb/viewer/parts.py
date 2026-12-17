import cadquery as cq, math, json
O='/workspace/battlebot_repo/spinner-3lb/out/'
IN=25.4
FLOOR=7.94; H=38.1; LIDTOP=41.27
ZW=44.45/2-0.0625*IN; YW=48.0
L=lambda f: cq.importers.importStep(f)
def Bx(x0,y0,z0,dx,dy,dz): return cq.Workplane().box(dx,dy,dz,centered=False).translate((x0,y0,z0))
def C(r,z0,h,x=0.0,y=0.0): return cq.Workplane().circle(r).extrude(h).translate((x,y,z0))
def cylx(r,x0,l,y,z): return cq.Workplane('YZ').circle(r).extrude(l).translate((x0,y,z))
def rbox(x0,y0,z0,dx,dy,dz,r=0.8):
    b=Bx(x0,y0,z0,dx,dy,dz)
    try: b=b.edges('|Z').fillet(r)
    except Exception: pass
    return b
NW=lambda objs: cq.Workplane().newObject(objs)
P={}
def add(n,s,mat,grp,ex,label): P[n]=dict(s=s,mat=mat,grp=grp,ex=ex,label=label)

add('chassis',L(O+'chassis_uhmw_revB.step'),'uhmw','chassis',(0,0,0),'UHMW chassis 6.5 x 6.5 x 1.5 in')
add('lid',L(O+'lid_uhmw_revB.step'),'uhmw','lid',(0,0,75),'UHMW lid 1/8 in')
add('blade',L(O+'blade_ti64_0p187in_revB.step').translate((0,0,46.02)),'ti','blade',(0,0,62),'Ti-6Al-4V blade 254 x 38 x 4.75 mm')
add('hub',L(O+'blade_hub_hardened_steel_revB.step'),'steel','blade',(0,0,80),'Hardened steel blade hub with HK0810')

asm=L(O+'spinner_3lb_assembly_revB.step').solids().vals()
def bb(s): b=s.BoundingBox(); return tuple(round(v,2) for v in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))
S={k:[] for k in ['shaft','collar','nut','bearing','spacer','rotor','base','wheels','gshaft']}
for s in asm:
    b=bb(s)
    if abs(b[1]-3.97)<0.05 and b[5]>80: S['shaft'].append(s)
    elif abs(b[1]-8.0)<0.05 and abs(b[4]-71.77)<0.05: S['collar'].append(s)
    elif abs(b[1]-6.5)<0.05 and abs(b[4]-76.77)<0.05: S['nut'].append(s)
    elif abs(b[1]-10.5)<0.05 and b[4]>=60.7 and b[5]<=70.8: S['bearing'].append(s)
    elif abs(b[1]-6.0)<0.05 and abs(b[4]-50.77)<0.05: S['bearing'].append(s)
    elif abs(b[1]-10.0)<0.05 and abs(b[4]-64.77)<0.05: S['spacer'].append(s)
    elif abs(b[1]-28.96)<0.05: S['rotor'].append(s)
    elif abs(b[1]-15.0)<0.05 and abs(b[4]-11.1)<0.05: S['base'].append(s)
    elif abs(b[5]-42.86)<0.05: S['wheels'].append(s)
    elif abs(b[5]-23.64)<0.05 and abs(b[4]-17.64)<0.05: S['gshaft'].append(s)
print({k:len(v) for k,v in S.items()}, [bb(s) for s in S['gshaft']])

add('shaft',NW(S['shaft']),'shaft','chassis',(0,0,0),'Hardened 8 mm shaft, fixed in the floor')
add('rotor',NW(S['rotor']),'motorblack','weapon',(0,0,0),'Repeat 2812 hubmotor rotor, 2.28 in dia x 1.375 in')
add('motorbase',NW(S['base']),'motordark','weapon',(0,0,0),'Repeat 2812 base')
add('bearings',NW(S['bearing']),'bearing','blade',(0,0,92),'HK0810 needle + 2x AXK0821 thrust + AS0821 washers')
add('spacer',NW(S['spacer']),'alu','blade',(0,0,100),'3 mm aluminium spacer')
add('collar',NW(S['collar']),'steel','blade',(0,0,108),'Shaft collar')
add('nut',NW(S['nut']),'steel','blade',(0,0,116),'M8 shaft nut')

bl=[]
for x in (-20,20):
    bl.append(C(4.25,50.77,5.0,x,0).union(C(2.5,42.8,8.0,x,0)).val())
add('bladebolts',NW(bl),'steel','blade',(0,0,72),'2x M5 blade bolts (head size estimated)')
mb=[]
MP=18.5/2
for x in (-MP,MP):
    for y in (-MP,MP):
        head=cq.Workplane().circle(4.5/2).workplane(offset=2.25).circle(2.25).loft().translate((x,y,0))
        mb.append(head.union(C(2.0,2.25,16.0,x,y)).val())
add('weaponbolts',NW(mb),'steel','chassis',(0,0,0),'4x M4 weapon motor bolts, countersunk from below')

# drive motors: 1806 Mk2, dia 22 (reseller '22mm'), length 40 estimated
GM_D=22.0; GM_L=40.0
gm=[];gs=[]
for sx in (-1,1):
  for sy in (-1,1):
    x0 = 55.0-GM_L if sx>0 else -55.0
    gm.append(cylx(GM_D/2,x0,GM_L,sy*YW,ZW).val())
    for dy in (-9,9):
      for dz in (-9,9):
        if sx>0:
            head = cylx(2.85, 61.35, 1.5, sy*YW+dy, ZW+dz); shank = cylx(1.5, 51.0, 10.35, sy*YW+dy, ZW+dz)
        else:
            head = cylx(2.85, -62.85, 1.5, sy*YW+dy, ZW+dz); shank = cylx(1.5, -61.35, 10.35, sy*YW+dy, ZW+dz)
        gs.append(head.union(shank).val())
add('gearmotors',NW(gm),'motorblack','motors',(0,0,0),'4x Repeat Compact 1806 Mk2 gearmotor')
add('gshafts',NW(S['gshaft']),'shaft','wheels',(0,0,0),'6 mm gearmotor output shafts')
add('gmotorscrews',NW(gs),'steel','chassis',(0,0,0),'16x M3 button head gearmotor screws through the webs')
# wheels + gold clamp hubs
add('wheels',NW(S['wheels']),'rubber','wheels',(0,0,0),'4x Repeat Rubber Flex Wheel 1.75 in x 0.4 in')
hubs=[];hs=[]
for sx in (-1,1):
  for sy in (-1,1):
    xo = 73.05 if sx>0 else -73.05-3.0
    hubs.append(cylx(7.0,xo,3.0,sy*YW,ZW).cut(cylx(3.05,xo-1,5.0,sy*YW,ZW)).val())
    for a in (90,270):
        yy=sy*YW+6.35*math.cos(math.radians(a)); zz=ZW+6.35*math.sin(math.radians(a))
        hx = xo+3.0 if sx>0 else xo
        hs.append(cylx(2.75,hx,1.5,yy,zz).val())
add('wheelhubs',NW(hubs),'gold','wheels',(0,0,0),'4x Repeat gold clamp hub 6 mm (size estimated)')
add('hubscrews',NW(hs),'steel','wheels',(0,0,0),'8x M3 wheel hub screws')

# lid screws + inserts
INS=[(30,82.55-3.175),(-30,82.55-3.175),(30,-(82.55-3.175)),(-30,-(82.55-3.175)),(82.55-3.175,0),(-(82.55-3.175),0)]
ls=[];ins=[]
for x,y in INS:
    head=C(2.85,LIDTOP,1.65,x,y)
    try: head=head.edges('>Z').fillet(0.7)
    except Exception: pass
    ls.append(head.union(C(1.5,LIDTOP-6.0,6.0,x,y)).val())
    ins.append(C(2.3,H-6.0,5.5,x,y).cut(C(1.25,H-6.1,5.7,x,y)).val())
add('lidscrews',NW(ls),'steel','lid',(0,0,88),'6x M3 button head lid screws')
add('inserts',NW(ins),'brass','chassis',(0,0,0),'6x M3 brass heat-set inserts')

# electronics
batt=rbox(-31.5,50.5,FLOOR,63,21,30,1.5)
add('battery',batt,'lipo','elec',(0,45,40),'GNB 4S 650 mAh LiPo XT30, 63 x 21 x 30 mm, front bay')
xt=rbox(-7,43.5,20,14,7,8,0.6)
add('xt30',xt,'xt30','elec',(0,45,40),'XT30 battery connector (size estimated)')
vor=rbox(-59.0,-75.7,FLOOR,36.2,9.0,24.3,0.8)
add('vortex',vor,'pcb','elec',(-40,0,40),'Vortex 80A weapon ESC, 36.2 x 24.3 x 9 mm with heatsink')
am1=rbox(-12.0,-71.0,FLOOR,5,28,20,0.5)
am2=rbox(7.0,-71.0,FLOOR,5,28,20,0.5)
add('am32_l',am1,'pcb','elec',(-20,0,45),'AM32 dual drive ESC, left, 28 x 20 x 5 mm')
add('am32_r',am2,'pcb','elec',(20,0,45),'AM32 dual drive ESC, right, 28 x 20 x 5 mm')
rx=rbox(15.0,-73.0,FLOOR,25,11,5,0.6)
add('rx',rx,'rx','elec',(40,0,40),'Flysky FS2A receiver, 25 x 11 mm (5 mm height assumed)')
SZ0=H-6.35
sw=rbox(-6.35,-72.35,SZ0,12.7,12.7,6.35,0.6).union(C(2.5,H-0.3,3.2,0,-66))
sw=sw.union(Bx(-6.35-6.35,-66-1.75,SZ0+1.5,6.35,3.5,1.0)).union(Bx(6.35,-66-1.75,SZ0+1.5,6.35,3.5,1.0))
add('switch',sw,'nylon','lid',(0,0,75),'FingerTech mini switch 12.7 x 12.7 x 6.35 mm, under lid hole')
json.dump({},open('/dev/null','w'))

# ---------- fit checks ----------
sol={k:v['s'].val() for k,v in P.items()}
fixed=['chassis','lid','blade','hub','shaft','rotor','motorbase']
names=list(sol)
bad=[]
for i,a in enumerate(names):
    for b in names[i+1:]:
        if P[a]['grp']=='chassis' and P[b]['grp']=='chassis': continue
        A=sol[a].BoundingBox(); B=sol[b].BoundingBox()
        if A.xmax<B.xmin or B.xmax<A.xmin or A.ymax<B.ymin or B.ymax<A.ymin or A.zmax<B.zmin or B.zmax<A.zmin: continue
        try: v=sol[a].intersect(sol[b]).Volume()
        except Exception as e: v=-1
        if v>0.3 or v<0: bad.append((a,b,round(v,2)))
print('intersections',bad)
import pickle
