
import os, json, traceback, hashlib
out=os.environ["BB_OUT"]; step=open(os.environ["BB_STEP"],"rb").read(); mat=os.environ.get("BB_MAT") or None
res={}
try:
    from steve_desktop import cam_engine, vf4_smart_setup as ss
    k=cam_engine.load_cam_kernel()
    orig=cam_engine._validate_plan_coverage
    def wrap(plan,*a,**kw):
        try:
            res["plan_keys"]=list(plan.keys())
            ops=plan.get("ops") or plan.get("operations") or []
            res["ops"]=[{kk:(v if len(json.dumps(v,default=str))<200 else "<big>") for kk,v in o.items()} for o in ops]
            res["refusals"]=plan.get("refusals")
        except Exception as e: res["wrap_err"]=repr(e)
        json.dump(res,open(out,"w"),indent=1,default=str)
        return orig(plan,*a,**kw)
    cam_engine._validate_plan_coverage=wrap
    sug=ss.suggest_setup(step,k,material=mat); op=ss.operator_from_suggestion(sug)
    try:
        r=cam_engine.program_part(step,op,kernel=k); res["posted"]=True
    except Exception as e: res["post_exc"]=repr(e)[:400]
except Exception as e:
    res["exc"]=repr(e); res["tb"]=traceback.format_exc()[-1500:]
json.dump(res,open(out,"w"),indent=1,default=str); os._exit(0)
