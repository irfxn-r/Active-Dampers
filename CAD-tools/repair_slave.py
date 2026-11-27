from pathlib import Path
import win32com.client,pythoncom,json
from win32com.client import VARIANT
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Slave/CAD/Motor-v1');sw=win32com.client.Dispatch('SldWorks.Application');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None)
d=sw.GetOpenDocumentByName(str(R/'ADS1-Base.SLDPRT'));sw.ActivateDoc3(d.GetTitle,False,0,e);f=d.FeatureByName('Motor through screws');f._FlagAsMethod('GetDefinition');v=f.GetDefinition();assert v.AccessSelections(d,null);v._FlagAsMethod('SetDepth');v.SetDepth(True,.0066);assert f.ModifyDefinition(v,d,null);d.ForceRebuild3(False);d.Save3(1,e,w)
a=sw.GetOpenDocumentByName(str(R/'Slave-Final-v2.SLDASM'));sw.ActivateDoc3(a.GetTitle,False,0,e);a.ForceRebuild3(False);a.Save3(1,e,w);a.Extension.SaveAs(str(R/'Slave-Final-v2.STEP'),0,1,null,e,w)
P='ADS1-';SLAVE=True;NAME='Slave';cs=a.GetComponents(True)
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
