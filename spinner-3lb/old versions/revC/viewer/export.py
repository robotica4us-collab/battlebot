import cadquery as cq, math, json, zlib, base64, numpy as np
from wires import tube
exec(open('parts.py').read())
exec(open('routes.py').read())
OUT=[]
def tess(shape, tol=0.15, ang=0.35):
    v,t=shape.tessellate(tol,ang)
    V=np.array([[p.x,p.y,p.z] for p in v]); T=np.array(t,dtype=np.int64)
    return V,T
def pack(V,T):
    q=np.round(V*100).astype('<i2')
    hdr=np.array([len(V),len(T)],dtype='<u4')
    raw=hdr.tobytes()+q.tobytes()+T.astype('<u2').tobytes()
    return base64.b64encode(zlib.compress(raw,9)).decode()
def emit(name, shape, mat, ex, label, grp, tol=0.15, ang=0.35):
    V,T=tess(shape,tol,ang)
    assert len(V)<65535, (name,len(V))
    OUT.append(dict(name=name, mat=mat, ex=[round(float(e),1) for e in ex], label=label, grp=grp, nv=len(V), nt=len(T), data=pack(V,T)))
for k,v in P.items():
    s=v['s'].val()
    sols=v['s'].solids().vals()
    if k in ('gearmotors','gshafts','wheels','wheelhubs','hubscrews','gmotorscrews'):
        for i,so in enumerate(sols):
            b=so.BoundingBox(); cx=(b.xmin+b.xmax)/2; cy=(b.ymin+b.ymax)/2
            sx=1 if cx>0 else -1
            if k=='gearmotors': ex=(sx*45,0,0)
            elif k=='gmotorscrews': ex=(sx*30,0,0)
            else: ex=(sx*85,0,0)
            emit(k+"_%d"%i, so, v['mat'], ex, v['label'], 'wheels' if k in ('gshafts','wheels','wheelhubs','hubscrews') else v['grp'])
    else:
        tol,ang=(0.1,0.25) if k in ('chassis','lid') else (0.15,0.35)
        emit(k, s, v['mat'], v['ex'], v['label'], v['grp'], tol, ang)
for k,v in WR.items():
    emit(k, v['s'].val(), v['mat'], (0,0,25), v['label'], 'wires', 0.12, 0.5)
tot=sum(len(o['data']) for o in OUT)
print(len(OUT),'meshes, b64 chars',tot)
for o in OUT: print(o['name'], o['grp'], o['nv'], o['nt'], len(o['data']))
json.dump(OUT, open('model.json','w'))
