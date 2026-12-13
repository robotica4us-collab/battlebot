
import faulthandler, os
_T=os.path.dirname(os.environ["BB_OUT"]); _fh=open(_T+"\\stack3.txt","w")
faulthandler.dump_traceback_later(int(os.environ.get("BB_DUMP","100")), repeat=True, file=_fh)

import sys, os, json, time, traceback, hashlib
home=os.environ["STEVE_CAM_HOME"]
out=os.environ["BB_OUT"]
mat=os.environ.get("BB_MAT") or None
step=open(os.environ["BB_STEP"],"rb").read()
res={"step_sha256":hashlib.sha256(step).hexdigest()[:16]}
def dump(path):
    json.dump(res,open(path,"w"),indent=1,default=str)
try:
    from steve_desktop import cam_engine, vf4_smart_setup as ss
    from steve_desktop.cam_engine import CamRefusal
    k=cam_engine.load_cam_kernel()
    res["kernel"]=None if k is None else getattr(k,"__file__",str(k))
    res["kernel_ver"]=str(getattr(k,"__version__",None))
    t0=time.time()
    try:
        sug=ss.suggest_setup(step,k,material=mat)
        res["suggest"]={kk:v for kk,v in sug.items() if kk not in("disclaimer",)}
        res["missing_pick"]=ss.missing_pick(sug)
        res["suggest_secs"]=round(time.time()-t0,1)
    except CamRefusal as e:
        res["suggest_refusal"]={"code":getattr(e,"code",None),"msg":str(e),"extra":getattr(e,"extra",None)}
        res["suggest_tb"]=traceback.format_exc()[-1500:]
        dump(out); os._exit(0)
    op=ss.operator_from_suggestion(sug)
    res["operator"]=op
    dump(out+".suggest")
    t0=time.time()
    try:
        r=cam_engine.program_part(step,op,kernel=k)
        res["job_complete"]=bool(r.job_complete)
        res["op2_required"]=getattr(r,"op2_required",None)
        res["available_setups"]=getattr(r,"available_setups",None)
        res["programs"]=[]
        for p in r.programs:
            d={}
            for a in dir(p):
                if a.startswith("_"): continue
                try: v=getattr(p,a)
                except Exception: continue
                if callable(v): continue
                if a=="nc":
                    nc=v or ""; d["nc_lines"]=nc.count("\n")
                    open(os.path.join(os.path.dirname(out),"%s.nc"%p.name),"w").write(nc); continue
                s=json.dumps(v,default=str)
                d[a]=v if len(s)<3000 else s[:3000]+"...[trunc]"
            res["programs"].append(d)
    except CamRefusal as e:
        res["post_refusal"]={"code":getattr(e,"code",None),"msg":str(e),"extra":getattr(e,"extra",None)}
        res["post_tb"]=traceback.format_exc()[-1500:]
    res["post_secs"]=round(time.time()-t0,1)
except Exception as e:
    res["exception"]=f"{type(e).__name__}: {e}"; res["tb"]=traceback.format_exc()[-2500:]
dump(out); os._exit(0)
