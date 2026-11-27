from pathlib import Path
import win32com.client,pythoncom,types,json
from win32com.client import VARIANT
r=Path(__file__).resolve().parent;sw=win32com.client.Dispatch('SldWorks.Application');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None)
p=r/'Daughter-PCB.step';d=sw.GetOpenDocumentByName(str(p))
if not d:d=sw.LoadFile4(str(p),'r',sw.GetImportFileData(str(p)),e)
assert d
kind=d.GetType;kind=kind() if callable(kind) else kind
out=r/('AD-Daughter-PCB'+('.SLDASM' if kind==2 else '.SLDPRT'));assert d.Extension.SaveAs(str(out),0,1,null,e,w)
print('native',kind,out,flush=True)
if kind==1:
 for b in d.GetBodies2(0,False) or []:
  v=b.GetBodyBox;v=v() if callable(v) else v;print(b.Name,[round(x*1000,3) for x in v])
else:
 for c in d.GetComponents(False):
  box=c.GetBox(False,False);print(c.Name2,[round(x*1000,3) for x in box] if box else '')
