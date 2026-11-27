from pathlib import Path
import win32com.client,pythoncom,json,types,time
from win32com.client import VARIANT
R=Path(__file__).resolve().parent;sw=win32com.client.Dispatch('SldWorks.Application');sw.Visible=True;null=VARIANT(pythoncom.VT_DISPATCH,None);e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
d=sw.OpenDoc6(str(R/'AD-Daughter-Complete-v4.SLDASM'),2,1,'',e,w);assert d,e.value
print('Opened',len(d.GetComponents(True)),flush=True)
d.ForceRebuild3(False);m=d.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 names=[c.Name2 for c in h.Components];expected=any('AD-M3-insert' in n for n in names) and (any('AD-Daughter-base' in n for n in names) or any('AD-M3x25-bolt' in n for n in names));row={'components':names,'volume_mm3':h.Volume*1e9,'expected_insert_or_thread_fit':expected}
 if not expected:
  try:
   h._FlagAsMethod('GetInterferenceBody');b=h.GetInterferenceBody();q=b.GetBodyBox;row['bounds_mm']=[v*1000 for v in (q() if callable(q) else q)]
  except Exception:pass
 rows.append(row)
m._FlagAsMethod('Done');m.Done();out={'components':len(d.GetComponents(True)),'interferences':rows,'unexpected':[r for r in rows if not r['expected_insert_or_thread_fit']]};(R/'fit-verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
d.ActiveView.DisplayMode=4;d.ShowNamedView2('*Isometric',7);d.ViewZoomtofit2();d.Extension.SaveAs(str(R/'enclosure-preview.png'),0,1,null,e,w)
for c in d.GetComponents(True):
 n=c.Name2
 if n.startswith('AD-Daughter-base'):c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.32,.35,.39,.3,.8,.2,.15,.85,0.])
 if n.startswith(('AD-Daughter-lid-black','AD-Daughter-logo-clear','AD-M3x25-bolt')):c.Visible=0
assert d.Extension.SaveAs(str(R/'AD-Daughter-Fit-v4.SLDASM'),0,1,null,e,w);d.Extension.SaveAs(str(R/'internal-preview.png'),0,1,null,e,w)
print('Final verification and review saved',flush=True)
