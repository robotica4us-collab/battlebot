
import json, math
mp=json.load(open("/workspace/battlebot/out_files/massprops.json"))
J=mp["J_kgm2"]; r=mp["drum_tip_r_mm"]/1000
kv=1800; ratio=36/18; Rm=0.05; Ilim=45.0   # Rm = ASSUMED winding+ESC+battery resistance (ohm); Ilim = weapon ESC rating
Kt=60/(2*math.pi*kv)
out={}
for V,lab in ((14.8,"4S nominal"),(16.8,"4S full")):
    w_nl=kv*V*2*math.pi/60/ratio
    w=0; t=0; dt=1e-4; t90=None
    while t<10:
        wm=w*ratio; I=min(Ilim,max(0,(V-wm/(kv*2*math.pi/60))/Rm)); Tq=Kt*I*ratio*0.9
        w+=Tq/J*dt; t+=dt
        if t90 is None and w>=0.9*w_nl: t90=t; break
    w_op=0.9*w_nl
    out[lab]=dict(drum_rpm_noload=round(w_nl*60/2/math.pi), drum_rpm_at_90pct=round(w_op*60/2/math.pi), tip_speed_mps=round(w_op*r,1),
                  energy_J=round(0.5*J*w_op**2,1), spinup_to_90pct_s=round(t90,2))
out["inputs"]=dict(J_kgm2=J, tip_radius_mm=r*1000, kv=kv, ratio="18T:36T (2:1)", Kt=round(Kt,5), R_assumed_ohm=Rm, I_limit_A=Ilim, belt_eff=0.9)
json.dump(out,open("/workspace/battlebot/out_files/weapon_math.json","w"),indent=1); print(json.dumps(out))
