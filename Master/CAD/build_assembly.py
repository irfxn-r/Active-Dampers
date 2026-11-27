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

parts=['AD-Master-base','AD-Master-lid-black','AD-Master-logo-clear','AD-Master-gasket-COMPRESSED','AD-Master-Bolt','AD-Master-Washer','AD-Master-Insert','AD-Master-Gland','AD-Master-Nut','AD-Master-Seal','AD-Master-Mount-washer','AD-Master-cable-jacket']
for n in parts:op(n)
op('AD-Master-PCB',2)
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);assert a
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.];cs=[]
def add(n,pos,rot=I,kind=1,color=None,trans=0):
 p=R/(n+('.SLDASM' if kind==2 else '.SLDPRT'));c=a.AddComponent5(str(p),0,'',False,'',0.,0.,0.);assert c,n;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+pos+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if color:c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,color+[.3,.8,.2,.15,trans,0.])
 cs.append((n,c));return c
add('AD-Master-base',[0.,0.,0.],color=[.32,.35,.39]);add('AD-Master-PCB',[.0059,.0059,.0074],kind=2)
add('AD-Master-lid-black',[0.,0.,.034],color=[.32,.35,.39]);add('AD-Master-logo-clear',[0.,0.,.034],color=[.85,.9,.95],trans=.6);add('AD-Master-gasket-COMPRESSED',[0.,0.,.034],color=[.12,.6,.5])
for x in [.0094,.0524]:
 for y in [.0094,.0524]:
  add('AD-Master-Insert',[x,y,.0034],color=[.72,.5,.15]);add('AD-Master-Washer',[x,y,.0328],color=[.5,.52,.55]);add('AD-Master-Bolt',[x,y,.0333],color=[.4,.42,.45])
for x in [-.006,.0678]:add('AD-Master-Mount-washer',[x,.015,.006],color=[.55,.57,.6])
rot=[1.,0.,0.,0.,0.,1.,0.,-1.,0.]
add('AD-Master-Seal',[.0309,0.,.0215],rot,color=[.04]*3);add('AD-Master-Gland',[.0309,-.001,.0215],rot,color=[.2,.22,.25]);add('AD-Master-Nut',[.0309,.0054,.0215],rot,color=[.2,.22,.25]);add('AD-Master-cable-jacket',[.0309,.007,.0215],rot,color=[.15,.16,.18])
a.ForceRebuild3(False);a.ActiveView.DisplayMode=4;a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();e,w=refs();assert a.Extension.SaveAs(str(R/'AD-Master-Complete.SLDASM'),0,1,null,e,w);assert a.Extension.SaveAs(str(R/'AD-Master-Complete.STEP'),0,1,null,e,w)
m=a.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for hit in hits or []:
 names=[c.Name2 for c in hit.Components];expected=(any('AD-Master-base' in n for n in names) or any('AD-Master-Bolt' in n for n in names)) and any('AD-Master-Insert' in n for n in names)
 # PCB import model internal overlaps are recorded separately as pre-existing.
 existing=all('AD-Master-PCB' in n for n in names)
 row={'components':names,'volume_mm3':hit.Volume*1e9,'expected_insert_thread_or_existing_PCB':expected or existing}
 if not row['expected_insert_thread_or_existing_PCB']:
  try:
   hit._FlagAsMethod('GetInterferenceBody');b=hit.GetInterferenceBody();q=b.GetBodyBox;row['bounds_mm']=[v*1000 for v in (q() if callable(q) else q)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();(R/'fit-verification.json').write_text(json.dumps({'components':len(cs),'interferences':rows,'unexpected':[r for r in rows if not r['expected_insert_thread_or_existing_PCB']]},indent=2));print('FIT',json.dumps(rows),flush=True)
a.Extension.SaveAs(str(R/'enclosure-preview.png'),0,1,null,e,w)
for n,c in cs:
 if n=='AD-Master-base':c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.32,.35,.39,.3,.8,.2,.15,.85,0.])
 if n in ['AD-Master-lid-black','AD-Master-logo-clear','AD-Master-Washer','AD-Master-Bolt']:c.Visible=0
assert a.Extension.SaveAs(str(R/'AD-Master-Fit.SLDASM'),0,1,null,e,w);a.ViewZoomtofit2();a.Extension.SaveAs(str(R/'internal-preview.png'),0,1,null,e,w)
docs=sw.GetDocuments;docs=docs() if callable(docs) else docs
for d in docs or []:
 if d.GetPathName.lower()!=a.GetPathName.lower():d.Visible=False
a.Visible=True;sw.ActivateDoc3(a.GetTitle,False,0,e);print('Master assembly and fit review saved',flush=True)
