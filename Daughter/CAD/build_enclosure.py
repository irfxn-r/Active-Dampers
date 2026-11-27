from pathlib import Path
import math,json,types,shutil
OUT=Path(__file__).resolve().parent
SRC=OUT.parents[2]/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py'
# Reuse tested SolidWorks sketch/export helpers, never execute the old enclosure builder.
__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());ROOT=OUT
W=.054;D=.0374;H=.0266;T=.0044;Y=D/2
mounts=[(x,y) for x in [.005,W-.005] for y in [.005,D-.005]]
BX=.00775;BY=.0081875;BW=.0385;BD=.021025;ZPCB=.0058

def ring(d,offset):
 a=offset;b=W-offset;c=D-offset;r=.003-offset
 pts=[(a+r,a),(b-r,a),(b,a+r),(b,c-r),(b-r,c),(a+r,c),(a,c-r),(a,a+r)]
 centres=[(b-r,a+r),(b-r,c-r),(a+r,c-r),(a+r,a+r)]
 for i in range(4):
  p,q,n,ce=[local(d,[*v,0.]) for v in [pts[2*i],pts[2*i+1],pts[(2*i+2)%8],centres[i]]]
  d.SketchManager.CreateLine(*p,*q);cr=(q[0]-ce[0])*(n[1]-ce[1])-(q[1]-ce[1])*(n[0]-ce[0]);assert d.SketchManager.CreateArc(*ce,*q,*n,1 if cr>0 else -1)

def hexagon(d,r,z=0):poly(d,[(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3),z) for i in range(6)])

# Base, supports at clear board-edge strips: no drilling or changes to PCB.
d=doc();plane(d);rect(d,0,0,W,D);rect(d,T,T,W-T,D-T);boss(d,H,name='2.4mm enclosure walls')
plane(d);rect(d,0,0,W,D);boss(d,T,name='2.4mm floor')
plane(d)
for x,y in mounts:circle(d,x,y,.0035)
boss(d,.0068,name='Four screw insert posts outside PCB corners')
face(d,.005,.005,.0078,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,.0068],.0021)
cut(d,.0047,'4.2mm heat-set insert pilot - check purchased inserts')
plane(d)
for x in [BX+.008,BX+.030]:
 rect(d,x-.0015,T,x+.0015,BY+.0005);rect(d,x-.0015,BY+BD-.0005,x+.0015,D-T)
boss(d,ZPCB,name='Rigid PCB edge ledges 0.5mm overlap')
plane(d)
for x0,x1 in [(BX-.00065,BX-.00015),(BX+BW+.00015,BX+BW+.00065)]:rect(d,x0,Y-.002,x1,Y+.002)
boss(d,.0074,name='PCB lateral locators 0.15mm clearance')
corners(d,H);chamfer(d,H,.0004,'Top rim chamfer')
face(d,W+.001,Y,.016,-1,0,0);local_circle(d,[W,Y,.016],.00615);cut(d,.0025,'PROVISIONAL M12 cable gland 12.3mm clearance')
# Free-end ears, robust 6mm thick with two 4.5mm round mounting holes.
plane(d)
d.SketchManager.CreateLine(.001,Y-.0055,0.,.001,Y+.0055,0.);d.SketchManager.CreateLine(.001,Y+.0055,0.,-.005,Y+.0055,0.);d.SketchManager.CreateArc(-.005,Y,0.,-.005,Y+.0055,0.,-.005,Y-.0055,0.,1);d.SketchManager.CreateLine(-.005,Y-.0055,0.,.001,Y-.0055,0.)
d.SketchManager.CreateLine(W-.001,Y-.0055,0.,W+.005,Y-.0055,0.);d.SketchManager.CreateArc(W+.005,Y,0.,W+.005,Y-.0055,0.,W+.005,Y+.0055,0.,1);d.SketchManager.CreateLine(W+.005,Y+.0055,0.,W-.001,Y+.0055,0.);d.SketchManager.CreateLine(W-.001,Y+.0055,0.,W-.001,Y-.0055,0.)
boss(d,.006,name='6mm external mounting ears')
face(d,-.005,Y,.007,0,0,-1)
for x in [-.005,W+.005]:local_circle(d,[x,Y,.006],.00225)
cut(d,.0061,'M4 mounting clearances')
finish(d,'AD-Daughter-base-v2')

# Lid and separate logo insert; no status LEDs are fitted to this daughter PCB.
d=doc();plane(d);rect(d,0,0,W,D);boss(d,T,name='Lid plate')
plane(d)
for x,y in mounts:circle(d,x,y,.003);circle(d,x,y,.0017)
boss(d,H-.0068,True,'Screw columns hard stop against base posts')
plane(d)
for x in [BX+.008,BX+.030]:
 rect(d,x-.0015,T,x+.0015,BY+.0005);rect(d,x-.0015,BY+BD-.0005,x+.0015,D-T)
boss(d,H-.0074,True,'Rigid PCB edge clamps - no foam under IMU board')
face(d,W/2,Y,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.0017)
cut(d,T+.0001,'M3 screw clearance')
face(d,W/2,Y,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.004)
cut(d,.0031,'Recessed M3 head counterbores - 0.5mm roof over gasket')
corners(d,T);chamfer(d,T,.0006,'Lid top edge chamfer');chamfer(d,0,.0004,'Lid seam chamfer')
face(d,.0012,Y,-.001,0,0,1);ring(d,.0006);ring(d,.0018);cut(d,.0008,'1.2 x 0.8mm TPU gasket groove')
raw=json.loads((SRC.parent.parent/'Compact-v2/logo-contours.json').read_text())['loops'];logo=[[(W/2+(x-.0309)*.5,Y+(y-.031597066)*.5) for x,y in loop] for loop in raw]
face(d,W/2,Y,T+.001,0,0,-1)
for loop in logo:poly(d,[(x,y,T) for x,y in loop],True)
cut(d,T+.00001,'TRIAC transparent logo aperture');finish(d,'AD-Daughter-lid-black-v2')
d=doc();plane(d);rect(d,.0158,.0063,.0382,.0311);boss(d,.0008,True,'Clear logo backing')
plane(d)
for loop in logo:poly(d,[(x,y,0.) for x,y in loop])
boss(d,T,name='Clear TRIAC logo');finish(d,'AD-Daughter-logo-clear-v2',[.85,.9,.95])
for name,off,h in [('AD-Daughter-gasket-PRINT',.0008,.001),('AD-Daughter-gasket-COMPRESSED',.0007,.0008)]:
 d=doc();plane(d);ring(d,off);ring(d,.0024-off);boss(d,h,name='TPU continuous perimeter seal');finish(d,name,[.12,.6,.5])
# Native M3x25 bolt and washers.
d=doc();plane(d);circle(d,0,0,.00275);boss(d,.003,name='Socket cap head');plane(d);circle(d,0,0,.0015);boss(d,.025,True,'25mm shaft');face(d,0,0,.004,0,0,-1);hexagon(d,.0025/math.sqrt(3));cut(d,.0015,'2.5mm hex socket');finish(d,'AD-M3x25-bolt',[.45,.47,.5])
for name,ro,ri,h in [('AD-M3-washer',.0035,.0016,.0005),('AD-M4-wide-washer',.006,.00215,.0008),('AD-M3-insert-PROVISIONAL',.0023,.00125,.004),('AD-M12-gland-seal-PROVISIONAL',.008,.00615,.001)]:
 d=doc();plane(d);circle(d,0,0,ro);circle(d,0,0,ri);boss(d,h,name=name);finish(d,name,[.5,.52,.55])
d=doc();plane(d);hexagon(d,.018/math.sqrt(3));circle(d,0,0,.0061);boss(d,.003,name='M12 provisional locknut 18AF');finish(d,'AD-M12-locknut-PROVISIONAL')
d=doc();plane(d);hexagon(d,.018/math.sqrt(3));circle(d,0,0,.0035);boss(d,.006,name='M12 gland body 18AF');plane(d);circle(d,0,0,.006);circle(d,0,0,.0035);boss(d,.008,True,'M12 thread envelope');face(d,.007,0,.007,0,0,-1);local_circle(d,[0,0,.006],.008);local_circle(d,[0,0,.006],.0035);boss(d,.008,name='Gland cap envelope');finish(d,'AD-M12-gland-PROVISIONAL')
# Missing source 3D models: conservative component envelopes for fit checking only.
d=doc();plane(d);rect(d,-.006,-.0025,.006,.0025);boss(d,.006,name='J2 provisional 12x5x6 programming-header envelope');finish(d,'AD-J2-HEADER-ENVELOPE',[.2,.22,.25])
d=doc();plane(d);rect(d,-.0037,-.0024,.0037,.0024);boss(d,.003,name='C16 provisional 7.4x4.8x3 capacitor envelope');finish(d,'AD-C16-ENVELOPE',[.3,.25,.2])
d=doc();plane(d);rect(d,-.002,-.002,.002,.002);boss(d,.004,name='L1 provisional 4x4x4 inductor envelope');finish(d,'AD-L1-ENVELOPE',[.3,.3,.32])
(ROOT/'enclosure-dimensions.json').write_text(json.dumps({'body_mm':[W*1000,D*1000,(H+T)*1000],'PCB_mm':[38.5,21.025,1.6],'PCB_origin_mm':[7.75,8.1875,5.8],'gland':'Provisional M12, 12.3mm opening, 18mm AF nut envelope, 7mm bore; verify actual cable and gland','gasket':{'free_width_mm':.8,'free_height_mm':1,'groove_width_mm':1.2,'groove_depth_mm':.8,'nominal_compression_percent':20},'hardware':'4 M3x25 bolts, M3 washers and provisional OD4.6 x4 inserts; 2 M4 mounting clearances with wide washers','missing_source_models':['J1 solder wire','J2 header - 12x5x6 envelope included','IC1 CAN IC','C16 - 7.4x4.8x3 envelope included','U3 buck IC','L1 - 4x4x4 envelope included'],'note':'PCB and schematic unchanged. Header/capacitor/inductor envelopes are provisional clearance geometry, not manufacturer CAD.'},indent=2));print('DAUGHTER PARTS COMPLETE',flush=True)
