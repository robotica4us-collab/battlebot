
import cadquery as cq
exec(open('render_revB.py').read().split('L=lambda')[0])
L=lambda f: cq.importers.importStep(f).val()
G={k:L("outb/g_%s.step"%k) for k in COL}
render("outb/render_assembly_iso_revB.png",[(G[k],COL[k]) for k in COL],(260,-320,250),zoom=1.2)
ch=L("outb/chassis_uhmw_revB.step"); lid=L("outb/lid_uhmw_revB.step")
render("outb/render_chassis_wells_bracing_revB.png",[(ch,COL["uhmw"])],(200,-260,300),zoom=1.25)
render("outb/render_bottom_wells_revB.png",[(ch,COL["uhmw"]),(G["rubber"],COL["rubber"])],(200,-260,-320),zoom=1.25)
# section through x=0 plane, keep y side? cut half x>0
half=cq.Workplane().box(300,400,300,centered=False).translate((0,-200,-50))
items=[]
for k in COL:
    try: items.append((G[k].cut(half.val()),COL[k]))
    except Exception as e: items.append((G[k],COL[k]))
render("outb/render_bearing_stack_section_revB.png",items,(150,0,62),focal=(0,0,62),zoom=3.2)
