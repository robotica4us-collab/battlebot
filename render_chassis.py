
# chassis-only renders (VTK, parallel projection). usage: render_chassis.py <corner_L|corner_R|iso> ; reads out_files/stl/chassis.stl
import vtk, sys
OUT="/workspace/battlebot/out_files/"
rd=vtk.vtkSTLReader(); rd.SetFileName(OUT+'stl/chassis.stl'); rd.Update()
n=vtk.vtkPolyDataNormals(); n.SetInputConnection(rd.GetOutputPort()); n.SetFeatureAngle(40); n.Update()
m=vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort())
a=vtk.vtkActor(); a.SetMapper(m); p=a.GetProperty(); p.SetColor(.93,.36,.05); p.SetAmbient(.25); p.SetDiffuse(.8); p.SetSpecular(.2)
ren=vtk.vtkRenderer(); ren.AddActor(a); ren.SetBackground(.62,.64,.68); ren.SetBackground2(.86,.88,.91); ren.GradientBackgroundOn()
rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetSize(1600,1100); rw.AddRenderer(ren)
cam=ren.GetActiveCamera(); cam.SetParallelProjection(True)
mode=sys.argv[1]
if mode.startswith('corner'):
    sx=-1.0 if mode.endswith('L') else 1.0
    cam.SetFocalPoint(sx*46,48,38); cam.SetPosition(sx*26+sx*30,48-70,38+85); cam.SetViewUp(0,0,1); cam.SetParallelScale(24)
else:
    cam.SetFocalPoint(0,30,24); cam.SetPosition(130,210,170); cam.SetViewUp(0,0,1); cam.SetParallelScale(100)
ren.ResetCameraClippingRange(); rw.Render()
f=vtk.vtkWindowToImageFilter(); f.SetInput(rw); f.Update()
w=vtk.vtkPNGWriter(); w.SetFileName(OUT+{'corner_L':'render_corner_L.png','corner_R':'render_corner_R.png','iso':'render_chassis_iso.png'}[mode]); w.SetInputConnection(f.GetOutputPort()); w.Write()
