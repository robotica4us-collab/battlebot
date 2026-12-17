
import cadquery as cq, vtk, sys
COL={"uhmw":(0.9,0.9,0.86),"ti":(0.62,0.64,0.68),"motor":(0.22,0.22,0.25),"rubber":(0.12,0.12,0.12),"elec":(0.35,0.5,0.75)}
def mesh(shape):
    verts,tris=shape.tessellate(0.03,0.1)
    pts=vtk.vtkPoints(); [pts.InsertNextPoint(v.x,v.y,v.z) for v in verts]
    cells=vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3); [cells.InsertCellPoint(i) for i in t]
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n=vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SplittingOn(); n.SetFeatureAngle(35); n.ConsistencyOn(); n.AutoOrientNormalsOn(); n.Update()
    return n.GetOutput()
def edges(shape):
    pts=vtk.vtkPoints(); lines=vtk.vtkCellArray()
    for e in shape.Edges():
        k=max(2,int(e.Length()/0.5)+1) if e.geomType()!='LINE' else 2
        ids=[pts.InsertNextPoint(*e.positionAt(i/(k-1)).toTuple()) for i in range(k)]
        lines.InsertNextCell(len(ids)); [lines.InsertCellPoint(i) for i in ids]
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetLines(lines); return pd
def load(f): return cq.importers.importStep(f).val()
def render(path, items, position, zoom=1.0, size=(1600,1200)):
    ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1)
    win=vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetSize(*size); win.AddRenderer(ren); win.SetMultiSamples(8)
    bbs=[]
    for shape,col in items:
        m=vtk.vtkPolyDataMapper(); m.SetInputData(mesh(shape)); a=vtk.vtkActor(); a.SetMapper(m)
        p=a.GetProperty(); p.SetColor(*col); p.SetAmbient(0.28); p.SetDiffuse(0.72); p.SetSpecular(0.2 if col==COL["ti"] else 0.1); p.SetSpecularPower(25); p.SetInterpolationToPhong()
        ren.AddActor(a)
        em=vtk.vtkPolyDataMapper(); em.SetInputData(edges(shape)); em.SetResolveCoincidentTopologyToPolygonOffset(); em.SetRelativeCoincidentTopologyLineOffsetParameters(-2,-2)
        ea=vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.15,0.15,0.15); ea.GetProperty().SetLineWidth(1.3); ea.GetProperty().LightingOff(); ren.AddActor(ea)
    cam=ren.GetActiveCamera(); cam.SetPosition(*position); cam.SetFocalPoint(0,0,20); cam.SetViewUp(0,0,1)
    ren.ResetCamera(); cam.Zoom(zoom)
    ren.RemoveAllLights()
    for pos,inten in (((1,-1,1.5),0.75),((-1.2,-0.6,0.8),0.35),((0.2,1.2,0.6),0.3)):
        Lt=vtk.vtkLight(); Lt.SetLightTypeToCameraLight(); Lt.SetPosition(*pos); Lt.SetFocalPoint(0,0,0); Lt.SetIntensity(inten); ren.AddLight(Lt)
    win.Render()
    img=vtk.vtkWindowToImageFilter(); img.SetInput(win); img.ReadFrontBufferOff(); img.Update()
    wr=vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(img.GetOutputPort()); wr.Write(); print('wrote',path)
G={k:load("out/g_%s.step"%k) for k in COL}
render("out/render_assembly_iso.png",[(G[k],COL[k]) for k in COL],(260,-330,260),zoom=1.25)
ch=load("out/chassis_uhmw_1p5in.step")
render("out/render_chassis_iso.png",[(ch,COL["uhmw"])],(200,-260,300),zoom=1.3)
bl=load("out/blade_ti64_0p187in.step")
render("out/render_blade.png",[(bl,COL["ti"])],(120,-220,260),zoom=1.05)
