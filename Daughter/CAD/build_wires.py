from pathlib import Path
import math
OUT=Path(__file__).resolve().parent;SRC=OUT.parents[2]/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py';__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());ROOT=OUT

def sweep(d,pts,diam,name,merge=False):
 d.ClearSelection2(True);d.SketchManager.Insert3DSketch(True);d.SketchManager.CreateSpline2(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[v for p in pts for v in p]),False);d.SketchManager.Insert3DSketch(True);f=d.FeatureByPositionReverse(0);f.Name=name+' path';d.ClearSelection2(True);f.Select2(False,4);data=d.FeatureManager.CreateDefinition(17);data.CircularProfile=True;data.CircularProfileDiameter=diam;data.Merge=merge;f=d.FeatureManager.CreateFeature(data);assert f,name;f.Name=name
colors=[[.85,.03,.03],[.95,.4,.03],[.42,.45,.48],[.15,.16,.18]]
for i,(net,y,dy,dz) in enumerate([('VIN',.0254375,.0008,.0008),('CANP',.0208375,.0008,-.0008),('CANN',.0162375,-.0008,.0008),('GND',.0116375,-.0008,-.0008)]):
 d=doc();sweep(d,[[.04425,y,.0082],[.04425,y,.0096],[.04425,y,.011]],.0014,'Straight insulation at PCB')
 control=[[.04425,y,.011],[.04425,y,.014],[.046,.0187+dy,.016+dz],[.049,.0187+dy,.016+dz]]
 pts=[]
 for k in range(31):
  t=k/30;u=1-t;weights=[u**3,3*u*u*t,3*u*t*t,t**3];pts.append([sum(weights[j]*control[j][axis] for j in range(4)) for axis in range(3)])
 sweep(d,pts,.0014,'Controlled return bend',True)
 sweep(d,[[.049,.0187+dy,.016+dz],[.069,.0187+dy,.016+dz],[.090,.0187+dy,.016+dz]],.0014,'Straight cable bundle',True)
 sweep(d,[[.04425,y,.0052],[.04425,y,.0067],[.04425,y,.0085]],.0008,'Solder tail',True);finish(d,'AD-V2-Wire-'+str(i+1)+'-'+net,colors[i])
if not (ROOT/'AD-Cable-jacket.SLDPRT').exists():
 d=doc();plane(d);circle(d,0,0,.0032);circle(d,0,0,.003);boss(d,.041,name='6.4mm cable jacket envelope');finish(d,'AD-Cable-jacket',[.15,.16,.18])
