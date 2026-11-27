from pathlib import Path
import sys,json,math,types,win32com.client,pythoncom
from win32com.client import VARIANT
PROJECT=Path(r'C:/Users/irfan/Documents/Projects');NAME=sys.argv[1];SLAVE=NAME=='Slave'
ROOT=PROJECT/'Active-Dampers'/NAME/'CAD'/('Motor-v1' if SLAVE else 'Potted-v2');ROOT.mkdir(exist_ok=True)
HELPER=PROJECT/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py';OUT=ROOT;__file__=str(HELPER);exec(HELPER.read_text().split('for name in [')[0],globals());ROOT=OUT
W,D,H,T=(.0423,.0423,.020,.0044) if SLAVE else (.0495,.032025,.016,.0024);B=.0024
PFX='ADS1-' if SLAVE else 'ADD2-';ZPCB=.0065 if SLAVE else .0048;PCBXY=.002796573 if SLAVE else .0027
mounts=[(x,y) for x in ([.00565,.03665] if SLAVE else [.0055,.044]) for y in ([.00565,.03665] if SLAVE else [.0055,.026525])]
def ring(d,offset):
 a=offset;b=W-offset;c=D-offset;r=.003-offset;pts=[(a+r,a),(b-r,a),(b,a+r),(b,c-r),(b-r,c),(a+r,c),(a,c-r),(a,a+r)];centres=[(b-r,a+r),(b-r,c-r),(a+r,c-r),(a+r,a+r)]
 for i in range(4):
  p,q,n,ce=[local(d,[*v,0.]) for v in [pts[2*i],pts[2*i+1],pts[(2*i+2)%8],centres[i]]];d.SketchManager.CreateLine(*p,*q);cr=(q[0]-ce[0])*(n[1]-ce[1])-(q[1]-ce[1])*(n[0]-ce[0]);assert d.SketchManager.CreateArc(*ce,*q,*n,1 if cr>0 else -1)
def done(d,n,c=[.32,.35,.39]):finish(d,PFX+n,c)
def planar_circles(d,rad):
 for x,y in mounts:circle(d,x,y,rad)
# Base has no mounting ears: PCB holes retain the daughter; Slave fasteners continue into motor reference.
d=doc();plane(d);rect(d,0,0,W,D);rect(d,B,B,W-B,D-B);boss(d,H,name='Compact walls');plane(d);rect(d,0,0,W,D);boss(d,B,name='Floor')
plane(d);planar_circles(d,.0033 if SLAVE else .0024);boss(d,ZPCB,name='PCB support posts')
face(d,*mounts[0],ZPCB+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,ZPCB],.0017 if SLAVE else .0014)
cut(d,ZPCB+.0001 if SLAVE else ZPCB-.0011,'Motor through screws' if SLAVE else 'M2 insert pilots')
corners(d,H);chamfer(d,H,.0004,'Rim edge chamfer')
# External short potting cup; 9mm cavity around 6.4mm cable, no bulky gland.
EX=0. if SLAVE else W;EY=.014 if SLAVE else D/2;EZ=.0105;direction=1 if SLAVE else -1
face(d,EX-direction*.001,EY,EZ,direction,0,0);local_circle(d,[EX,EY,EZ],.0055);local_circle(d,[EX,EY,EZ],.0045);boss(d,.006,name='Short potting cup')
face(d,EX-direction*.007,EY,EZ,direction,0,0);local_circle(d,[EX-direction*.006,EY,EZ],.0045);cut(d,.0085,'Potting cavity and cable entry')
if SLAVE:
 face(d,-.001,.029,EZ,1,0,0);local_circle(d,[0,.029,EZ],.0055);local_circle(d,[0,.029,EZ],.0045);boss(d,.006,name='Second CAN power potting cup')
 face(d,-.007,.029,EZ,1,0,0);local_circle(d,[-.006,.029,EZ],.0045);cut(d,.0085,'Second potted cable cavity')
 # Four motor outputs exit through the floor straight into rear-cover reference holes.
 motorxy=[(x,.005365) for x in [.01425,.01885,.02345,.02805]]
 face(d,W/2,D/2,-.001,0,0,1)
 for x,y in motorxy:local_circle(d,[x,y,0],.0011)
 cut(d,B+.0001,'Four downward potted motor lead passages')
 # USB opening is on the +Y edge. Available model is checked after import.
 face(d,.02855,D+.001,.0095,0,-1,0);rounded(d,[.02855,D,.0095],[1,0,0],[0,0,1],.014,.009,.001);cut(d,.0021,'USB plug step');face(d,.02855,D+.001,.0095,0,-1,0);rounded(d,[.02855,D-.0021,.0095],[1,0,0],[0,0,1],.0104,.0044,.001);cut(d,.0025,'USB throat')
done(d,'Base')
# Lid uses the same existing PCB holes, without added edge clamps.
d=doc();plane(d);rect(d,0,0,W,D);boss(d,T,name='Lid plate');plane(d)
for x,y in mounts:circle(d,x,y,.0024);circle(d,x,y,.0017 if SLAVE else .0011)
boss(d,H-ZPCB-.0016,True,'PCB clamp spacers')
if not SLAVE:
 z=ZPCB+.0016-H;face(d,.004,.0055,z-.001,0,0,1);poly(d,[(.0055,.0055,z),(.0085,.0055,z),(.0085,.0085,z),(.0055,.0085,z)],True);cut(d,-z,'Reset switch clearance on inner quarter of lower left spacer')
face(d,W/2,D/2,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.0017 if SLAVE else .0011)
cut(d,T+.0001,'Clearance screw holes')
face(d,W/2,D/2,T+.001,0,0,-1)
for x,y in mounts:local_circle(d,[x,y,T],.0031 if SLAVE else .002)
cut(d,.0036 if SLAVE else .0021,'Recessed screw heads')
corners(d,T);chamfer(d,T,.0006,'Lid face chamfer');chamfer(d,0,.0004,'Lid underside seam');face(d,.0012,D/2,-.001,0,0,1);ring(d,.0006);ring(d,.0018);cut(d,.0008,'TPU perimeter groove')
raw=json.loads((HELPER.parent.parent/'Compact-v2/logo-contours.json').read_text())['loops'];scale=.47 if SLAVE else .4;logo=[[(W/2+(x-.0309)*scale,D/2+(y-.031597066)*scale) for x,y in loop] for loop in raw]
face(d,W/2,D/2,T+.001,0,0,-1)
for lp in logo:poly(d,[(x,y,T) for x,y in lp],True)
cut(d,T+.00001,'TRIAC logo aperture');done(d,'Lid')
d=doc();plane(d);rect(d,W/2-.011,D/2-.012,W/2+.011,D/2+.012);boss(d,.0008,True,'Clear logo backing');plane(d)
for lp in logo:poly(d,[(x,y,0.) for x,y in lp])
boss(d,T,name='Clear TRIAC logo');done(d,'Clear',[.88,.94,1.])
for n,off,h in [('Gasket-PRINT',.0008,.001),('Gasket-COMPRESSED',.0007,.0008)]:
 d=doc();plane(d);ring(d,off);ring(d,.0024-off);boss(d,h,name='Continuous TPU perimeter seal');done(d,n,[.1,.55,.4])
# Hardware reference parts.
d=doc();plane(d);circle(d,0,0,.00275 if SLAVE else .00175);boss(d,.003 if SLAVE else .002,name='Cap head');plane(d);circle(d,0,0,.0015 if SLAVE else .001);boss(d,.025 if SLAVE else .014,True,'Screw shaft');face(d,0,0,.004 if SLAVE else .003,0,0,-1);rr=(.0025 if SLAVE else .0015)/math.sqrt(3);poly(d,[(rr*math.cos(k*math.pi/3),rr*math.sin(k*math.pi/3),0.) for k in range(6)]);cut(d,.0015 if SLAVE else .001,'Hex socket');done(d,'Bolt',[.5,.52,.55])
if not SLAVE:
 d=doc();plane(d);circle(d,0,0,.0016);circle(d,0,0,.001);boss(d,.003,name='Provisional M2 insert 3.2OD x3');done(d,'Insert',[.72,.5,.15])
else:
 d=doc();plane(d);circle(d,0,0,.003);circle(d,0,0,.0016);boss(d,.0005,name='M3 6mm OD washer');done(d,'Washer',[.5,.52,.55])
 d=doc();plane(d);rect(d,0,0,W,D);boss(d,.040,True,'NEMA17 42.3 x42.3 x40 envelope');corners(d,.040)
 face(d,W/2,D/2,.001,0,0,-1)
 for x,y in mounts:local_circle(d,[x,y,0],.00125)
 cut(d,.0045,'PROVISIONAL rear-cover mounting threads - confirm actual motor')
 face(d,W/2,D/2,.001,0,0,-1)
 for x,y in motorxy:local_circle(d,[x,y,0],.0011)
 cut(d,.008,'PROVISIONAL drilled rear cable passages')
 face(d,W/2,D/2,-.041,0,0,1);local_circle(d,[W/2,D/2,-.040],.0025);boss(d,.024,name='5mm shaft on opposite face');done(d,'NEMA17-REFERENCE',[.42,.44,.47])
 d=doc();plane(d);circle(d,0,0,.0007);boss(d,.0118,name='Motor lead insulation');face(d,0,0,.0128,0,0,-1);local_circle(d,[0,0,.0118],.0004);boss(d,.0033,name='Bare solder tail');done(d,'Motor-lead',[.75,.12,.05])
 d=doc();plane(d);ring(d,.0007);ring(d,.0017);boss(d,.0008,name='Compressed motor interface gasket');done(d,'Motor-gasket-COMPRESSED',[.1,.55,.4])
 d=doc();plane(d);ring(d,.0008);ring(d,.0016);boss(d,.001,name='Free motor interface gasket');done(d,'Motor-gasket-PRINT',[.1,.55,.4])
# Jacket and cured potting reference; printed parts list excludes these.
d=doc();plane(d);circle(d,0,0,.0032);circle(d,0,0,.0028);boss(d,.025,name='Cable jacket envelope');done(d,'Cable',[.12,.13,.14])
d=doc();plane(d);circle(d,0,0,.0045);circle(d,0,0,.0032);boss(d,.0084,name='Cured potting envelope');done(d,'Potting',[.35,.27,.16])
(ROOT/'spec.json').write_text(json.dumps({'name':NAME,'prefix':PFX,'W':W,'D':D,'H':H,'T':T,'mounts':mounts,'pcb_origin':[PCBXY,PCBXY,ZPCB],'cable_origin':[EX-direction*.006,EY,EZ],'cable_direction':direction,'motorxy':motorxy if SLAVE else [],'overall_body_mm':[W*1000,D*1000,(H+T)*1000]},indent=2));print(NAME,'PARTS COMPLETE',flush=True)
