from pathlib import Path
import sys,json,win32com.client,pythoncom
from win32com.client import VARIANT
NAME=sys.argv[1];BASE=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers');R=BASE/NAME/'CAD'/({'Daughter':'Potted-v2','Slave':'Motor-v1','Master':'Compact-v2'}[NAME]);P={'Daughter':'ADD2-','Slave':'ADS1-','Master':'AD-Master-Small-'}[NAME];names=[P+n for n in (['base','lid-black','logo-clear','gasket-PRINT'] if NAME=='Master' else ['Base','Lid','Clear','Gasket-PRINT'])];names+=([P+'Motor-seal-PRINT',P+'Motor-Spacer'] if NAME=='Slave' else []);sw=win32com.client.Dispatch('SldWorks.Application');out={};e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
for n in names:
 path=R/(n+'.SLDPRT');d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),1,1,'',e,w);assert d,n;boxes=[]
 for b in d.GetBodies2(0,False):
  v=b.GetBodyBox;boxes.append(list(v() if callable(v) else v))
 d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);assert d.Extension.SaveAs(str(R/(n+".stl")),0,1,VARIANT(pythoncom.VT_DISPATCH,None),e,w)
 out[n]=[min(q[i] for q in boxes)*1000 for i in range(3)]+[max(q[i+3] for q in boxes)*1000 for i in range(3)]
(R/'native-bounds.json').write_text(json.dumps(out,indent=2));print(NAME,'native print alignment recorded',flush=True)
