from pathlib import Path
OUT=Path(__file__).resolve().parent;HELPER=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(HELPER);exec(HELPER.read_text().split('for name in [')[0],globals());ROOT=OUT
p=ROOT/'ADD2-Base.SLDPRT';e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);d=sw.GetOpenDocumentByName(str(p)) or sw.OpenDoc6(str(p),1,1,'',e,w);assert d;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e)
W=.0495;D=.032025
if not d.FeatureByName('Four slotted hub mounting tabs'):
 plane(d)
 for x in [.012,.0375]:
  for side in [0,1]:
   y=-.005 if side==0 else D+.005;stem=.0015 if side==0 else D-.0015
   if side==0:
    d.SketchManager.CreateLine(x-.006,stem,0.,x+.006,stem,0.);d.SketchManager.CreateLine(x+.006,stem,0.,x+.006,y,0.);d.SketchManager.CreateArc(x,y,0.,x+.006,y,0.,x-.006,y,0.,-1);d.SketchManager.CreateLine(x-.006,y,0.,x-.006,stem,0.)
   else:
    d.SketchManager.CreateLine(x+.006,stem,0.,x-.006,stem,0.);d.SketchManager.CreateLine(x-.006,stem,0.,x-.006,y,0.);d.SketchManager.CreateArc(x,y,0.,x-.006,y,0.,x+.006,y,0.,-1);d.SketchManager.CreateLine(x+.006,y,0.,x+.006,stem,0.)
 boss(d,.006,name='Four slotted hub mounting tabs')
 face(d,.012,-.005,.007,0,0,-1)
 def arc(c,a,b,mid):
  c,a,b,m=[local(d,q) for q in [c,a,b,mid]];cr=(a[0]-c[0])*(m[1]-c[1])-(a[1]-c[1])*(m[0]-c[0]);d.SketchManager.CreateArc(*c,*a,*b,1 if cr>0 else -1)
 for x in [.012,.0375]:
  for y in [-.005,D+.005]:
   r=.00225;c=.00175;z=.006
   d.SketchManager.CreateLine(*local(d,[x-c,y+r,z]),*local(d,[x+c,y+r,z]));arc([x+c,y,z],[x+c,y+r,z],[x+c,y-r,z],[x+c+r,y,z]);d.SketchManager.CreateLine(*local(d,[x+c,y-r,z]),*local(d,[x-c,y-r,z]));arc([x-c,y,z],[x-c,y-r,z],[x-c,y+r,z],[x-c-r,y,z])
 cut(d,.0061,'Four M4 slots 4.5 x8mm')
d.ClearSelection2(True);count=0
for ed in zz(d.GetBodies2(0,False)[0],'GetEdges'):
 q=zz(ed,'GetCurveParams2')
 if q and abs(q[0]-q[3])<1e-8 and abs(q[1]-q[4])<1e-8 and abs(q[2]-q[5])>.002 and any(abs(q[0]-x)<1e-8 for x in [.006,.018,.0315,.0435]) and min(abs(q[1]),abs(q[1]-D))<1e-8:
  ed.Select4(count>0,null);count+=1
if count:
 f=d.FeatureManager.FeatureFillet3(2,.002,0.,0.,0,0,0,None,None,None,None,None,None,None)
 if f:f.Name='R2 hub tab root fillets'
d.ClearSelection2(True)
finish(d,'ADD2-Base')
d=doc();plane(d);circle(d,0,0,.0035);boss(d,.004,name='M4 mounting screw head');plane(d);circle(d,0,0,.002);boss(d,.012,True,'M4x12 mounting reference');face(d,0,0,.005,0,0,-1);rr=.003/math.sqrt(3);poly(d,[(rr*math.cos(k*math.pi/3),rr*math.sin(k*math.pi/3),0.) for k in range(6)]);cut(d,.002,'M4 hex socket');finish(d,'ADD2-Hub-bolt',[.45,.47,.5]);print('Hub mounting tabs saved',flush=True)
