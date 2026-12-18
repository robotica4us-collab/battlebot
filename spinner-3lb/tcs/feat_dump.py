import sys, json, os
sys.path.insert(0, "/workspace/rebrand-timecamsi/repo/src")
from steve_desktop import cam_engine
step = open(sys.argv[1], "rb").read()
k = cam_engine.load_cam_kernel()
out = {}
try:
    work, side = cam_engine.op3_split(step)
    out["side_split"] = side
except Exception as e:
    out["side_split_err"] = repr(e)
try:
    out["manual"] = cam_engine.op3_manual(step)
except Exception as e:
    out["manual_err"] = repr(e)
st = cam_engine.suggest_stock(step)
packed = cam_engine._read_step(k, step, cam_engine._stock_mm([8.25, 8.25, 1.75]))
f = dict(packed["mill_features"])
out["feature_keys"] = {kk: (len(v) if isinstance(v, (list, dict)) else v) for kk, v in f.items()}
out["holes"] = f.get("holes")
out["pockets"] = f.get("pockets")
json.dump(out, open("features.json", "w"), indent=1, default=str)
print("ok")
