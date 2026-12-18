import os, sys, json, time, traceback, hashlib
REPO = "/workspace/rebrand-timecamsi/repo"
sys.path.insert(0, REPO + "/src")
OUT = os.path.dirname(os.path.abspath(__file__))
step_path = sys.argv[1]
step = open(step_path, "rb").read()
mat = sys.argv[2] if len(sys.argv) > 2 else None
res = {"step": step_path, "step_sha256": hashlib.sha256(step).hexdigest(), "material_requested": mat}
def dump():
    json.dump(res, open(os.path.join(OUT, "tcs_result.json"), "w"), indent=1, default=str)
try:
    from steve_desktop import cam_engine, vf4_smart_setup as ss, gcode_check
    k = cam_engine.load_cam_kernel()
    res["kernel"] = getattr(k, "__file__", str(k)); res["kernel_version"] = str(getattr(k, "__version__", None))
    try:
        st = cam_engine.suggest_stock(step); res["suggest_stock"] = st
    except Exception as e:
        res["suggest_stock_err"] = repr(e)
    t0 = time.time()
    try:
        sug = ss.suggest_setup(step, k, material=mat)
        res["suggest"] = sug
        res["missing_pick"] = ss.missing_pick(sug)
    except Exception as e:
        res["suggest_error"] = {"type": type(e).__name__, "code": getattr(e, "code", None), "msg": str(e), "extra": getattr(e, "extra", None)}
        res["suggest_tb"] = traceback.format_exc()[-2500:]
        dump(); sys.exit(0)
    res["suggest_secs"] = round(time.time() - t0, 1)
    dump()
    op = ss.operator_from_suggestion(sug)
    res["operator"] = op
    if len(sys.argv) > 3:
        op["stock_in"] = [float(v) for v in sys.argv[3].split(",")]
        res["operator_stock_override"] = op["stock_in"]
    t0 = time.time()
    try:
        r = cam_engine.program_part(step, op, kernel=k)
        res["job_complete"] = bool(r.job_complete)
        res["op2_required"] = getattr(r, "op2_required", None)
        res["available_setups"] = getattr(r, "available_setups", None)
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
                    d["nc_lines"] = nc.count("\n")
                    open(os.path.join(OUT, "%s.nc" % p.name), "w").write(nc)
                    try:
                        an = gcode_check.analyze(nc, None, gcode_check.default_machine(None), p.name)
                        d["gcode_verify"] = {kk: vv for kk, vv in an.items() if kk not in ("moves", "toolpath", "segments")}
                    except Exception as e:
                        d["gcode_verify_err"] = repr(e)
                    continue
                s = json.dumps(v, default=str)
                d[a] = v if len(s) < 6000 else s[:6000] + "...[trunc]"
            res["programs"].append(d)
    except Exception as e:
        res["post_error"] = {"type": type(e).__name__, "code": getattr(e, "code", None), "msg": str(e), "extra": getattr(e, "extra", None)}
        res["post_tb"] = traceback.format_exc()[-3000:]
    res["post_secs"] = round(time.time() - t0, 1)
except Exception as e:
    res["exception"] = "%s: %s" % (type(e).__name__, e); res["tb"] = traceback.format_exc()[-3000:]
dump()
