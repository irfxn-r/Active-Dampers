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

parts=['AD-Master-Small-base','AD-Master-Small-lid-black','AD-Master-Small-logo-clear','AD-Master-Small-gasket-COMPRESSED','AD-Master-Small-Bolt','AD-Master-Small-Washer','AD-Master-Small-Insert','AD-Master-Small-Gland','AD-Master-Small-Nut','AD-Master-Small-Seal','AD-Master-Small-Mount-washer','AD-Master-Small-cable-jacket']
for n in parts:op(n)
op('AD-Master-Small-PCB',2)
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);assert a
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.];cs=[]
def add(n,pos,rot=I,kind=1,color=None,trans=0):
 p=R/(n+('.SLDASM' if kind==2 else '.SLDPRT'));c=a.AddComponent5(str(p),0,'',False,'',0.,0.,0.);assert c,n;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+pos+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if color:c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,color+[.3,.8,.2,.15,trans,0.])
 cs.append((n,c));return c
add('AD-Master-Small-base',[0.,0.,0.],color=[.32,.35,.39]);add('AD-Master-Small-PCB',[.003,.003,.006],kind=2)
add('AD-Master-Small-lid-black',[0.,0.,.0285],color=[.32,.35,.39]);add('AD-Master-Small-logo-clear',[0.,0.,.0285],color=[.85,.9,.95],trans=.6);add('AD-Master-Small-gasket-COMPRESSED',[0.,0.,.0285],color=[.12,.6,.5])
for x in [.0065,.0495]:
 for y in [.0065,.0495]:
  add('AD-Master-Small-Insert',[x,y,.002],color=[.72,.5,.15]);add('AD-Master-Small-Washer',[x,y,.0293],color=[.5,.52,.55]);add('AD-Master-Small-Bolt',[x,y,.0298],color=[.4,.42,.45])
for x in [-.006,.062]:add('AD-Master-Small-Mount-washer',[x,.015,.006],color=[.55,.57,.6])
rot=[1.,0.,0.,0.,0.,1.,0.,-1.,0.]
add('AD-Master-Small-Seal',[.028,0.,.0189],rot,color=[.04]*3);add('AD-Master-Small-Gland',[.028,-.001,.0189],rot,color=[.2,.22,.25]);add('AD-Master-Small-Nut',[.028,.0054,.0189],rot,color=[.2,.22,.25]);add('AD-Master-Small-cable-jacket',[.028,.007,.0189],rot,color=[.15,.16,.18])
e,w=refs();a.Visible=True;sw.ActivateDoc3(a.GetTitle,False,0,e)
a.ForceRebuild3(False);a.ActiveView.DisplayMode=4;a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();e,w=refs();assert a.Extension.SaveAs(str(R/'AD-Master-Small-Complete.SLDASM'),0,1,null,e,w);assert a.Extension.SaveAs(str(R/'AD-Master-Small-Complete.STEP'),0,1,null,e,w)
m=a.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for hit in hits or []:
 names=[c.Name2 for c in hit.Components];expected=(any('AD-Master-Small-base' in n for n in names) or any('AD-Master-Small-Bolt' in n for n in names)) and any('AD-Master-Small-Insert' in n for n in names)
 # PCB import model internal overlaps are recorded separately as pre-existing.
 existing=all('AD-Master-Small-PCB' in n for n in names)
 row={'components':names,'volume_mm3':hit.Volume*1e9,'expected_insert_thread_or_existing_PCB':expected or existing}
 if not row['expected_insert_thread_or_existing_PCB']:
  try:
   hit._FlagAsMethod('GetInterferenceBody');b=hit.GetInterferenceBody();q=b.GetBodyBox;row['bounds_mm']=[v*1000 for v in (q() if callable(q) else q)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();(R/'fit-verification.json').write_text(json.dumps({'components':len(cs),'interferences':rows,'unexpected':[r for r in rows if not r['expected_insert_thread_or_existing_PCB']]},indent=2));print('FIT',json.dumps(rows),flush=True)
a.Extension.SaveAs(str(R/'enclosure-preview.png'),0,1,null,e,w)

print('Compact Master assembly saved',flush=True)
