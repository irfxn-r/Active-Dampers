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
parts=['AD-Daughter-base-v3','AD-Daughter-lid-black-v3','AD-Daughter-logo-clear-v3','AD-Daughter-gasket-COMPRESSED','AD-M3x25-bolt','AD-M3-washer','AD-M3-insert-PROVISIONAL','AD-M4-9mm-washer','AD-M12-gland-PROVISIONAL','AD-M12-locknut-PROVISIONAL','AD-M12-gland-seal-PROVISIONAL','AD-J2-HEADER-ENVELOPE','AD-C16-ENVELOPE','AD-L1-ENVELOPE']
for n in parts:op(n)
op('AD-Daughter-PCB',2)
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);assert a
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform');I=[1.,0.,0.,0.,1.,0.,0.,0.,1.];cs=[]
def add(n,pos,rot=I,kind=1,color=None,trans=0):
 p=R/(n+('.SLDASM' if kind==2 else '.SLDPRT'));c=a.AddComponent5(str(p),0,'',False,'',0.,0.,0.);assert c,n;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+pos+[1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True)
 if color:c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,color+[.3,.8,.2,.15,trans,0.])
 cs.append((n,c));return c
add('AD-Daughter-base-v3',[0.,0.,0.],color=[.32,.35,.39]);add('AD-Daughter-PCB',[.00775,.0081875,.0058],kind=2)
add('AD-Daughter-lid-black-v3',[0.,0.,.0266],color=[.32,.35,.39]);add('AD-Daughter-logo-clear-v3',[0.,0.,.0266],color=[.85,.9,.95],trans=.6);add('AD-Daughter-gasket-COMPRESSED',[0.,0.,.0266],color=[.12,.6,.5])
for x in [.005,.049]:
 for y in [.005,.0324]:
  add('AD-M3-insert-PROVISIONAL',[x,y,.0028],color=[.72,.5,.15]);add('AD-M3x25-bolt',[x,y,.0279],color=[.4,.42,.45])
for ey in [-.005,.0424]:add('AD-M4-9mm-washer',[.027,ey,.006],color=[.55,.57,.6])
rot=[0.,0.,-1.,0.,1.,0.,1.,0.,0.]
add('AD-M12-gland-seal-PROVISIONAL',[.054,.0187,.016],rot,color=[.04]*3);add('AD-M12-gland-PROVISIONAL',[.055,.0187,.016],rot,color=[.2,.22,.25]);add('AD-M12-locknut-PROVISIONAL',[.0486,.0187,.016],rot,color=[.2,.22,.25])
add('AD-J2-HEADER-ENVELOPE',[.02321,.0258025,.0074],color=[.2,.22,.25]);add('AD-C16-ENVELOPE',[.0345,.0136875,.0074],[0.,1.,0.,-1.,0.,0.,0.,0.,1.],color=[.35,.25,.17]);add('AD-L1-ENVELOPE',[.033,.0204375,.0074],color=[.25,.26,.28])
for n in ['AD-V2-Wire-1-VIN','AD-V2-Wire-2-CANP','AD-V2-Wire-3-CANN','AD-V3-Wire-4-GND']:
 op(n);add(n,[0.,0.,0.],color={'AD-V2-Wire-1-VIN':[.85,.03,.03],'AD-V2-Wire-2-CANP':[.95,.4,.03],'AD-V2-Wire-3-CANN':[.42,.45,.48],'AD-V3-Wire-4-GND':[.15,.16,.18]}[n])
op('AD-Cable-jacket');add('AD-Cable-jacket',[.049,.0187,.016],rot,color=[.15,.16,.18])
a.ForceRebuild3(False);a.ActiveView.DisplayMode=4;a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();e,w=refs();assert a.Extension.SaveAs(str(R/'AD-Daughter-Complete-v4.SLDASM'),0,1,null,e,w);assert a.Extension.SaveAs(str(R/'AD-Daughter-Complete-v4.STEP'),0,1,null,e,w)
m=a.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for hit in hits or []:
 names=[c.Name2 for c in hit.Components];expected=any('AD-M3-insert' in n for n in names) and any(('AD-Daughter-base' in n or 'AD-M3x25-bolt' in n) for n in names)
 rows.append({'components':names,'volume_mm3':hit.Volume*1e9,'expected_insert_fit':expected})
m._FlagAsMethod('Done');m.Done();(R/'fit-verification.json').write_text(json.dumps({'components':len(cs),'interferences':rows,'unexpected':[r for r in rows if not r['expected_insert_fit']]},indent=2));print('FIT',json.dumps(rows),flush=True)
a.Extension.SaveAs(str(R/'enclosure-preview.png'),0,1,null,e,w)
for n,c in cs:
 if n=='AD-Daughter-base-v3':c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.32,.35,.39,.3,.8,.2,.15,.85,0.])
 if n in ['AD-Daughter-lid-black-v3','AD-Daughter-logo-clear-v3','AD-M3-washer','AD-M3x25-bolt']:c.Visible=0
assert a.Extension.SaveAs(str(R/'AD-Daughter-Fit-v4.SLDASM'),0,1,null,e,w);a.ViewZoomtofit2();a.Extension.SaveAs(str(R/'internal-preview.png'),0,1,null,e,w)
docs=sw.GetDocuments;docs=docs() if callable(docs) else docs
for d in docs or []:
 if d.GetPathName.lower()!=a.GetPathName.lower():d.Visible=False
a.Visible=True;sw.ActivateDoc3(a.GetTitle,False,0,e)
print('Assembly and fit review saved',flush=True)
