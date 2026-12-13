
import os, json, sys
T=os.path.dirname(os.environ["BB_OUT"])
from steve_desktop import cam_engine
k=cam_engine.load_cam_kernel()
step=open(os.environ["BB_STEP"],"rb").read()
st=cam_engine.suggest_stock(step)
packed=cam_engine._read_step(k,step,cam_engine._stock_mm(list(st["stock_in"])))
f=dict(packed["mill_features"]); f["machine_id"]="haas_vf4"
plan,over=cam_engine._plan_mill(k,f)
print("OVERHANG:",over,flush=True)
pb=f.get("profile_bands") or []
for b in pb:
    o=b.get("outline") or b.get("outer") or []
    xs=[p[0] for p in o] if o else []; ys=[p[1] for p in o] if o else []
    print({kk:(v if not isinstance(v,(list,dict)) else "<%s %d>"%(type(v).__name__,len(v))) for kk,v in b.items()}, "bbox", (round(min(xs),1),round(max(xs),1),round(min(ys),1),round(max(ys),1)) if xs else None, flush=True)
print("outside_profile keys", [kk for kk in f.keys()],flush=True)
p=f.get("part"); print("part",p)
refs=(plan or {}).get("refusals") if plan else None
print("refusals",refs)
print("plan notes", (plan or {}).get("notes"), (plan or {}).get("warnings"))
if plan: print("plan keys", list(plan.keys()), "nops", len(plan.get("ops") or []))
os._exit(0)
