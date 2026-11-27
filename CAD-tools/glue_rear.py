from pathlib import Path
import sys,json,shutil,math,win32com.client,pythoncom
from win32com.client import VARIANT
TOOLS=Path(__file__).resolve().parent;projects=TOOLS.parents[1];NAME=sys.argv[1]
cases={
'Daughter':('Active-Dampers/Daughter/CAD/Potted-v2','ADD2-Base','ADD2-Lid','ADD2-Clear','Daughter-Final','ADCU-D',.0495,.032025,.016,'-X',.0104),
'Slave':('Active-Dampers/Slave/CAD/Motor-v1','ADS1-Base','ADS1-Lid','ADS1-Clear','Slave-Final-v2','ADCU-S',.0423,.0423,.020,'+X',.014),
'Master':('Active-Dampers/Master/CAD/Compact-v2','AD-Master-Small-base','AD-Master-Small-lid-black','AD-Master-Small-logo-clear','AD-Master-Small-Complete','ADCU-M',.056,.0565,.0285,'+Y',.018),
'EVC':('Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6','../Compact-v5/TRIAC-v5-base','TRIAC-v6-grooved-lid','../Square-v4/TRIAC-square-clear','EVC-Final','EVC',.0618,.0618,.034,'-Y',.0215)}
folder,bn,ln,cn,an,label,W,D,H,side,Z=cases[NAME];R=projects/folder
helper=projects/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py';OUT=R;__file__=str(helper);exec(helper.read_text().split('for name in [')[0],globals());ROOT=R
folder,bn,ln,cn,an,label,W,D,H,side,Z=cases[NAME]
font=json.loads((TOOLS/'michroma-outlines.json').read_text())[label];loops=font['loops'];tw=font['width']/1000;th=font['height']/1000
# Local insert XY faces outward; local Z points out of the rear wall.
u,v,n=({'-X':([0.,-1.,0.],[0.,0.,1.],[-1.,0.,0.]),'+X':([0.,1.,0.],[0.,0.,1.],[1.,0.,0.]),'+Y':([-1.,0.,0.],[0.,0.,1.],[0.,1.,0.]),'-Y':([1.,0.,0.],[0.,0.,1.],[0.,-1.,0.])}[side]);center=({'-X':[0.,D/2,Z],'+X':[W,D/2,Z],'+Y':[W/2,D,Z],'-Y':[W/2,0.,Z]}[side]);origin=[center[i]-.0024*n[i] for i in range(3)]
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None)
def op(name,kind=1):
 p=(R/(name+('.SLDASM' if kind==2 else '.SLDPRT'))).resolve();d=sw.GetOpenDocumentByName(str(p)) or sw.OpenDoc6(str(p),kind,1,'',e,w);assert d,p;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);return d
backup=R/'Before-rear-Michroma';backup.mkdir(exist_ok=True)
for name in [bn,ln,cn,an]:
 p=(R/(name+('.SLDASM' if name==an else '.SLDPRT'))).resolve();dest=backup/p.name
 if not dest.exists():shutil.copy2(p,dest)

backup2=R/'Before-glued-rear-inserts';backup2.mkdir(exist_ok=True)
for name in [bn,ln,cn,an]:
 p=(R/(name+('.SLDASM' if name==an else '.SLDPRT'))).resolve()
 if not (backup2/p.name).exists():shutil.copy2(p,backup2/p.name)
glue=json.loads((TOOLS/'glue-michroma-outlines.json').read_text())[label]
for name,features in [(ln,['Clear '+label+' aperture']),(cn,['Clear '+label+' face','Identifier backing connected to logo'])]:
 d=op(name)
 for fn in features:
  f=d.FeatureByName(fn)
  if f:assert f.SetSuppression2(0,2,None)
 d.ForceRebuild3(False);d.Save3(1,e,w);d.Extension.SaveAs(str((R/(name+'.stl')).resolve()),0,1,null,e,w)
def world(x,y,depth=0):return [center[i]+u[i]*x+v[i]*y+n[i]*depth for i in range(3)]
d=op(bn)
if not d.FeatureByName('Glue fit Michroma rear '+label):
 for fn in ['Rear identifier backing pocket','Michroma rear '+label+' aperture']:
  f=d.FeatureByName(fn)
  if f:assert f.SetSuppression2(0,2,None)
 face(d,*world(0,0,.001),*[-a for a in n])
 for lp in glue['aperture_loops']:poly(d,[world(x/1000,y/1000) for x,y in lp],True)
 cut(d,.00241,'Glue fit Michroma rear '+label)
 face(d,*world(0,0,-.0034),*n)
 poly(d,[world(x,y,-.0024) for x,y in [(-tw/2-.0012,-th/2-.0012),(tw/2+.0012,-th/2-.0012),(tw/2+.0012,th/2+.0012),(-tw/2-.0012,th/2+.0012)]],True)
 cut(d,.0008,'Glue recess - 0.2mm adhesive bed and edge clearance')
d.ForceRebuild3(False);d.Save3(1,e,w);d.Extension.SaveAs(str((R/(bn+'.stl')).resolve()),0,1,null,e,w);d.Extension.SaveAs(str((R/(bn+'.STEP')).resolve()),0,1,null,e,w);print(NAME,'GLUE BASE SAVED',flush=True)
insert=NAME+'-Michroma-Rear-Glue';p=R/(insert+'.SLDPRT');d=sw.GetOpenDocumentByName(str(p))
if not d and not p.exists():
 d=doc();plane(d);rect(d,-tw/2-.001,-th/2-.001,tw/2+.001,th/2+.001);boss(d,.0006,name='0.6mm inside retaining flange')
 plane(d)
 for lp in glue['insert_loops']:poly(d,[(x/1000,y/1000,0.) for x,y in lp])
 boss(d,.0024,name='Michroma letters with stencil bridge relief');finish(d,insert,[.85,.93,1.])
else:d=op(insert)
a=op(an,2);sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');found=False
for old in a.GetComponents(True) or []:
 if NAME+'-Michroma-Rear-Clear' in old.Name2:old.SetSuppression2(0)
for c in a.GetComponents(True) or []:
 if insert in c.Name2:found=True
if not found:
 c=a.AddComponent5(str(p),0,'',False,'',0.,0.,0.);assert c;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,u+v+n+origin+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True);c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.85,.93,1.,.3,.8,.2,.15,.4,0.])
a.ForceRebuild3(False);a.Save3(1,e,w);assert a.Extension.SaveAs(str(R/(an+'.STEP')),0,1,null,e,w)
# Full interference check; existing PCB-internal overlaps and intended insert/thread fits only.
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=True;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 ns=[c.Name2 for c in h.Components];existing=all('PCB' in q for q in ns);press=any('insert' in q.lower() for q in ns) and any('base' in q.lower() or 'bolt' in q.lower() for q in ns);thread=NAME=='Slave' and any('NEMA17' in q for q in ns) and any('Bolt' in q for q in ns);rows.append({'components':ns,'volume_mm3':h.Volume*1e9,'expected':existing or press or thread})
m._FlagAsMethod('Done');m.Done();(R/'rear-michroma-fit.json').write_text(json.dumps({'interferences':rows,'unexpected':[x for x in rows if not x['expected']]},indent=2));print(NAME,'REAR FIT',len(rows),'unexpected',sum(not q['expected'] for q in rows),flush=True)
a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();a.Extension.SaveAs(str(R/'front-michroma.png'),0,1,null,e,w)
# Rear three-quarter camera: readable rear lettering with the top/lid visible.
import numpy as np
nv=np.array(n);uv=np.array(u);eye=nv-.5*uv+np.array([0.,0.,.65]);eye/=np.linalg.norm(eye);right=np.cross(np.array([0.,0.,1.]),eye);right/=np.linalg.norm(right);up=np.cross(eye,right);rot=np.array([right,up,eye]).T.reshape(-1).tolist();a.ActiveView.Orientation3=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+[0.,0.,0.,1.,0.,0.,0.]));a.ViewZoomtofit2();a.Extension.SaveAs(str(R/'rear-michroma.png'),0,1,null,e,w)
bbox={}
for nm in [bn,insert]:
 dd=op(nm);boxes=[]
 for bb in dd.GetBodies2(0,False):
  vv=bb.GetBodyBox;boxes.append(list(vv() if callable(vv) else vv))
 bbox[nm]=[min(q[i] for q in boxes)*1000 for i in range(3)]+[max(q[i+3] for q in boxes)*1000 for i in range(3)]
(R/'rear-native-bounds.json').write_text(json.dumps(bbox,indent=2))
(R/'rear-identifier.json').write_text(json.dumps({'label':label,'font':'Michroma Regular','width_mm':font['width'],'height_mm':font['height'],'insert_part':insert,'transform':u+v+n+origin+[1.,0.,0.,0.],'wall_mm':2.4,'backing_mm':.6,'side':side,'assembly_method':'Separate clear insert glued from inside','letter_clearance_per_side_mm':.12,'plate_edge_clearance_mm':.2,'adhesive_bed_mm':.2,'stencil_bridges':glue['bridges']},indent=2));print(NAME,'DONE',flush=True)
