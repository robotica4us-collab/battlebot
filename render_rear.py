# Rear views using the same VTK setup/look as render_vtk.py. usage: render_rear.py <view> [ss] [W] [H]
import sys, math, numpy as np, vtk
sys.argv=[sys.argv[0]]+sys.argv[1:]
import render_vtk as R

def pts(lid_on):
    P=[]
    for nm in R.man:
        if not lid_on and (nm=='lid' or nm.startswith('lid_screw')): continue
        rd=vtk.vtkSTLReader(); rd.SetFileName(f'{R.STL}/{nm}.stl'); rd.Update()
        pd=rd.GetOutput(); n=pd.GetNumberOfPoints()
        a=vtk.util.numpy_support.vtk_to_numpy(pd.GetPoints().GetData())
        P.append(a[::max(1,n//4000)])
    return np.vstack(P)

def fit(view,lid_on,W,H,margin=0.05):
    P=pts(lid_on)
    fp=np.array(view['fp'],float); pos=np.array(view['pos'],float)
    f=fp-pos; f/=np.linalg.norm(f)
    up=np.array(view.get('up',(0,0,1)),float)
    r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    aspect=W/H
    tva=math.tan(math.radians(view['fov'])/2); tha=tva*aspect
    if view.get('parallel'):
        q=P-fp; hx=np.abs((q)@r).max(); hy=np.abs(q@u).max()
        view['scale']=max(hy,hx/aspect)/(1-2*margin); view['fp']=tuple(fp+r*(((q@r).max()+(q@r).min())/2)+u*(((q@u).max()+(q@u).min())/2))
        return view
    # centre the projected bbox by shifting focal point laterally, iterate (projection depends on fp)
    for it in range(6):
        q=P-fp; z=(P-pos)@f; x=(q@r)/z/tha; y=(q@u)/z/tva
        cx=(x.max()+x.min())/2; cy=(y.max()+y.min())/2
        zc=z.mean()
        fp=fp+r*cx*tha*zc+u*cy*tva*zc
    q=P-fp; z=(P-pos)@f; x=np.abs(q@r)/z/tha; y=np.abs(q@u)/z/tva
    ext=max(x.max(),y.max())
    d=np.linalg.norm(pos-np.array(view['fp'],float))
    # move camera along view dir so ext/(1-2*margin) -> 1
    nd=d*ext/(1-2*margin)
    pos=fp-f*nd
    view['fp']=tuple(fp); view['pos']=tuple(pos)
    return view

def cam(az,el,dist=400,fp=(0,28,19)):
    a=math.radians(az); e=math.radians(el)
    return dict(fp=fp,pos=(fp[0]+dist*math.cos(e)*math.sin(a),fp[1]+dist*math.cos(e)*math.cos(a),fp[2]+dist*math.sin(e)),fov=24)

# az 180 = straight behind (-Y); az measured from +Y toward +X
VIEWS={
 'rear_straight_on':(dict(cam(180,0)),True),
 'rear_left_iso_on':(cam(180+40,28),True),
 'rear_right_iso_on':(cam(180-40,28),True),
 'rear_low_on':(cam(180,-15),True),
 'rear_iso_off':(cam(180+35,34),False),
}
if __name__=='__main__':
    w=sys.argv[1]; ss=int(sys.argv[2]) if len(sys.argv)>2 else 2
    W=int(sys.argv[3]) if len(sys.argv)>3 else 1920; H=int(sys.argv[4]) if len(sys.argv)>4 else 1440
    v,lid=VIEWS[w]
    v=dict(v)
    if w=='rear_straight_on': v.update(parallel=True,scale=80)
    v=fit(v,lid,W,H)
    print(w,{k:(tuple(round(c,1) for c in val) if isinstance(val,tuple) else val) for k,val in v.items()})
    R.shoot(v,f'{R.OUT}/render_{w}.png',lid,W,H,ss)
