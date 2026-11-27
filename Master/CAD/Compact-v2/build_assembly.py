from pathlib import Path
import win32com.client,pythoncom,json,types
from win32com.client import VARIANT
R=Path(__file__).resolve().parent;sw=win32com.client.Dispatch('SldWorks.Application');null=VARIANT(pythoncom.VT_DISPATCH,None)
def refs():return VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0),VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def op(n,kind=1):
 p=R/(n+('.SLDASM' if kind==2 else '.SLDPRT'));d=sw.GetOpenDocumentByName(str(p))
 if not d:
  e,w=refs();d=sw.OpenDoc6(str(p),kind,1,'',e,w)
 assert d,str(p);return d

parts=['AD-Master-Compact-base','AD-Master-Compact-lid-black','AD-Master-Compact-logo-clear','AD-Master-Compact-gasket-COMPRESSED','AD-Master-Compact-Bolt','AD-Master-Compact-Washer','AD-Master-Compact-Insert','AD-Master-Compact-Gland','AD-Master-Compact-Nut','AD-Master-Compact-Seal','AD-Master-Compact-Mount-washer','AD-Master-Compact-cable-jacket']
for n in parts:op(n)
op('AD-Master-Compact-PCB',2)
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);assert a
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.];cs=[]
def add(n,pos,rot=I,kind=1,color=None,trans=0):
 p=R/(n+('.SLDASM' if kind==2 else '.SLDPRT'));c=a.AddComponent5(str(p),0,'',False,'',0.,0.,0.);assert c,n;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+pos+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if color:c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,color+[.3,.8,.2,.15,trans,0.])
 cs.append((n,c));return c
add('AD-Master-Compact-base',[0.,0.,0.],color=[.32,.35,.39]);add('AD-Master-Compact-PCB',[.003,.003,.006],kind=2)
add('AD-Master-Compact-lid-black',[0.,0.,.026],color=[.32,.35,.39]);add('AD-Master-Compact-logo-clear',[0.,0.,.026],color=[.85,.9,.95],trans=.6);add('AD-Master-Compact-gasket-COMPRESSED',[0.,0.,.026],color=[.12,.6,.5])
for x in [.0065,.0495]:
 for y in [.0065,.0495]:
  add('AD-Master-Compact-Insert',[x,y,.002],color=[.72,.5,.15]);add('AD-Master-Compact-Washer',[x,y,.0268],color=[.5,.52,.55]);add('AD-Master-Compact-Bolt',[x,y,.0273],color=[.4,.42,.45])
for x in [-.006,.062]:add('AD-Master-Compact-Mount-washer',[x,.015,.006],color=[.55,.57,.6])
rot=[1.,0.,0.,0.,0.,1.,0.,-1.,0.]
add('AD-Master-Compact-Seal',[.028,0.,.016],rot,color=[.04]*3);add('AD-Master-Compact-Gland',[.028,-.001,.016],rot,color=[.2,.22,.25]);add('AD-Master-Compact-Nut',[.028,.0054,.016],rot,color=[.2,.22,.25]);add('AD-Master-Compact-cable-jacket',[.028,.007,.016],rot,color=[.15,.16,.18])
a.ForceRebuild3(False);a.ActiveView.DisplayMode=4;a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();e,w=refs();assert a.Extension.SaveAs(str(R/'AD-Master-Compact-Complete.SLDASM'),0,1,null,e,w);assert a.Extension.SaveAs(str(R/'AD-Master-Compact-Complete.STEP'),0,1,null,e,w)
m=a.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for hit in hits or []:
 names=[c.Name2 for c in hit.Components];expected=(any('AD-Master-Compact-base' in n for n in names) or any('AD-Master-Compact-Bolt' in n for n in names)) and any('AD-Master-Compact-Insert' in n for n in names)
 # PCB import model internal overlaps are recorded separately as pre-existing.
 existing=all('AD-Master-Compact-PCB' in n for n in names)
 row={'components':names,'volume_mm3':hit.Volume*1e9,'expected_insert_thread_or_existing_PCB':expected or existing}
 if not row['expected_insert_thread_or_existing_PCB']:
  try:
   hit._FlagAsMethod('GetInterferenceBody');b=hit.GetInterferenceBody();q=b.GetBodyBox;row['bounds_mm']=[v*1000 for v in (q() if callable(q) else q)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();(R/'fit-verification.json').write_text(json.dumps({'components':len(cs),'interferences':rows,'unexpected':[r for r in rows if not r['expected_insert_thread_or_existing_PCB']]},indent=2));print('FIT',json.dumps(rows),flush=True)
a.Extension.SaveAs(str(R/'enclosure-preview.png'),0,1,null,e,w)

print('Compact Master assembly saved',flush=True)
