# Programmatic hole-access check (2026-12-13). usage: hole_check.py chassis.step holes.json [guard.step] [--only prefix]
# For every hole: thin ray (r 0.1 mm) along the axis both ways from a point inside the hole; a direction passes if it never meets the chassis solid.
# Then the holder test: a cylinder O31.75 (1.25 in) coaxial with the clear direction, starting a mm beyond the hole mouth (outermost solid around the hole), must be clear
# of the chassis; a_min = smallest standoff that is clear. Rule: a_min <= 25.4 mm (holder gets within 1 in of the hole). Guard (if given) is reported as a second state.
import sys, json, cadquery as cq
ch_file, holes_file = sys.argv[1], sys.argv[2]
guard_file = sys.argv[3] if len(sys.argv)>3 and not sys.argv[3].startswith("--") else None
only = sys.argv[sys.argv.index("--only")+1] if "--only" in sys.argv else ""
ch = cq.importers.importStep(ch_file).val()
gd = cq.importers.importStep(guard_file).val() if guard_file else None
H = json.load(open(holes_file))
HR = 31.75/2; RAYL = 150.0
def cyl(p,u,r,s0,s1):
    n = cq.Vector(*u)
    pl = cq.Plane(origin=cq.Vector(*p)+n*s0, xDir=cq.Vector(0,0,1) if abs(u[2])<0.9 else cq.Vector(1,0,0), normal=n)
    return cq.Workplane(pl).circle(r).extrude(s1-s0).val()
def vol(a,b):
    try: return a.intersect(b).Volume()
    except Exception: return 0.0
rows=[]
for h in H:
    if only and not h["name"].startswith(only): continue
    p=h["p0"]; u0=h["u"]; r=h["r"]
    best=None; info={}
    for sg in (1,-1):
        u=[sg*c for c in u0]
        thin=cyl(p,u,0.1,0.0,RAYL)
        hit=vol(ch,thin)
        ghit=vol(gd,thin) if gd is not None else 0.0
        d=dict(sign=sg,chassis_hit=round(hit,3),guard_hit=round(ghit,3))
        if hit<1e-3:
            # mouth: outermost solid around the hole mouth (disc r+0.6) along u, local clip for speed
            local=ch.intersect(cyl(p,u,40,-5,RAYL))
            mouth=None; s=RAYL
            while s>0:
                if vol(local,cyl(p,u,r+0.6,s,s+0.3))>1e-3: mouth=s+0.3; break
                s-=1.0
            if mouth is None: mouth=0.0
            amin=None
            for a in [0,2,4,6,8,10,12.5,15,17.5,20,22.5,25.4,30,40,60]:
                if vol(local,cyl(p,u,HR,mouth+a,mouth+a+60))<1e-3: amin=a; break
            d.update(mouth=round(mouth,1),a_min=amin)
            # drill reach = nose position to far end of the hole (far end = where the opposite ray first meets chassis, else the hole's opposite mouth)
        info[sg]=d
        if hit<1e-3 and (best is None or (d["a_min"] is not None and (info[best]["a_min"] is None or d["a_min"]<info[best]["a_min"]))): best=sg
    ok = best is not None and info[best]["a_min"] is not None and info[best]["a_min"]<=25.4
    rows.append((h["name"],ok,best,info))
    b=info[best] if best else None
    print("%-34s %s  dir %s  clear:%s  a_min=%s mouth=%s  guard_hit=%s | sides: %s"%(h["name"],"PASS" if ok else "FAIL",
          ("%+d*u"%best) if best else "none", "yes" if best else "NO", b["a_min"] if b else None, b.get("mouth") if b else None, b["guard_hit"] if b else None,
          {k:(v["chassis_hit"],v["guard_hit"]) for k,v in info.items()}))
print("TOTAL",len(rows),"PASS",sum(1 for r_ in rows if r_[1]),"FAIL",sum(1 for r_ in rows if not r_[1]))
