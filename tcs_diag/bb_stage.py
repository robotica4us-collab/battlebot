
import sys, os, json, time, faulthandler, hashlib
T=os.path.dirname(os.environ["BB_OUT"])
fh=open(T+"\\stack.txt","w")
faulthandler.dump_traceback_later(int(os.environ.get("BB_DUMP","150")), repeat=True, file=fh)
step=open(os.environ["BB_STEP"],"rb").read()
from steve_desktop import cam_engine
k=cam_engine.load_cam_kernel()
print("kernel",getattr(k,"__file__",k),flush=True)
t=time.time()
st=cam_engine.suggest_stock(step); print("stock",json.dumps(st,default=str)[:600],round(time.time()-t,1),flush=True)
stock_mm=cam_engine._stock_mm(list(st["stock_in"]))
t=time.time()
packed=cam_engine._read_step(k,step,stock_mm); f=packed["mill_features"]
print("read_step secs",round(time.time()-t,1),flush=True)
print("feature keys/counts",{kk:(len(v) if hasattr(v,"__len__") else v) for kk,v in f.items()},flush=True)
json.dump({"holes":f.get("holes"),"pockets":f.get("pockets")},open(T+"\\features.json","w"),default=str)
f=dict(f); f["machine_id"]="haas_vf4"
t=time.time()
try:
    plan,over=cam_engine._plan_mill(k,f); print("plan ok",round(time.time()-t,1),"overhang",over is not None,flush=True)
except Exception as e:
    print("PLAN EXC",type(e).__name__,getattr(e,"code",None),str(e)[:1500],getattr(e,"extra",None),round(time.time()-t,1),flush=True)
os._exit(0)
