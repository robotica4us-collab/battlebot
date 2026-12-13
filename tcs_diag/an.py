
import json, numpy as np
d=json.load(open('/workspace/battlebot_diag_run/feat_full.json'))
print("part",d["part"])
B=d["bands"]
def raster(outline, xs, ys):
    pts=np.array(outline,float)
    X,Y=np.meshgrid(xs,ys)
    inside=np.zeros(X.shape,bool)
    n=len(pts)
    for i in range(n):
        x1,y1=pts[i]; x2,y2=pts[(i+1)%n]
        if y1==y2: continue
        cond=((y1>Y)!=(y2>Y))
        xint=(x2-x1)*(Y-y1)/(y2-y1)+x1
        inside^= cond & (X<xint)
    return inside
xs=np.arange(-72,72,0.25); ys=np.arange(-82,84,0.25)
R=[raster(b["outline"],xs,ys) for b in B]
from collections import deque
def label(m):
    lab=np.zeros(m.shape,int); n=0
    for (i,j) in zip(*np.nonzero(m)):
        if lab[i,j]: continue
        n+=1; q=deque([(i,j)]); lab[i,j]=n
        while q:
            a,b=q.popleft()
            for da,db in((1,0),(-1,0),(0,1),(0,-1)):
                aa,bb=a+da,b+db
                if 0<=aa<m.shape[0] and 0<=bb<m.shape[1] and m[aa,bb] and not lab[aa,bb]:
                    lab[aa,bb]=n; q.append((aa,bb))
    return lab,n
for i in range(len(B)-1):
    diff=R[i]&~R[i+1]
    lab,n=label(diff)
    out=[]
    for k in range(1,n+1):
        ii,jj=np.nonzero(lab==k); area=len(ii)*0.0625
        if area<1: continue
        out.append((round(area,1),(round(xs[jj].min(),1),round(xs[jj].max(),1),round(ys[ii].min(),1),round(ys[ii].max(),1))))
    out.sort(reverse=True)
    print("band%d(z %.1f..%.1f) overhangs band%d: total %.1f mm2, pieces:"%(i,B[i]["z_top_mm"],B[i]["z_bottom_mm"],i+1,diff.sum()*0.0625), out[:8])
print("holes:",len(d["holes"]))
for h in d["holes"]: print({k:v for k,v in h.items() if k in("diameter_mm","depth_mm","through","access","x_mm","y_mm","x","y","z_top_mm")})
print("pockets",len(d["pockets"]))
for p in d["pockets"]:
    print({k:(v if not isinstance(v,list) else "<%d>"%len(v)) for k,v in p.items()})
