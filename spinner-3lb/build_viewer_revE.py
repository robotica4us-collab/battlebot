import cadquery as cq, vtk, math, json, zlib, base64, numpy as np
from cadquery import Vector
exec(open('spinner_revE.py').read().split('# Export STEPs')[0])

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

COL = {"uhmw":(0.91,0.90,0.85),"mount":(0.76,0.82,0.88),"lid":(0.84,0.84,0.80),"skirt":(0.90,0.34,0.12),"ti":(0.60,0.62,0.66),"steel":(0.45,0.46,0.50),"bearing":(0.85,0.68,0.22),"alu":(0.76,0.78,0.81),"motor":(0.16,0.16,0.19),"rubber":(0.10,0.10,0.10),"elec":(0.18,0.32,0.62),"pcb":(0.12,0.40,0.22)}
NW = lambda lst: cq.Compound.makeCompound([x.val() for x in lst])
asm_items = [
    (ch.val(), COL["uhmw"]), (NW(dm_mounts), COL["mount"]), (lid.val(), COL["lid"]), (skirt.val(), COL["skirt"]),
    (blade_pl.val(), COL["ti"]), (plate.val(), COL["alu"]),
    (NW([bolt, washer, nut, mwash]), COL["steel"]), (NW([rotor, base] + gms), COL["motor"]),
    (NW(whs), COL["rubber"]), (NW(whubs), COL["bearing"]), (NW(gshs), COL["steel"]),
    (NW(dm_lscrews + dm_fscrews + lscrews + bscrews + mscrews + gscrews), COL["steel"]),
    (NW(inserts + dm_inserts), COL["bearing"]),
    (batt.val(), COL["elec"]), (NW([vortex, dominion]), COL["pcb"]), (rx.val(), COL["elec"]), (sw.val(), COL["motor"]),
]
render_vtk("oute/render_assembly_iso_revE.png", asm_items, (310,-370,290), zoom=1.18)

# ---- 2. Routed wires from wires_revE.py (already clash checked) ----
_w = open('wires_revE.py').read()
exec(_w.split('def tube(pts, r):')[1].split('# --- ONE clash check')[0].replace('', 'def tube(pts, r):', 1))

WC={"red":(0.75,0.06,0.06),"black":(0.05,0.05,0.05),"yel":(0.92,0.78,0.10),"org":(0.92,0.42,0.08),"grn":(0.10,0.55,0.18),"white":(0.92,0.92,0.90)}
render_vtk("oute/render_chassis_interior_revE.png", [x for x in asm_items if x[1] != COL["lid"] and x[1] != COL["ti"]] + [(v["s"].val(), WC[v["mat"]]) for v in WR.values()], (240,-310,330), zoom=1.22)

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

emit('chassis', ch.val(), 'uhmw', (0,0,0), 'UHMW round chassis 198 mm OD (3-axis millable, 4 open drop-in motor mount slots)', 'chassis', 0.12, 0.28)
for i, d in enumerate(dm_mounts):
    sx = 1 if d.val().BoundingBox().xmax > 0 else -1
    emit(f'drive_mount_{i}', d.val(), 'uhmw', (sx*14,0,34), 'Drop-in UHMW drive motor mount block (qty 4 identical, 2x M3 floor + 2x M3 lid)', 'mounts', 0.12, 0.28)
emit('dm_inserts', NW(dm_inserts), 'gold', (0,0,34), '16x M3 heat-set inserts in drive motor mounts', 'mounts', 0.2, 0.5)
emit('dm_lid_screws', NW(dm_lscrews), 'steel', (0,0,82), '8x M3x6 BHCS tying Ti lid to drive motor mounts', 'lid', 0.2, 0.5)
emit('dm_floor_screws', NW(dm_fscrews), 'steel', (0,0,-24), '8x M3x10 flush FHCS tying UHMW floor to drive motor mounts', 'mounts', 0.2, 0.5)
emit('lid', lid.val(), 'ti', (0,0,75), 'Ti-6Al-4V lid, 2 identical 0.040 in halves, 8x rim M3 + 8x drive-mount M3', 'lid', 0.12, 0.28)
emit('skirt', skirt.val(), 'skirt', (0,0,-40), 'TPU skirt 204 mm OD, 3 mm wall, 31 mm tall, glued', 'skirt', 0.15, 0.35)
emit('blade', blade_pl.val(), 'ti', (0,0,58), 'Ti-6Al-4V blade 254 x 38 x 4.75 mm (45.25 mm 2812 bore + key notches), 28 deg top-face bevel on both leading edges, 0.028 in land', 'blade')
emit('rotor', rotor.val(), 'motorblack', (0,0,0), 'Repeat 2812 800kv hubmotor rotor', 'weapon')
emit('motorbase', base.val(), 'motordark', (0,0,0), 'Repeat 2812 stator base', 'weapon')
emit('clamp_plate', plate.val(), 'alu', (0,0,-28), '32 mm x 1/8 in Al weapon clamp plate', 'weapon')
emit('shoulder_screw', bolt.val(), 'steel', (0,0,-38), '5/16 x 2 in alloy steel shoulder screw', 'weapon')
emit('top_nut_washers', NW([mwash, washer, nut]), 'steel', (0,0,92), '2812 top washer + M8 washer + 1/4-20 locknut', 'weapon')
emit('weapon_screws', NW(mscrews + bscrews), 'steel', (0,0,58), '4x M4x16 motor screws + 4x M5x12 blade screws', 'weapon', 0.2, 0.5)
emit('lid_rim_screws', NW(lscrews), 'steel', (0,0,82), '8x M3x6 BHCS rim lid screws', 'lid', 0.2, 0.5)
for i, g in enumerate(gms):
    sx = 1 if g.val().BoundingBox().xmax > 0 else -1
    emit(f'gm_{i}', g.val(), 'motorblack', (sx*40,0,0), 'Repeat Compact Brushed gearmotor (22 mm body, 4 mm shaft)', 'motors')
for i, g in enumerate(gshs):
    sx = 1 if g.val().BoundingBox().xmax > 0 else -1
    emit(f'gsh_{i}', g.val(), 'shaft', (sx*80,0,0), '4 mm hardened gearmotor shaft', 'wheels')
for i, w in enumerate(whs):
    sx = 1 if w.val().BoundingBox().xmax > 0 else -1
    emit(f'wh_{i}', w.val(), 'rubber', (sx*80,0,0), 'Repeat Rubber Flex Wheel 1.75 x 0.4 in', 'wheels', 0.2, 0.4)
for i, u in enumerate(whubs):
    sx = 1 if u.val().BoundingBox().xmax > 0 else -1
    emit(f'whub_{i}', u.val(), 'gold', (sx*85,0,0), 'Repeat Gold Clamp Hub 4 mm', 'wheels')
emit('gscrews', NW(gscrews), 'steel', (0,0,34), '16x M2x10 flush FHCS gearmotor screws (into mount blocks)', 'mounts', 0.2, 0.5)
emit('batt', batt.val(), 'lipo', (0,35,42), 'GNB 4S 1100 mAh LiHV (62 x 33 x 25 mm, mounted 62 x 25 x 33)', 'elec')
emit('xt30', xt30.val(), 'xt30', (0,38,42), 'XT30 battery connector (beside +X battery end)', 'elec')
emit('vortex', vortex.val(), 'pcb', (-25,-25,42), 'Vortex 80A weapon ESC', 'elec')
emit('dominion', dominion.val(), 'pcb', (0,-25,46), 'Repeat Dominion Dual Brushed Drive ESC', 'elec')
emit('rx', rx.val(), 'rx', (28,-25,42), 'Flysky FS2A receiver', 'elec')
emit('sw', sw.val(), 'nylon', (0,0,75), 'FingerTech mini switch', 'lid')
for k, v in WR.items():
    emit(k, v['s'].val(), v['mat'], (0,0,26), v['label'], 'wires', 0.16, 0.55)

json.dump(OUT, open('viewer/spinner_revE_viewer_model.json', 'w'))
print("viewer JSON:", len(OUT), "meshes,", sum(len(o['data']) for o in OUT), "b64 chars")
