
import vtk, json, sys, math, os, numpy as np
from vtk.util.numpy_support import numpy_to_vtk
from PIL import Image, ImageFilter
STL="/workspace/battlebot/out_files/stl"; OUT="/workspace/battlebot/out_files"
man=json.load(open(STL+"/manifest.json"))
# material: (rgb, ambient, diffuse, specular, spec_power)
MAT=dict(uhmw=((.93,.36,.05),.25,.80,.22,18), ti=((.60,.61,.63),.25,.70,.75,45), drum=((1,.76,.04),.25,.75,.65,60),
         steel=((.50,.52,.56),.20,.60,.90,70), motor=((.18,.19,.22),.2,.7,.5,40), rubber=((.035,.035,.04),.2,.75,.12,12),
         gold=((.80,.60,.15),.2,.7,.8,60), red=((.62,.07,.06),.2,.7,.5,40), blue=((.08,.2,.7),.2,.7,.4,30), pcb=((.07,.38,.2),.2,.7,.3,25),
         dark=((.07,.07,.09),.2,.7,.3,25), silver=((.78,.78,.8),.2,.6,.8,60), brass=((.78,.57,.2),.2,.65,.85,60))
def load(nm):
    rd=vtk.vtkSTLReader(); rd.SetFileName(f"{STL}/{nm}.stl"); rd.Update()
    cl=vtk.vtkCleanPolyData(); cl.SetInputConnection(rd.GetOutputPort()); cl.SetTolerance(1e-5)
    nr=vtk.vtkPolyDataNormals(); nr.SetInputConnection(cl.GetOutputPort()); nr.SetFeatureAngle(38); nr.SplittingOn(); nr.ConsistencyOn(); nr.AutoOrientNormalsOff(); nr.ComputePointNormalsOn()
    nr.Update(); return cl, nr.GetOutput()
def brushed(h=512,w=512):
    rng=np.random.default_rng(3); a=rng.normal(size=(h,w)).astype(np.float32)
    k=np.ones(61,dtype=np.float32)/61; a=np.apply_along_axis(lambda r: np.convolve(np.concatenate([r[-30:],r,r[:30]]),k,'valid'),1,a)
    a=(a-a.min())/(a.max()-a.min()); g=(0.82+0.18*a)*255
    img=np.stack([g,g,g],-1).astype(np.uint8); return img
def build(view, ss, lid_on, W, Hh, ground_z=-3.2, mode="beauty"):
    ren=vtk.vtkRenderer(); rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetMultiSamples(0); rw.SetSize(W*ss,Hh*ss); rw.AddRenderer(ren)
    ren.SetBackground(.62,.64,.68); ren.SetBackground2(.86,.88,.91); ren.GradientBackgroundOn()
    for nm,m in man.items():
        if not lid_on and (nm=="lid" or nm.startswith("lid_screw")): continue
        clean,pd=load(nm); col,amb,dif,spc,pw=MAT[m]
        mp=vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.SetScalarVisibility(0)
        mp.SetResolveCoincidentTopologyToPolygonOffset(); mp.SetRelativeCoincidentTopologyPolygonOffsetParameters(1.0,1.0)
        ac=vtk.vtkActor(); ac.SetMapper(mp); p=ac.GetProperty(); p.SetColor(*col); p.SetAmbient(amb); p.SetDiffuse(dif); p.SetSpecular(spc); p.SetSpecularPower(pw); p.SetSpecularColor(1,1,1)
        if nm=="lid":
            tm=vtk.vtkTextureMapToPlane(); tm.SetInputData(pd); tm.SetOrigin(-70,-50,0); tm.SetPoint1(70,-50,0); tm.SetPoint2(-70,50,0); tm.Update()
            mp.SetInputData(tm.GetOutput())
            arr=brushed(); im=vtk.vtkImageData(); im.SetDimensions(512,512,1); im.GetPointData().SetScalars(numpy_to_vtk(arr.reshape(-1,3),deep=1,array_type=vtk.VTK_UNSIGNED_CHAR)); im.GetPointData().GetScalars().SetNumberOfComponents(3)
            tx=vtk.vtkTexture(); tx.SetInputData(im); tx.InterpolateOn(); tx.RepeatOn(); ac.SetTexture(tx)
        if mode in("edges","mask"):
            p.SetColor(1,1,1); p.SetAmbient(1); p.SetDiffuse(0); p.SetSpecular(0); p.LightingOff(); ac.SetTexture(None)
        ren.AddActor(ac)
        if mode!="edges": continue
        fe=vtk.vtkFeatureEdges(); fe.SetInputConnection(clean.GetOutputPort()); fe.BoundaryEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(42); fe.NonManifoldEdgesOff(); fe.ManifoldEdgesOff(); fe.ColoringOff()
        lm=vtk.vtkPolyDataMapper(); lm.SetInputConnection(fe.GetOutputPort()); lm.SetScalarVisibility(0)
        lm.SetResolveCoincidentTopologyToPolygonOffset(); lm.SetRelativeCoincidentTopologyLineOffsetParameters(-1.0,-1.0)
        la=vtk.vtkActor(); la.SetMapper(lm); lp=la.GetProperty(); lp.SetColor(.05,.05,.06); lp.SetLineWidth(1.3*ss); lp.SetAmbient(1); lp.SetDiffuse(0); lp.SetSpecular(0); lp.LightingOff()
        ren.AddActor(la)
    # 3-point lighting (directional, scene lights)
    ren.AutomaticLightCreationOff()
    def light(pos,fp,inten,col):
        l=vtk.vtkLight(); l.SetLightTypeToSceneLight(); l.SetPosition(*pos); l.SetFocalPoint(*fp); l.SetIntensity(inten); l.SetColor(*col); l.SetPositional(0); ren.AddLight(l); return l
    fp=(0,35,14)
    light((300,250,360),fp,1.0,(1,.97,.92))     # key (warm, casts shadows)
    light((-320,300,150),fp,.42,(.85,.9,1))      # fill (cool, soft)
    light((60,-300,200),fp,.55,(1,1,1))          # rim / back
    if mode=="beauty":
        if os.environ.get("VSHADOW","0")=="1":
            seq=vtk.vtkSequencePass(); col=vtk.vtkRenderPassCollection(); sm=vtk.vtkShadowMapPass(); col.AddItem(sm.GetShadowMapBakerPass()); col.AddItem(sm); seq.SetPasses(col)
            sm.GetShadowMapBakerPass().SetResolution(4096)
            cp=vtk.vtkCameraPass(); cp.SetDelegatePass(seq)
            ssao=vtk.vtkSSAOPass(); ssao.SetRadius(9.0); ssao.SetBias(0.4); ssao.SetKernelSize(128); ssao.SetBlur(True); ssao.SetDelegatePass(cp); ren.SetPass(ssao)
        else:
            ren.UseSSAOOn(); ren.SetSSAORadius(9.0); ren.SetSSAOBias(0.4); ren.SetSSAOKernelSize(128); ren.SSAOBlurOn()
        ren.UseFXAAOn()
    else:
        ren.SetBackground(*((1,1,1) if mode=="edges" else (0,0,0))); ren.GradientBackgroundOff()
    cam=ren.GetActiveCamera(); cam.SetFocalPoint(*view["fp"]); cam.SetPosition(*view["pos"]); cam.SetViewUp(*view.get("up",(0,0,1)))
    if view.get("parallel"): cam.ParallelProjectionOn(); cam.SetParallelScale(view["scale"])
    else: cam.SetViewAngle(view["fov"])
    ren.ResetCameraClippingRange(); return rw,ren
def grab(view,lid_on,W,Hh,ss,mode):
    rw,ren=build(view,ss,lid_on,W,Hh,mode=mode); rw.Render()
    f=vtk.vtkWindowToImageFilter(); f.SetInput(rw); f.SetInputBufferTypeToRGB(); f.ReadFrontBufferOff(); f.Update()
    im=f.GetOutput(); d=im.GetDimensions(); a=vtk.util.numpy_support.vtk_to_numpy(im.GetPointData().GetScalars()).reshape(d[1],d[0],3)[::-1]
    return Image.fromarray(a.copy())
KEY=np.array([300.,250.,360.]); FPT=np.array([0.,35.,14.]); ZG=-3.2
def shadow_img(view,lid_on,W,Hh,n=72,spread=0.12):
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetMultiSamples(0); rw.SetSize(W,Hh); ren=vtk.vtkRenderer(); rw.AddRenderer(ren); ren.SetBackground(1,1,1); ren.AutomaticLightCreationOff()
    acts=[]
    for nm in man:
        if not lid_on and (nm=="lid" or nm.startswith("lid_screw")): continue
        clean,pd=load(nm); mp=vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.SetScalarVisibility(0); a=vtk.vtkActor(); a.SetMapper(mp)
        q=a.GetProperty(); q.SetColor(0,0,0); q.SetAmbient(1); q.SetDiffuse(0); q.SetSpecular(0); q.LightingOff(); ren.AddActor(a); acts.append(a)
    cam=ren.GetActiveCamera(); cam.SetFocalPoint(*view["fp"]); cam.SetPosition(*view["pos"]); cam.SetViewUp(*view.get("up",(0,0,1)))
    if view.get("parallel"): cam.ParallelProjectionOn(); cam.SetParallelScale(view["scale"])
    else: cam.SetViewAngle(view["fov"])
    ren.ResetCameraClippingRange()
    d0=(FPT-KEY); d0/=np.linalg.norm(d0); u=np.cross(d0,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(d0,u)
    rng=np.random.default_rng(7); acc=np.zeros((Hh,W),np.float32)
    for i in range(n):
        r=spread*math.sqrt((i+.5)/n); th=i*2.399963; d=d0+r*(math.cos(th)*u+math.sin(th)*v); d/=np.linalg.norm(d)
        M=vtk.vtkMatrix4x4(); M.Identity()
        M.SetElement(0,2,-d[0]/d[2]); M.SetElement(0,3,d[0]/d[2]*ZG); M.SetElement(1,2,-d[1]/d[2]); M.SetElement(1,3,d[1]/d[2]*ZG)
        M.SetElement(2,2,0); M.SetElement(2,3,ZG)
        for a in acts: a.SetUserMatrix(M)
        rw.Render(); f=vtk.vtkWindowToImageFilter(); f.SetInput(rw); f.SetInputBufferTypeToRGB(); f.ReadFrontBufferOff(); f.Update()
        im=f.GetOutput(); dd=im.GetDimensions(); a_=vtk.util.numpy_support.vtk_to_numpy(im.GetPointData().GetScalars()).reshape(dd[1],dd[0],3)[::-1,:,0]
        acc+=a_.astype(np.float32)/255.0
    return acc/n
def shoot(view,fname,lid_on,W=1920,Hh=1440,ss=2):
    beauty=grab(view,lid_on,W,Hh,ss,"beauty"); edges=grab(view,lid_on,W,Hh,ss,"edges"); mask=grab(view,lid_on,W,Hh,ss,"mask")
    e=np.asarray(edges).astype(np.float32)/255.0; b=np.asarray(beauty).astype(np.float32)
    m=np.asarray(mask)[...,0].astype(np.float32)/255.0
    e=0.10+0.90*e   # dark outline, never pure black
    sh=np.asarray(Image.fromarray((shadow_img(view,lid_on,W*ss,Hh*ss)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7*ss)))/255.0
    dark=1-0.50*(1-sh)*(1-m)                    # soft contact/cast shadow on the backdrop only
    comp=(b*e*dark[...,None]).clip(0,255).astype(np.uint8)
    img=Image.fromarray(comp).resize((W,Hh),Image.LANCZOS)
    # soft vignette
    yy,xx=np.mgrid[0:Hh,0:W]; r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-Hh/2)/(Hh/2))**2); v=1-0.16*np.clip(r-0.35,0,1)**1.5
    arr=(np.asarray(img).astype(np.float32)*v[...,None]).clip(0,255).astype(np.uint8)
    Image.fromarray(arr).save(fname); print("saved",fname)
V=dict(
 iso_on=dict(fp=(0,38,16),pos=(-250,330,215),fov=24),
 iso_off=dict(fp=(0,38,16),pos=(-225,335,255),fov=24),
 top=dict(fp=(0,38,0),pos=(0,38,600),up=(0,1,0),parallel=True,scale=100))
if __name__=="__main__":
    which=sys.argv[1]; ss=int(sys.argv[2]); W=int(sys.argv[3]); Hh=int(sys.argv[4])
    name={"iso_on":"render_lid_on_iso","iso_off":"render_lid_off_iso","top":"render_lid_off_top"}[which]
    shoot(V[which],f"{OUT}/{name}.png",which=="iso_on",W,Hh,ss)
