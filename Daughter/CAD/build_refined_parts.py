from pathlib import Path
import math,json,types,shutil
OUT=Path(__file__).resolve().parent
SRC=OUT.parents[2]/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py'
# Reuse tested SolidWorks sketch/export helpers, never execute the old enclosure builder.
__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());ROOT=OUT
W=.054;D=.0374;H=.0266;T=.0044;B=.0024;Y=D/2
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
d=doc();plane(d);rect(d,0,0,W,D);rect(d,B,B,W-B,D-B);boss(d,H,name='2.4mm enclosure walls')
plane(d);rect(d,0,0,W,D);boss(d,B,name='2.4mm floor')
plane(d)
for x,y in mounts:circle(d,x,y,.0035)
boss(d,.0068,name='Four screw insert posts outside PCB corners')
face(d,.005,.005,.0078,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,.0068],.0021)
cut(d,.0047,'4.2mm heat-set insert pilot - check purchased inserts')
plane(d)
for x in [BX+.008,BX+.030]:
 rect(d,x-.0015,B,x+.0015,BY+.0005);rect(d,x-.0015,BY+BD-.0005,x+.0015,D-B)
boss(d,ZPCB,name='Rigid PCB edge ledges 0.5mm overlap')
plane(d)
for x0,x1 in [(BX-.00065,BX-.00015),(BX+BW+.00015,BX+BW+.00065)]:rect(d,x0,Y-.002,x1,Y+.002)
boss(d,.0074,name='PCB lateral locators 0.15mm clearance')
corners(d,H);chamfer(d,H,.0004,'Top rim chamfer')
face(d,W+.001,Y,.016,-1,0,0);local_circle(d,[W,Y,.016],.00615);cut(d,.0025,'PROVISIONAL M12 cable gland 12.3mm clearance')
# Ears on the long sides, clear of the cable gland.
plane(d);cx=W/2;r=.0055
poly(d,[(cx-r,.001,0.),(cx+r,.001,0.),(cx+r,-.005,0.)]) if False else None
d.SketchManager.CreateLine(cx-r,.001,0.,cx+r,.001,0.);d.SketchManager.CreateLine(cx+r,.001,0.,cx+r,-.005,0.);d.SketchManager.CreateArc(cx,-.005,0.,cx+r,-.005,0.,cx-r,-.005,0.,-1);d.SketchManager.CreateLine(cx-r,-.005,0.,cx-r,.001,0.)
d.SketchManager.CreateLine(cx+r,D-.001,0.,cx-r,D-.001,0.);d.SketchManager.CreateLine(cx-r,D-.001,0.,cx-r,D+.005,0.);d.SketchManager.CreateArc(cx,D+.005,0.,cx-r,D+.005,0.,cx+r,D+.005,0.,-1);d.SketchManager.CreateLine(cx+r,D+.005,0.,cx+r,D-.001,0.)
boss(d,.006,name='6mm external mounting ears - gland clearance')
face(d,cx,-.005,.007,0,0,-1)
for ey in [-.005,D+.005]:local_circle(d,[cx,ey,.006],.00225)
cut(d,.0061,'M4 mounting clearances')
finish(d,'AD-Daughter-base-v3')

# Lid and separate logo insert; no status LEDs are fitted to this daughter PCB.
d=doc();plane(d);rect(d,0,0,W,D);boss(d,T,name='Lid plate')
plane(d)
for x,y in mounts:circle(d,x,y,.0025);circle(d,x,y,.0017)
boss(d,H-.0068,True,'Screw columns hard stop against base posts')
plane(d)
for x in [BX+.008,BX+.030]:
 rect(d,x-.0015,B,x+.0015,BY+.0005);rect(d,x-.0015,BY+BD-.0005,x+.0015,D-B)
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
cut(d,T+.00001,'TRIAC transparent logo aperture');finish(d,'AD-Daughter-lid-black-v3')
d=doc();plane(d);rect(d,.0175,.0063,.036,.0311);boss(d,.0008,True,'Clear logo backing')
plane(d)
for loop in logo:poly(d,[(x,y,0.) for x,y in loop])
boss(d,T,name='Clear TRIAC logo');finish(d,'AD-Daughter-logo-clear-v3',[.85,.9,.95])
