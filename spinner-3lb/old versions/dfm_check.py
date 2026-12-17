
import cadquery as cq
for f in ["chassis_uhmw_1p5in","lid_uhmw_0p125in"]:
    s=cq.importers.importStep("out/%s.step"%f).val()
    rs={}
    for fc in s.Faces():
        if fc.geomType()=="CYLINDER":
            ad=fc._geomAdaptor().Cylinder(); r=round(ad.Radius(),3); d=ad.Axis().Direction()
            rs.setdefault((r,"Z" if abs(d.Z())>0.99 else "X"),0); rs[(r,"Z" if abs(d.Z())>0.99 else "X")]+=1
    print(f, sorted(rs.items()))
