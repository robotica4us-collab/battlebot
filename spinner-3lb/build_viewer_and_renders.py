import cadquery as cq, vtk, math, json, zlib, base64, numpy as np
from cadquery import Vector
exec(open('spinner_revC.py').read().split('# Export STEPs')[0])

# ---- 1. VTK renders ----
def vmesh(shape):
    verts, tris = shape.tessellate(0.08, 0.2)
    pts = vtk.vtkPoints(); [pts.InsertNextPoint(v.x, v.y, v.z) for v in verts]
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3); [cells.InsertCellPoint(i) for i in t]
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SplittingOn(); n.SetFeatureAngle(38); n.ConsistencyOn(); n.AutoOrientNormalsOn(); n.Update()
    return n.GetOutput()

def render_vtk(path, items, pos, focal=(0,0,22), viewup=(0,0,1), zoom=1.18, size=(1600,1200)):
    ren = vtk.vtkRenderer(); ren.SetBackground(0.96, 0.96, 0.95)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(*size); win.AddRenderer(ren); win.SetMultiSamples(4)
    for shape, col in items:
        m = vtk.vtkPolyDataMapper(); m.SetInputData(vmesh(shape)); a = vtk.vtkActor(); a.SetMapper(m)
        p = a.GetProperty(); p.SetColor(*col); p.SetAmbient(0.32); p.SetDiffuse(0.68); p.SetSpecular(0.2); p.SetSpecularPower(25); p.SetInterpolationToPhong()
        ren.AddActor(a)
    cam = ren.GetActiveCamera(); cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*viewup)
    ren.ResetCamera(); cam.Zoom(zoom)
    ren.RemoveAllLights()
    for lp, inten in (((1,-1,1.5),0.7),((-1.2,-0.5,0.8),0.4),((0.2,1.2,-1.0),0.45)):
        Lt = vtk.vtkLight(); Lt.SetLightTypeToCameraLight(); Lt.SetPosition(*lp); Lt.SetFocalPoint(0,0,0); Lt.SetIntensity(inten); ren.AddLight(Lt)
    win.Render()
    img = vtk.vtkWindowToImageFilter(); img.SetInput(win); img.ReadFrontBufferOff(); img.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(img.GetOutputPort()); wr.Write()
    print("rendered", path)

COL = {"uhmw":(0.91,0.90,0.85),"lid":(0.84,0.84,0.80),"skirt":(0.90,0.34,0.12),"ti":(0.60,0.62,0.66),"steel":(0.45,0.46,0.50),"bearing":(0.85,0.68,0.22),"alu":(0.76,0.78,0.81),"motor":(0.16,0.16,0.19),"rubber":(0.10,0.10,0.10),"elec":(0.18,0.32,0.62),"pcb":(0.12,0.40,0.22)}
NW = lambda lst: cq.Compound.makeCompound([x.val() for x in lst])
asm_items = [
    (ch.val(), COL["uhmw"]), (lid.val(), COL["lid"]), (skirt.val(), COL["skirt"]), (pins_wp.val(), COL["ti"]),
    (blade_pl.val(), COL["ti"]), (hub.val(), COL["steel"]), (post_sleeve.val(), COL["steel"]), (post_core.val(), COL["alu"]),
    (k25.val(), COL["bearing"]), (NW(lt+ut), COL["bearing"]), (spacer.val(), COL["alu"]),
    (NW([shaft,collar,nut]), COL["steel"]), (NW([rotor,base]+gms), COL["motor"]), (NW(whs), COL["rubber"]),
    (NW(whubs), COL["bearing"]), (batt.val(), COL["elec"]), (NW([vortex,am1,am2]), COL["pcb"]),
]
render_vtk("outc/render_assembly_iso_revC.png", asm_items, (310,-370,290), zoom=1.18)
render_vtk("outc/render_chassis_interior_revC.png", [x for x in asm_items if x[1] != COL["lid"] and x[0] != blade_pl.val()], (240,-310,330), zoom=1.22)

# ---- 2. Routed 3D wires (through floor channel under 2812 boss, zero wheel-well/rotor crossings) ----
def tube(pts, r):
    vs = []
    for p in pts:
        v = Vector(*p)
        if not vs or (v - vs[-1]).Length > 1e-3: vs.append(v)
    parts = [cq.Solid.makeCylinder(r, (b-a).Length, a, (b-a).normalized()) for a,b in zip(vs,vs[1:])]
    parts += [cq.Solid.makeSphere(r, v, angleDegrees1=-90, angleDegrees2=90) for v in vs[1:-1]]
    s = parts[0]
    if len(parts) > 1: s = s.fuse(*parts[1:]).clean()
    return cq.Workplane(obj=s)

WR = {}
def wire(name, pts, r, mat, label): WR[name] = dict(s=tube(pts, r), mat=mat, label=label)
PH = ['yel','org','grn']
# Battery XT30 (0, 77.5, 22) -> right corridor (X=39..41, over right rib Z=19.5) -> rear switch (0, -81, 33.8)
wire('w_batt_pos', [(3,81,22),(35,78,22),(41,58,20),(41,10,19.5),(41,-10,19.5),(41,-56,22),(26,-78,30),(10,-81,33.8)], 1.5, 'red', 'Battery + (14 AWG) XT30 to switch')
wire('w_batt_neg', [(-3,81,22),(-35,78,22),(-41,58,20),(-41,10,19.5),(-41,-10,19.5),(-41,-56,22),(-26,-78,30),(-10,-81,33.8)], 1.5, 'black', 'Battery - (14 AWG) XT30 to switch')
# Switch -> Vortex weapon ESC + AM32 power bus
wire('w_sw_vtx_p', [(-10,-81,33.8),(-22,-78,30),(-24,-70,28)], 1.4, 'red', 'Switch to Vortex 80A +')
wire('w_sw_vtx_n', [(-10,-79,33.8),(-18,-76,28),(-18,-70,26)], 1.4, 'black', 'Switch to Vortex 80A -')
wire('w_bus_am_p', [(-10,-80,30),(0,-78,26),(4.5,-74,24),(12.5,-74,24)], 1.0, 'red', 'Power bus to AM32 ESCs +')
wire('w_bus_am_n', [(-10,-77,28),(0,-75,24),(4.5,-70,22),(12.5,-70,22)], 1.0, 'black', 'Power bus to AM32 ESCs -')
# 3 Weapon phase wires routed cleanly through the milled floor channel (X=-2..2, Z=9.2 < PAD_TOP 11.1) -> Vortex!
for i, xx in enumerate((-1.5, 0.0, 1.5)):
    wire('w_wphase%d'%i, [(xx,-13.2,9.6),(xx,-33.5,9.6),(xx-8,-54,9.6),(-15-4*i,-62.5,12.0)], 0.85, PH[i], '2812 weapon phase %d (in floor channel)'%(i+1))
# Drive motor phase wires (12x) -> left/right AM32 ESCs (am1 at X=4.5, am2 at X=12.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        tx = 4.5 if sx < 0 else 12.5
        for i, dz in enumerate((-2.0, 0.0, 2.0)):
            if sy < 0:
                pts = [(sx*5.5, -42+dz, 11.0), (sx*4.0, -54+dz, 11.0), (tx, -60+dz, 13.0+i)]
            else:
                xr = sx * (38.0 + i*1.3)
                pts = [(sx*5.5, 42+dz, 11.0), (sx*8.0, 32+dz, 8.0), (xr, 26, 8.0), (xr, 0, 19.5), (xr, -28, 8.0), (tx, -56+dz, 11.0+i)]
            wire('w_dphase_%d%d%d'%(sx>0, sy>0, i), pts, 0.75, PH[i], 'Drive 1806 phase wire')
# Receiver PWM signals (rx at X=18..43, Y=-69..-58) -> Vortex & AM32s
for i, (tx, ty) in enumerate([(-12,-67),(4.5,-66),(12.5,-66)]):
    wire('w_sig%d'%i, [(22+4*i,-63,11.5),(18,-62,15.0),(tx,ty,16.0)], 0.5, 'white', 'FS2A receiver PWM signal lead')

# Quick wire clash check against chassis & rotor & wheels
wbad = []
for k, v in WR.items():
    ws = v['s'].val(); wb = ws.BoundingBox()
    for nm, s in [("chassis",ch.val()),("rotor",rotor.val()),("batt",batt.val())]+[("wh%d"%i,w.val()) for i,w in enumerate(whs)]:
        sb = s.BoundingBox()
        if wb.xmax<sb.xmin or sb.xmax<wb.xmin or wb.ymax<sb.ymin or sb.ymax<wb.ymin or wb.zmax<sb.zmin or sb.zmax<wb.zmin: continue
        vol = ws.intersect(s).Volume()
        if vol > 0.5: wbad.append((k, nm, round(vol,1)))
print("WIRE CLASHES (vs chassis/rotor/batt/wheels):", wbad)

# ---- 3. Export compact WebGL viewer JSON ----
OUT = []
def pack(shape, tol=0.14, ang=0.35):
    v, t = shape.tessellate(tol, ang)
    V = np.array([[p.x,p.y,p.z] for p in v]); T = np.array(t, dtype=np.int64)
    q = np.round(V*100).astype('<i2')
    raw = np.array([len(V), len(T)], dtype='<u4').tobytes() + q.tobytes() + T.astype('<u2').tobytes()
    return base64.b64encode(zlib.compress(raw, 9)).decode()
def emit(name, shape, mat, ex, label, grp, tol=0.14, ang=0.35):
    OUT.append(dict(name=name, mat=mat, ex=[round(float(e),1) for e in ex], label=label, grp=grp, data=pack(shape, tol, ang)))

emit('chassis', ch.val(), 'uhmw', (0,0,0), 'UHMW round chassis 198 mm (7.80 in) OD, 0.08 in clearance', 'chassis', 0.12, 0.28)
emit('lid', lid.val(), 'uhmw', (0,0,75), 'UHMW lid 1/8 in', 'lid', 0.12, 0.28)
emit('skirt', skirt.val(), 'skirt', (0,0,-40), 'TPU skirt 204 mm (8.03 in) OD, 3 mm wall, 31 mm tall', 'skirt', 0.15, 0.35)
for i, pin in enumerate(pins_wp.solids().vals()):
    a = math.radians(PIN_ANG[i])
    emit(f'pin_{i}', pin, 'ti', (35*math.cos(a), 35*math.sin(a), -20), '1/8 x 3/8 in Grade 2 Ti dowel pin (McMaster 97395A863)', 'skirt', 0.15, 0.45)
emit('blade', blade_pl.val(), 'ti', (0,0,58), 'Ti-6Al-4V blade 254 x 38 x 4.75 mm', 'blade')
emit('hub', hub.val(), 'steel', (0,0,74), 'Hardened steel flanged blade hub (OD 33 x ID 29)', 'blade')
emit('post_sleeve', post_sleeve.val(), 'steel', (0,0,86), 'Hardened steel 25 mm bearing post sleeve', 'blade')
emit('post_core', post_core.val(), 'alu', (0,0,86), '7075-T6 lightweight bearing post core', 'blade')
emit('k25', k25.val(), 'bearing', (0,0,96), 'JLCMC J-BCWE-K25X29X13 needle bearing (25x29x13, 18,100 rpm)', 'blade')
emit('thrust', NW(lt+ut), 'bearing', (0,0,106), '2x JLCMC BCWD-0821 (AXK0821) thrust bearings + 4x AS0821 washers', 'blade')
emit('spacer', spacer.val(), 'alu', (0,0,114), '3 mm aluminium thrust spacer', 'blade')
emit('collar_nut', NW([collar,nut]), 'steel', (0,0,122), 'Shaft collar + M8 locknut', 'blade')
emit('shaft', shaft.val(), 'shaft', (0,0,0), 'Hardened 8 mm dead shaft fixed in braced boss', 'chassis')
emit('rotor', rotor.val(), 'motorblack', (0,0,0), 'Repeat 2812 hubmotor rotor (2.28 x 1.375 in)', 'weapon')
emit('motorbase', base.val(), 'motordark', (0,0,0), 'Repeat 2812 stator base', 'weapon')
for i, g in enumerate(gms):
    sx = 1 if g.val().BoundingBox().xmax > 0 else -1
    emit(f'gm_{i}', g.val(), 'motorblack', (sx*40,0,0), 'Repeat Compact 1806 Mk2 gearmotor (22 mm dia)', 'motors')
for i, g in enumerate(gshs):
    sx = 1 if g.val().BoundingBox().xmax > 0 else -1
    emit(f'gsh_{i}', g.val(), 'shaft', (sx*80,0,0), '6 mm hardened gearmotor shaft', 'wheels')
for i, w in enumerate(whs):
    sx = 1 if w.val().BoundingBox().xmax > 0 else -1
    emit(f'wh_{i}', w.val(), 'rubber', (sx*80,0,0), 'Repeat Rubber Flex Wheel 1.75 x 0.4 in', 'wheels', 0.2, 0.4)
for i, u in enumerate(whubs):
    sx = 1 if u.val().BoundingBox().xmax > 0 else -1
    emit(f'whub_{i}', u.val(), 'gold', (sx*85,0,0), 'Repeat Gold Clamp Hub 6 mm', 'wheels')
emit('gscrews', NW(gscrews), 'steel', (0,0,0), '16x M3 flush countersunk gearmotor screws', 'chassis', 0.2, 0.5)
emit('batt', batt.val(), 'lipo', (0,35,42), 'GNB 4S 650 mAh LiPo (63 x 21 x 30 mm, 2 mm GM & 3.9 mm lid clr)', 'elec')
emit('xt30', xt30.val(), 'xt30', (0,38,42), 'XT30 battery connector', 'elec')
emit('vortex', vortex.val(), 'pcb', (-25,-25,42), 'Vortex 80A weapon ESC (36.2 x 24.3 x 9 mm)', 'elec')
emit('am1', am1.val(), 'pcb', (0,-25,46), 'AM32 dual drive ESC #1 (28 x 20 x 5 mm)', 'elec')
emit('am2', am2.val(), 'pcb', (15,-25,46), 'AM32 dual drive ESC #2 (28 x 20 x 5 mm)', 'elec')
emit('rx', rx.val(), 'rx', (28,-25,42), 'Flysky FS2A receiver (25 x 11 x 5 mm)', 'elec')
emit('sw', sw.val(), 'nylon', (0,0,75), 'FingerTech mini switch (12.7 x 12.7 x 6.35 mm)', 'lid')
for k, v in WR.items():
    emit(k, v['s'].val(), v['mat'], (0,0,26), v['label'], 'wires', 0.16, 0.55)

json.dump(OUT, open('outc/spinner_revC_viewer_model.json', 'w'))
print("viewer JSON:", len(OUT), "meshes,", sum(len(o['data']) for o in OUT), "b64 chars")
