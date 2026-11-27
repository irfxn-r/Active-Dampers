from pathlib import Path
import math,json,types,shutil
OUT=Path(__file__).resolve().parent
SRC=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py')
# Reuse tested SolidWorks sketch/export helpers, never execute the old enclosure builder.
__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());ROOT=OUT
W=.056;D=.0565;H=.0285;T=.0044;B=.0024;Y=D/2
mounts=[(x,y) for x in [.0065,.0495] for y in [.0065,.0495]]
BX=.00775;BY=.0081875;BW=.0385;BD=.021025;ZPCB=.0058

def ring(d,offset):
 a=offset;b=W-offset;c=D-offset;r=.003-offset
 pts=[(a+r,a),(b-r,a),(b,a+r),(b,c-r),(b-r,c),(a+r,c),(a,c-r),(a,a+r)]
 centres=[(b-r,a+r),(b-r,c-r),(a+r,c-r),(a+r,a+r)]
 for i in range(4):
  p,q,n,ce=[local(d,[*v,0.]) for v in [pts[2*i],pts[2*i+1],pts[(2*i+2)%8],centres[i]]]
  d.SketchManager.CreateLine(*p,*q);cr=(q[0]-ce[0])*(n[1]-ce[1])-(q[1]-ce[1])*(n[0]-ce[0]);assert d.SketchManager.CreateArc(*ce,*q,*n,1 if cr>0 else -1)

def hexagon(d,r,z=0):poly(d,[(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3),z) for i in range(6)])


# 50mm master PCB; four existing mounting holes at 43mm pitch.
d=doc();plane(d);rect(d,0,0,W,D);rect(d,B,B,W-B,D-B);boss(d,H,name='Master enclosure walls 2.4mm')
plane(d);rect(d,0,0,W,D);boss(d,B,name='Master floor 2.4mm')
plane(d)
for x,y in mounts:circle(d,x,y,.0035)
boss(d,.006,name='PCB supports for existing 43mm hole pattern')
face(d,.0065,.0065,.007,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,.006],.0021)
cut(d,.0047,'M3 insert bores with screw tip clearance')
corners(d,H);chamfer(d,H,.0004,'Top seam chamfer')
face(d,W/2,-.001,.0189,0,1,0);local_circle(d,[W/2,0,.0189],.00815);cut(d,.0025,'M16 gland opening 16.3mm - provisional gland')
# Stepped left-side USB access; frame remains 0.3mm clear of board edge.
UY=.03203;UZ=.008775
face(d,-.001,UY,UZ,1,0,0);rounded(d,[0,UY,UZ],[0,1,0],[0,0,1],.014,.009,.001);cut(d,.0016,'USB outer plug recess')
face(d,-.001,UY,UZ,1,0,0);rounded(d,[.0016,UY,UZ],[0,1,0],[0,0,1],.0104,.0044,.001);cut(d,.003,'USB throat')
face(d,-.001,UY+.009,UZ,1,0,0);rounded(d,[0,UY,UZ],[0,1,0],[0,0,1],.016,.011,.001);rounded(d,[0,UY,UZ],[0,1,0],[0,0,1],.0104,.0044,.001);boss(d,.0027,True,'USB inner guide - 0.3mm PCB edge clearance')
face(d,-.001,UY+.006,UZ,1,0,0);rounded(d,[0,UY,UZ],[0,1,0],[0,0,1],.014,.009,.001);cut(d,.0022,'Deep USB plug step - 0.5mm throat lip')
# Ears on +/-X sides, away from the front gland and left USB opening.
plane(d);Y=.015
for side in [0,1]:
 x=-.006 if side==0 else W+.006;stem=.0015 if side==0 else W-.0015;sgn=1 if side==0 else -1
 d.SketchManager.CreateLine(stem,Y-.006,0.,stem,Y+.006,0.);d.SketchManager.CreateLine(stem,Y+.006,0.,x,Y+.006,0.);d.SketchManager.CreateArc(x,Y,0.,x,Y+.006,0.,x,Y-.006,0.,sgn);d.SketchManager.CreateLine(x,Y-.006,0.,stem,Y-.006,0.)
boss(d,.006,name='6mm mounting ears')
face(d,-.006,Y,.007,0,0,-1)
for x in [-.006,W+.006]:local_circle(d,[x,Y,.006],.00225)
cut(d,.0061,'M4 mounting holes')
finish(d,'AD-Master-Small-base')
# Lid with PCB clamp columns, local recessed screw seats, perimeter seal.
Y=D/2
d=doc();plane(d);rect(d,0,0,W,D);boss(d,T,name='Master lid plate')
plane(d)
for x,y in mounts:circle(d,x,y,.0035);circle(d,x,y,.0017)
boss(d,H-.0076,True,'PCB clamp spacers for 1.6mm board')

face(d,W/2,Y,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.0017)
cut(d,T+.0001,'M3 screw holes')
face(d,W/2,Y,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.004)
cut(d,.0036,'Recessed M3 cap heads and washers')
corners(d,T);chamfer(d,T,.0006,'Lid top chamfer');chamfer(d,0,.0004,'Lid underside seam chamfer')
face(d,.0012,Y,-.001,0,0,1);ring(d,.0006);ring(d,.0018);cut(d,.0008,'TPU seal groove 1.2 x 0.8mm')
raw=json.loads((SRC.parent.parent/'Compact-v2/logo-contours.json').read_text())['loops'];logo=[[(W/2+(x-.0309)*.85,Y+(y-.031597066)*.85) for x,y in loop] for loop in raw]
face(d,W/2,Y,T+.001,0,0,-1)
for loop in logo:poly(d,[(x,y,T) for x,y in loop],True)
cut(d,T+.00001,'Clear TRIAC logo aperture')
face(d,W/2,.004,-.001,0,0,1);poly(d,[(.014,.0024,0),(.042,.0024,0),(.042,.007,0),(.014,.007,0)],True);cut(d,.0016,'Gland nut clearance above lowered PCB');finish(d,'AD-Master-Small-lid-black')
d=doc();plane(d);rect(d,.010,.009,.046,.048);boss(d,.0008,True,'Clear light collector backing')
# Cut away screw seat areas from the backing.
face(d,W/2,Y,.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,0],.0047)
cut(d,.00081,'Screw seat notches in clear backing')
plane(d)
for loop in logo:poly(d,[(x,y,0) for x,y in loop])
boss(d,T,name='Clear TRIAC face')
plane(d);rect(d,.0393,.0275,.0453,.0299);boss(d,.019005,True,'Three status LEDs light collector - 0.8mm LED gap');finish(d,'AD-Master-Small-logo-clear',[.85,.9,.95])
for name,off,h in [('AD-Master-Small-gasket-PRINT',.0008,.001),('AD-Master-Small-gasket-COMPRESSED',.0007,.0008)]:
 d=doc();plane(d);ring(d,off);ring(d,.0024-off);boss(d,h,name='Continuous TPU gasket');finish(d,name,[.12,.6,.5])
d=doc();plane(d);circle(d,0,0,.0047);circle(d,0,0,.0044);boss(d,.037,name='9.4mm cable jacket clearance reference');finish(d,'AD-Master-Small-cable-jacket',[.16,.17,.19])

d=doc();plane(d);circle(d,0,0,.00275);boss(d,.003,name='M3 cap head');plane(d);circle(d,0,0,.0015);boss(d,.028,True,'28mm shaft - trim M3x30 if needed');face(d,0,0,.004,0,0,-1);rr=.0025/math.sqrt(3);poly(d,[(rr*math.cos(k*math.pi/3),rr*math.sin(k*math.pi/3),0.) for k in range(6)]);cut(d,.0015,'Hex socket');finish(d,'AD-Master-Small-Bolt',[.45,.47,.5])
