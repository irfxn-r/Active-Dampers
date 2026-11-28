from pathlib import Path
import sys,json,math,shutil,numpy as np,win32com.client,pythoncom
from win32com.client import VARIANT
TOOLS=Path(__file__).resolve().parent;PROJECTS=TOOLS.parents[1];NAME=sys.argv[1]
case={'Daughter':('Active-Dampers/Daughter/CAD/Potted-v2','Daughter-Final'), 'Slave':('Active-Dampers/Slave/CAD/Motor-v1','Slave-Final-v2'), 'Master':('Active-Dampers/Master/CAD/Compact-v2','AD-Master-Small-Complete'), 'EVC':('Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6','EVC-Final')}
R=PROJECTS/case[NAME][0];an=case[NAME][1];HROOT=R/'Harness-DTM';HROOT.mkdir(exist_ok=True)
helper=PROJECTS/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py';OUT=HROOT;__file__=str(helper);exec(helper.read_text().split('for name in [')[0],globals());ROOT=OUT
models=PROJECTS/'Active-Dampers/CAD/DTM-Manufacturer'
if NAME=='EVC':
 dst=R.parent/'DTM-Manufacturer'
 for ext in ['STEP','SLDPRT']:
  name=('EVC-' if ext=='SLDPRT' else '')+'DTM04-12PA.'+ext
  if not (dst/name).exists():shutil.copy2(models/('DTM04-12PA.'+ext),dst/name)
 shutil.copy2(models/'DTM04-12PA-source.json',dst/'DTM04-12PA-source.json');models=dst
sw.Visible=True;e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None)
def op(path,kind=1):
 path=Path(path).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),kind,1,'',e,w);assert d,str(path);d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);return d
backup=R/'Before-DTM-update';backup.mkdir(exist_ok=True)
if not (backup/(an+'.SLDASM')).exists():shutil.copy2(R/(an+'.SLDASM'),backup/(an+'.SLDASM'))
# Cavity axes measured from source STEP and checked against its moulded rear-face numbering.
def cavities(n):
 if n==4:return {1:(.003556,.0020955),2:(.003556,-.0020955),3:(-.003556,-.0020955),4:(-.003556,.0020955)}
 half=n//2;xs=[(i-(half-1)/2)*.004191 for i in range(half)];return {**{i+1:(x,.003556) for i,x in enumerate(xs)},**{half+i+1:(x,-.003556) for i,x in enumerate(reversed(xs))}}
def group(label,part,inner,tip,rear,u,v,n,signals):return dict(label=label,part=part,inner=np.array(inner),tip=np.array(tip),rear=np.array(rear),u=np.array(u),v=np.array(v),n=np.array(n),signals=signals)
std=['CANH','CANL','GND','+12V']
if NAME=='Daughter':groups=[group('Daughter','DTM04-4P',[.0471,.0160125,.0105],[.0721,.0160125,.0105],[.0915,.0160125,.0105],[0,1,0],[0,0,1],[1,0,0],[(i+1,net,'J1',[2,3,4,1][i]) for i,net in enumerate(std)])]
elif NAME=='Slave':groups=[group('Incoming','DTM04-4P',[.0024,.014,.0105],[-.0226,.014,.0105],[-.042,.010,.0105],[0,-1,0],[0,0,1],[-1,0,0],[(i+1,net,'J4',i+1) for i,net in enumerate(std)]),group('Daughter-out','DTM04-4P',[.0024,.029,.0105],[-.0226,.029,.0105],[-.045,.036,.0105],[0,-1,0],[0,0,1],[-1,0,0],[(i+1,net,'J5',i+1) for i,net in enumerate(std)])]
elif NAME=='Master':groups=[group('Master','DTM04-08PA',[.028,.007,.0189],[.028,-.030,.0189],[.028,-.050,.0189],[1,0,0],[0,0,1],[0,-1,0],[(i+1,net,'J2',i+1) for i,net in enumerate(['GND','IGN','VIN','CANH_2','CANL_2','CANH_1','CANL_1','GND'])])]
else:groups=[group('EVC','DTM04-12PA',[.0309,.056,.0215],[.0309,.086,.0215],[.0309,.109,.0215],[-1,0,0],[0,0,1],[0,1,0],[(i+1,net,'J101',i+1) for i,net in enumerate(['VIN','GND','IGN_RAW','B_OUT2','B_OUT1','CANH','CANL','A_OUT2','A_OUT1','SW1_RAW','SW2_RAW'])])]
plans=[]
for g in groups:
 count=4 if g['part']=='DTM04-4P' else 8 if g['part']=='DTM04-08PA' else 12;xy=cavities(count);rot=np.array([g['u'],g['v'],g['n']]);translation=g['rear']-np.array([0.,0.,-.040259])@rot;g['rotation']=rot;g['translation']=translation
 for cavity,net,ref,pad in g['signals']:
  x,y=xy[cavity];end=np.array([x,y,-.03990])@rot+translation
  if NAME=='EVC':
   old=json.loads((R.parent/'Compact-v5/routes-planned.json').read_text())['routes'][pad-1];starts=[old['stages'][0],old['stages'][1],old['stages'][2]];tip=np.array(starts[-1][-1]);bare=[old['stages'][0][0][0],old['stages'][0][0][1],.0069]
  else:
   shrink=.4 if count==4 else .32;offset=g['u']*x*shrink+g['v']*y*shrink;inner=g['inner']+offset;tip=g['tip']+offset;starts=[[list(inner+(tip-inner)*t) for t in [0.,.33,.67,1.]]];bare=None
  delta=end-tip;length=float(delta@g['n']);side=delta-g['n']*length;flare=[]
  for j in range(25):
   t=j/24;f=t*t*t*(10-15*t+6*t*t);point=tip+g['n']*length*t+side*f
   if NAME=='EVC':point[2]+=json.loads((TOOLS/'evc-wire-heights.json').read_text())['bump_Z_mm'][pad-1]/1000*math.sin(math.pi*t)**2
   flare.append(point.tolist())
  name=('DTM3-' if NAME=='EVC' else 'DTM2-')+NAME+'-'+g['label']+'-'+str(cavity).zfill(2)+'-'+net;od=.0014 if net in ['VIN','+12V','GND'] or 'OUT' in net else .0012
  plans.append({'name':name,'group':g['label'],'cavity':cavity,'net':net,'PCB_ref':ref,'PCB_pad':pad,'OD_mm':od*1000,'stages':starts+[flare],'bare':bare,'connector_entry_world_m':end.tolist()})
# Wire paths are assembly illustrations; internal service loops on AD controllers stay inside jacket references.
colour={'GND':[.1,.11,.12],'VIN':[.8,.06,.04],'+12V':[.8,.06,.04],'IGN':[.9,.75,.03],'IGN_RAW':[.9,.75,.03]}
def sweep(d,pts,diam,label,merge=False):
 d.ClearSelection2(True);d.SketchManager.Insert3DSketch(True);seg=d.SketchManager.CreateSpline2(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[float(z) for p in pts for z in p]),False);assert seg,label;d.SketchManager.Insert3DSketch(True);f=d.FeatureByPositionReverse(0);f.Name=label+' path';assert f.Select2(False,4);data=d.FeatureManager.CreateDefinition(17);data.CircularProfile=True;data.CircularProfileDiameter=diam;data.Merge=merge;f=d.FeatureManager.CreateFeature(data);assert f,label;f.Name=label;d.ClearSelection2(True)
for row in plans:
 p=HROOT/(row['name']+'.SLDPRT')
 if p.exists():continue
 d=doc()
 for i,pts in enumerate(row['stages']):sweep(d,pts,row['OD_mm']/1000,'Pigtail stage '+str(i+1),i>0)
 if row['bare']:
  a=row['bare'];b=row['stages'][0][0];sweep(d,[a,[(a[i]+b[i])/2 for i in range(3)],b],.0008,'Stripped solder tail',True)
 c=colour.get(row['net'],[.95,.35,.03] if 'CANH' in row['net'] else [.55,.58,.62] if 'CANL' in row['net'] else [.08,.3,.75]);d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,c+[.3,.8,.2,.15,0.,0.]);d.ForceRebuild3(False);assert d.Extension.SaveAs(str(p),0,1,null,e,w),(row['name'],e.value);print('WIRE',row['name'],flush=True)
def modelpath(part):return models/(('EVC-' if NAME=='EVC' else '')+part+'.SLDPRT')
for g in groups:op(modelpath(g['part']))
# Replace solid cable envelope cores by actual hollow jacket references.
jackets={'Daughter':(R/'ADD2-Cable.SLDPRT',.025,.0028),'Slave':(R/'ADS1-Cable.SLDPRT',.025,.0028),'Master':(R/'AD-Master-Small-cable-jacket.SLDPRT',.037,.0044),'EVC':(R.parent/'Compact-v5/Wires/V5-Jacket.SLDPRT',.030,.0044)}
jp,jlen,jrad=jackets[NAME];jd=op(jp);has_core=False
for jb in jd.GetBodies2(0,False):
 for jf in jb.GetFaces():
  jf._FlagAsMethod('GetSurface');js=jf.GetSurface();js._FlagAsMethod('IsCylinder')
  if js.IsCylinder():
   vv=js.CylinderParams;vv=list(vv() if callable(vv) else vv)
   if abs(vv[6]-jrad)<1e-8:has_core=True
if not has_core:
 face(jd,0.,0.,jlen+.001,0.,0.,-1.);local_circle(jd,[0.,0.,jlen],jrad);cut(jd,jlen+.0001,'Hollow jacket - conductor core clearance');jd.ForceRebuild3(False);jd.Save3(1,e,w);jd.Extension.SaveAs(str(jp.with_suffix('.STEP')),0,1,null,e,w)
a=op(R/(an+'.SLDASM'),2)
for old in a.GetComponents(True):
 if old.Name2.startswith('DTM-'+NAME+'-') or (NAME=='EVC' and old.Name2.startswith('DTM2-EVC-')):old.SetSuppression2(0)
if NAME=='EVC':
 for c in a.GetComponents(True):
  if c.Name2.startswith(('DTM04-2P','DTM04-3P','V5-Lead-','Wire-')):c.SetSuppression2(0)
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.]
def add(path,pos,rot=I,label=None):
 c=a.AddComponent5(str(path),0,'',False,'',0.,0.,0.);assert c,str(path);c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[float(x) for x in rot]+[float(x) for x in pos]+[1.,0.,0.,0.]));assert c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if label:c.Name2=label
 return c
names=[c.Name2 for c in a.GetComponents(True)]
for row in plans:
 if not any(x.startswith(row['name']+'-') for x in names):add(HROOT/(row['name']+'.SLDPRT'),[0.,0.,0.])
for g in groups:
 label='Actual-'+g['part']+'-'+g['label'];target=modelpath(g['part']);matches=[]
 for cc in a.GetComponents(True):
  if cc.IsSuppressed:continue
  if Path(str(cc.GetPathName)).name.lower()==target.name.lower() and np.linalg.norm(np.array(list(cc.Transform2.ArrayData)[9:12])-g['translation'])<1e-8:matches.append(cc)
 if matches:
  c=matches[0]
  for duplicate in matches[1:]:duplicate.SetSuppression2(0)
 else:c=add(target,g['translation'].tolist(),g['rotation'].reshape(-1).tolist())
 c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.56,.58,.61,.3,.8,.2,.15,0.,0.]);g['component_name']=c.Name2
a.ForceRebuild3(False);assert a.Save3(1,e,w),(e.value,w.value);assert a.Extension.SaveAs(str(R/(an+'.STEP')),0,1,null,e,w);print(NAME,'ASSEMBLY UPDATED',flush=True)
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=True;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 ns=[c.Name2 for c in h.Components];press=any('insert' in s.lower() for s in ns) and any('base' in s.lower() or 'bolt' in s.lower() for s in ns);inside=all('PCB' in s for s in ns);thread=NAME=='Slave' and any('NEMA17' in s for s in ns) and any('Bolt' in s for s in ns);row={'components':ns,'volume_mm3':h.Volume*1e9,'expected':press or inside or thread}
 if not row['expected']:
  try:
   h._FlagAsMethod('GetInterferenceBody');bb=h.GetInterferenceBody();v=bb.GetBodyBox;row['bounds_mm']=[float(x)*1000 for x in (v() if callable(v) else v)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();(R/'dtm-fit-verification.json').write_text(json.dumps({'interferences':rows,'unexpected':[x for x in rows if not x['expected']]},indent=2));print(NAME,'FIT unexpected',sum(not r['expected'] for r in rows),flush=True)
a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();a.Extension.SaveAs(str(R/'dtm-assembly.png'),0,1,null,e,w)
manifest={'assembly':an+'.SLDASM','connectors':[{'group':g['label'],'part':g['part'],'translation_m':g['translation'].tolist(),'rotation':g['rotation'].reshape(-1).tolist()} for g in groups],'wires':plans,'routing_note':'Illustrative conductor paths, not production cut lengths. AD internal service loops remain inside the jacket references. EVC existing internal routes retained. Keep CAN pairs twisted in the actual harness. Confirm cavity numbers against moulded housings.','unused_cavities':[12] if NAME=='EVC' else []}
(HROOT/'harness-map.json').write_text(json.dumps(manifest,indent=2));print(NAME,'DONE',flush=True)
