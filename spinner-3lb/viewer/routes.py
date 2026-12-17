WR={}
def wire(name, pts, r, mat, label):
    WR[name]=dict(s=tube(pts,r), mat=mat, label=label)
PH=['yel','org','grn']
# battery leads to switch (along right side, over the right rib)
wire('w_batt_pos',[(-3,46,24),(-3,39,22),(26,39,22),(46,30,22),(49,8,22.5),(47,-5,22.5),(49,-30,22),(40,-54,24),(24,-66,30),(12.7,-66,33.8)],1.6,'red','Battery + lead, XT30 to switch')
wire('w_batt_neg',[(3,46,24),(3,41,22),(24,42,25),(43,33,25),(46,10,25.5),(44,-5,25.5),(46,-32,25),(38,-56,27),(20,-73.5,30),(-2,-73.8,33.5),(-12.7,-67.5,33.8)],1.6,'black','Battery - lead, XT30 to switch / bus')
# switch to weapon ESC
wire('w_sw_vtx_p',[(-12.7,-66,33.8),(-13.0,-62,31),(-13.2,-60.5,27),(-22,-60.5,22),(-30,-62,20),(-32,-66.9,20)],1.5,'red','Switch to Vortex +')
wire('w_sw_vtx_n',[(-12.7,-64.5,33.8),(-12.2,-60,30),(-12.6,-60.8,25),(-24,-61.2,19),(-34,-63,18),(-36,-66.9,18)],1.5,'black','Switch to Vortex -')
# bus to AM32s
wire('w_bus_am_p',[(-12.5,-39,20),(-12.5,-50,21),(-9.5,-66,21)],1.1,'red','Bus to left AM32 +')
wire('w_bus_am_p2',[(-9.5,-68,20),(0,-69,22),(9.5,-68,20)],1.1,'red','Bus to right AM32 +')
wire('w_bus_am_n',[(-12.5,-40,18),(-12.5,-48,17),(-9.5,-60,17)],1.1,'black','Bus to left AM32 -')
wire('w_bus_am_n2',[(-9.5,-64,17),(0,-66,17),(9.5,-64,17)],1.1,'black','Bus to right AM32 -')
# weapon phases: out of base side, rearward to vortex
for i,yy in enumerate((-4,0,4)):
    wire('w_wphase%d'%i,[(yy*1.0,-15.0,11.8),(yy*1.1,-24,11.8),(yy*1.1,-29.8,11.85),(yy*0.8,-33,12.6),(-15,-34.5,13.5)],0.7,PH[i],'2812 phase %d to Vortex'%(i+1))
# drive phases
for sx in (-1,1):
  for sy in (-1,1):
    tx = -9.5 if sx<0 else 9.5
    for i,dz in enumerate((-2.5,0,2.5)):
        o=i*1.6
        if sy<0:
            pts=[(sx*15.0, sy*YW+dz, ZW-8),(sx*14.0, sy*YW+dz, 12.5),(sx*(14.0-o*0.3), -40+dz, 12.5),(tx, -46+dz*1.2, 14)]
        else:
            pts=[(sx*15.0, sy*YW+dz, ZW-8),(sx*14.0, 40+dz, 11.5),(sx*(13.2-o*0.0), 30+dz, 10.5),
                 (sx*(38+o), 27+dz*0.6, 10.0),(sx*(47+o), 20, 11.0),(sx*(47+o), 3, 25.5),(sx*(47+o), -20, 11.0),
                 (sx*(38+o), -27-dz*0.6, 10.0),(sx*14.0, -31+dz, 10.5),(tx, -45+dz, 12.5)]
        wire('w_dphase_%d%d%d'%(sx>0, sy>0, i), pts, 1.0, PH[i], 'Drive motor phase wire')
# receiver signals
for i,tx in enumerate((-14.6,-9.5,9.5)):
    wire('w_sig%d'%i,[(19+3*i,-62,13),(18+2*i,-59,15),(14.5,-60.5,16),(tx,-60.6,16),(tx,-52,15)],0.6,'white','Receiver PWM signal lead')
