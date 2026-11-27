from pathlib import Path
import win32com.client,pythoncom,json
from win32com.client import VARIANT
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter/CAD/Potted-v2');sw=win32com.client.Dispatch('SldWorks.Application');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);a=sw.GetOpenDocumentByName(str(R/'Daughter-Final.SLDASM')) or sw.OpenDoc6(str(R/'Daughter-Final.SLDASM'),2,1,'',e,w);assert a;sw.ActivateDoc3(a.GetTitle,False,0,e);a.ForceRebuild3(False)
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=False;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 ns=[c.Name2 for c in h.Components];press=any('insert' in s.lower() for s in ns) and any('base' in s.lower() or 'bolt' in s.lower() for s in ns);inside=all('PCB' in s for s in ns);row={'components':ns,'volume_mm3':h.Volume*1e9,'expected':press or inside}
 if not row['expected']:
  h._FlagAsMethod('GetInterferenceBody');b=h.GetInterferenceBody();v=b.GetBodyBox;row['bounds_mm']=[x*1000 for x in (v() if callable(v) else v)]
 rows.append(row)
m._FlagAsMethod('Done');m.Done();report={'interferences':rows,'unexpected':[r for r in rows if not r['expected']]};(R/'rear-michroma-fit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
