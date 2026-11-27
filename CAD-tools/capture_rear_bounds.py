from pathlib import Path
import win32com.client,pythoncom,json
from win32com.client import VARIANT
base=Path(r'C:/Users/irfan/Documents/Projects');sw=win32com.client.Dispatch('SldWorks.Application');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
for name,folder,bn in [('Daughter','Active-Dampers/Daughter/CAD/Potted-v2','ADD2-Base'),('Master','Active-Dampers/Master/CAD/Compact-v2','AD-Master-Small-base'),('Slave','Active-Dampers/Slave/CAD/Motor-v1','ADS1-Base'),('EVC','Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6','../Compact-v5/TRIAC-v5-base')]:
 R=base/folder;q=json.loads((R/'rear-identifier.json').read_text());out={};body_counts={}
 for n in [bn,q['insert_part']]:
  path=(R/(n+'.SLDPRT')).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),1,1,'',e,w);assert d;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);boxes=[]
  bodies=d.GetBodies2(0,False);body_counts[n]=len(bodies);assert len(bodies)==1,(name,n,'must be one connected printed solid',len(bodies))
  for b in bodies:
   v=b.GetBodyBox;boxes.append(list(v() if callable(v) else v))
  out[n]=[min(q[i] for q in boxes)*1000 for i in range(3)]+[max(q[i+3] for q in boxes)*1000 for i in range(3)]
  assert d.Extension.SaveAs(str(path.with_suffix('.stl')),0,1,VARIANT(pythoncom.VT_DISPATCH,None),e,w)
 (R/'rear-body-counts.json').write_text(json.dumps(body_counts,indent=2))
 (R/'rear-native-bounds.json').write_text(json.dumps(out,indent=2));print(name,'print bounds captured',flush=True)
