from pathlib import Path
import win32com.client,pythoncom,json,sys,shutil
from win32com.client import VARIANT
NAME=sys.argv[1];SLAVE=NAME=='Slave';R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers')/NAME/'CAD'/('Motor-v1' if SLAVE else 'Potted-v2');q=json.loads((R/'spec.json').read_text());P=q['prefix'];sw=win32com.client.Dispatch('SldWorks.Application');sw.Visible=True;null=VARIANT(pythoncom.VT_DISPATCH,None)
def refs():return VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0),VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def op(n,kind=1):
 path=R/(P+n+('.SLDASM' if kind==2 else '.SLDPRT'));d=sw.GetOpenDocumentByName(str(path))
 if not d:
  e,w=refs();d=sw.OpenDoc6(str(path),kind,1,'',e,w)
 assert d,str(path);return d
# Unique STEP basenames avoid SolidWorks reusing the other PCB import.
step=R/(P+'PCB.step');shutil.copy2(R/'PCB.step',step);e,w=refs();pcb=sw.GetOpenDocumentByName(str(R/(P+'PCB.SLDASM')))
if not pcb:
 pcb=sw.LoadFile4(str(step),'r',sw.GetImportFileData(str(step)),e);assert pcb
 assert pcb.Extension.SaveAs(str(R/(P+'PCB.SLDASM')),0,1,null,e,w)
for n in ['Base','Lid','Clear','Gasket-COMPRESSED','Bolt','Cable','Potting']+(['Motor-seal-COMPRESSED','Motor-lead','Washer'] if SLAVE else ['Insert']):op(n)
if SLAVE:op('NEMA17-Model',2);op('Motor-Spacer')
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);assert a;sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.];cs=[]
def add(n,pos,rot=I,kind=1,color=None):
 c=a.AddComponent5(str(R/(P+n+('.SLDASM' if kind==2 else '.SLDPRT'))),0,'',False,'',0.,0.,0.);assert c,n;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,list(rot)+list(pos)+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if color:c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,color+[.3,.8,.2,.15,.5 if n=='Clear' else 0.,0.])
 cs.append((n,c));return c
add('Base',[0.,0.,0.],color=[.32,.35,.39]);add('PCB',q['pcb_origin'],kind=2);add('Lid',[0.,0.,q['H']],color=[.32,.35,.39]);add('Clear',[0.,0.,q['H']],color=[.85,.93,1.]);add('Gasket-COMPRESSED',[0.,0.,q['H']],color=[.1,.55,.4])
for x,y in q['mounts']:
 add('Bolt',[x,y,q['H']+q['T']-(.0031 if SLAVE else .0021)],color=[.45,.47,.5])
 if SLAVE:add('Washer',[x,y,q['H']+q['T']-.0036],color=[.5,.52,.55])
 else:add('Insert',[x,y,.0018],color=[.72,.5,.15])
axis=[0.,0.,1.,0.,1.,0.,-1.,0.,0.] if SLAVE else [0.,0.,-1.,0.,1.,0.,1.,0.,0.]
origin=[0.0024 if SLAVE else q['W']-.0024,.014 if SLAVE else q['D']/2,.0105];incoming=add('Cable',origin,axis,color=[.12,.13,.14]);
if SLAVE:incoming.Name2='Incoming-CAN-power'
add('Potting',origin,axis,color=[.35,.27,.16])
if SLAVE:
 feed=add('Cable',[.0024,.029,.0105],axis,color=[.12,.13,.14]);feed.Name2='Feed-to-daughter';add('Potting',[.0024,.029,.0105],axis,color=[.35,.27,.16])
 for xx,yy in q['mounts']:add('Motor-Spacer',[xx,yy,-.0008],color=[.6,.62,.65])
 add('NEMA17-Model',[0.,0.,-.0008],kind=2);add('Motor-seal-COMPRESSED',[0.,0.,-.0008],color=[.1,.55,.4])
 for i,(x,y) in enumerate(q['motorxy']):
  lead=add('Motor-lead',[x,y,-.007],color=[[.08,.45,.15],[.8,.8,.8],[.1,.2,.75],[.15,.16,.17]][i]);lead.Name2=['Motor-AOUT1','Motor-AOUT2','Motor-BOUT1','Motor-BOUT2'][i]
if not SLAVE:
 op('Hub-bolt');op('Hub-washer')
 for xx in [.012,.0375]:
  for yy in [-.005,q['D']+.005]:add('Hub-washer',[xx,yy,.006],color=[.5,.52,.55]);add('Hub-bolt',[xx,yy,.0068],color=[.45,.47,.5])
 for n,pos,rot in [('J2-ENVELOPE',[.02096,.023115,.0064],I),('C16-ENVELOPE',[.03225,.011,.0064],[0.,1.,0.,-1.,0.,0.,0.,0.,1.]),('L1-ENVELOPE',[.03075,.01775,.0064],I)]:
  op(n);add(n,pos,rot,color=[.3,.3,.33])
e,w=refs();a.Visible=True;sw.ActivateDoc3(a.GetTitle,False,0,e)
a.ForceRebuild3(False);a.ActiveView.DisplayMode=4;a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();e,w=refs();assert a.Extension.SaveAs(str(R/(NAME+'-Final-v2.SLDASM')),0,1,null,e,w);assert a.Extension.SaveAs(str(R/(NAME+'-Final-v2.STEP')),0,1,null,e,w)
print(NAME,'FULL ASSEMBLY SAVED',len(cs),flush=True)
m=a.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 names=[c.Name2 for c in h.Components];existing=all((P+'PCB') in n for n in names);intentional=any('Insert' in n for n in names) and any(('Base' in n or 'Bolt' in n) for n in names);thread=SLAVE and any('NEMA17' in n for n in names) and any('Bolt' in n for n in names)
 row={'components':names,'volume_mm3':h.Volume*1e9,'expected':existing or intentional or thread}
 if not row['expected']:
  try:
   h._FlagAsMethod('GetInterferenceBody');bb=h.GetInterferenceBody();v=bb.GetBodyBox;row['bounds_mm']=[z*1000 for z in (v() if callable(v) else v)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();(R/'fit-verification.json').write_text(json.dumps({'components':len(cs),'interferences':rows,'unexpected':[r for r in rows if not r['expected']]},indent=2));print(NAME,'FIT',len(rows),'unexpected',sum(not r['expected'] for r in rows),flush=True)
# Leave full assembly intact. Exporting a preview is separate from native save.
a.Extension.SaveAs(str(R/'preview.png'),0,1,null,e,w);print(NAME,'DONE',flush=True)
