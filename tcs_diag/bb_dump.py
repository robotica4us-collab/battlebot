
import os, json
T=os.path.dirname(os.environ["BB_OUT"])
from steve_desktop import cam_engine
k=cam_engine.load_cam_kernel()
step=open(os.environ["BB_STEP"],"rb").read()
st=cam_engine.suggest_stock(step)
packed=cam_engine._read_step(k,step,cam_engine._stock_mm(list(st["stock_in"])))
f=dict(packed["mill_features"])
json.dump({"bands":f["profile_bands"],"outside":f.get("outside_profile") if not isinstance(f.get("outside_profile"),bool) else None,"part":f.get("part"),"holes":f.get("holes"),"pockets":f.get("pockets")},open(T+"\\feat_full.json","w"),default=str)
os._exit(0)
