import os, sys, json, time, traceback, hashlib
REPO = "/workspace/rebrand-timecamsi/repo"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kwhl"))
sys.path.insert(0, REPO + "/src")
step_path = sys.argv[1]
step = open(step_path, "rb").read()
res = {"step": step_path, "step_sha256": hashlib.sha256(step).hexdigest(), "material": "plastic", "stock_in": [8.25, 8.25, 1.75], "mode": "Op1 only (+Z, setup 1)"}
def dump():
    json.dump(res, open(os.path.join(HERE, "op1_result.json"), "w"), indent=1, default=str)
from steve_desktop import cam_engine, vf4_smart_setup as ss, gcode_check
k = cam_engine.load_cam_kernel()
res["kernel_version"] = str(getattr(k, "__version__", None))
class Op1OnlyKernel:
    def __init__(self, inner): self._inner = inner; self.seen = []
    def __getattr__(self, name):
        attr = getattr(self._inner, name)
        if name != "plan_mill_ops": return attr
        def wrapped(*a, **kw):
            out = attr(*a, **kw)
            was_str = isinstance(out, str)
            plan = json.loads(out) if was_str else out
            if isinstance(plan, dict) and isinstance(plan.get("ops"), list):
                before = len(plan["ops"])
                plan["ops"] = [o for o in plan["ops"] if int(o.get("setup", 1)) == 1]
                self.seen.append((before, len(plan["ops"])))
            return json.dumps(plan) if was_str else plan
        return wrapped
kk = Op1OnlyKernel(k)
sug = ss.suggest_setup(step, kk, material="plastic")
res["suggest_summary"] = {x: sug.get(x) for x in ("add_op2", "op2_required", "available_setups", "stock_in", "grip_depth_in")}
op = ss.operator_from_suggestion(sug)
op["stock_in"] = [8.25, 8.25, 1.75]
t0 = time.time()
try:
    r = cam_engine.program_part(step, op, kernel=kk)
    res["job_complete"] = bool(getattr(r, "job_complete", None))
    res["programs"] = []
    for p in r.programs:
        d = {"name": p.name}
        for a in dir(p):
            if a.startswith("_"): continue
            try: v = getattr(p, a)
            except Exception: continue
            if callable(v): continue
            if a == "nc":
                nc = v or ""
                fn = os.path.join(HERE, "op1_%s.nc" % "".join(c if c.isalnum() or c in "-_." else "_" for c in p.name))
                open(fn, "w").write(nc)
                d["nc_file"] = fn; d["nc_lines"] = nc.count("\n")
                try:
                    an = gcode_check.analyze(nc, None, gcode_check.default_machine(None), p.name)
                    d["gcode_verify"] = {kk2: vv for kk2, vv in an.items() if kk2 not in ("moves", "toolpath", "segments")}
                except Exception as e:
                    d["gcode_verify_err"] = repr(e)
                continue
            s = json.dumps(v, default=str)
            d[a] = v if len(s) < 8000 else s[:8000] + "...[trunc]"
        res["programs"].append(d)
    for a in ("warnings", "plan", "status", "holds"):
        if hasattr(r, a):
            try: res["r_" + a] = json.loads(json.dumps(getattr(r, a), default=str)[:8000]) if len(json.dumps(getattr(r, a), default=str)) < 8000 else json.dumps(getattr(r, a), default=str)[:8000]
            except Exception: pass
except Exception as e:
    res["post_error"] = {"type": type(e).__name__, "code": getattr(e, "code", None), "msg": str(e)}
    res["post_tb"] = traceback.format_exc()[-3000:]
res["plan_filter_seen"] = kk.seen
res["post_secs"] = round(time.time() - t0, 1)
dump()
print(json.dumps({x: res.get(x) for x in ("post_error", "plan_filter_seen", "post_secs", "job_complete")}))
for p in res.get("programs", []): print(p["name"], p.get("nc_file"), p.get("nc_lines"))
