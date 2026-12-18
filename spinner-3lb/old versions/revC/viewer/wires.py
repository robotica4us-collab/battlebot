import cadquery as cq, math
from cadquery import Vector
def tube(pts, r):
    vs=[]
    for p in pts:
        v=Vector(*p)
        if not vs or (v-vs[-1]).Length>1e-3: vs.append(v)
    parts=[]
    for a,b in zip(vs,vs[1:]):
        d=b-a
        parts.append(cq.Solid.makeCylinder(r, d.Length, a, d.normalized()))
    for v in vs[1:-1]:
        parts.append(cq.Solid.makeSphere(r, v, angleDegrees1=-90, angleDegrees2=90))
    s=parts[0]
    if len(parts)>1: s=s.fuse(*parts[1:]).clean()
    return cq.Workplane(obj=s)
