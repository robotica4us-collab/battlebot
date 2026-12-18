import sys, json, os
sys.path.insert(0, "/workspace/rebrand-timecamsi/repo/src")
from steve_desktop import cam_engine
step = open(sys.argv[1], "rb").read()
k = cam_engine.load_cam_kernel()
out = {}
orig = cam_engine._validate_plan_coverage
def wrap(plan, *a, **kw):
    try:
        ops = plan.get("ops") or plan.get("operations") or []
        out["plan_keys"] = list(plan.keys())
        out["ops"] = [{kk: vv for kk, vv in o.items() if not isinstance(vv, (list, dict)) or kk in ("tool",)} for o in ops]
        out["refusals"] = plan.get("refusals")
        out["warnings"] = plan.get("warnings"); out["notes"] = plan.get("notes")
        out["setups"] = plan.get("setups")
    except Exception as e:
        out["wrap_err"] = repr(e)
    json.dump(out, open("plan.json", "w"), indent=1, default=str)
    return orig(plan, *a, **kw)
cam_engine._validate_plan_coverage = wrap
from steve_desktop import vf4_smart_setup as ss
sug = ss.suggest_setup(step, k, material="plastic")
op = ss.operator_from_suggestion(sug); op["stock_in"] = [8.25, 8.25, 1.75]
try:
    r = cam_engine.program_part(step, op, kernel=k)
    out["posted"] = True
except Exception as e:
    out["post_exc"] = "%s %s" % (getattr(e, "code", ""), str(e))
json.dump(out, open("plan.json", "w"), indent=1, default=str)
print("done")
