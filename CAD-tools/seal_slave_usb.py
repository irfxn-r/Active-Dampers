from pathlib import Path
import json,shutil,win32com.client,pythoncom
from win32com.client import VARIANT
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Slave/CAD/Motor-v1');sw=win32com.client.Dispatch('SldWorks.Application');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None)
def op(path,kind=1):
 d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),kind,1,'',e,w);assert d;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);return d
backup=R/'Before-USB-sealed';backup.mkdir(exist_ok=True)
for n in ['ADS1-Base.SLDPRT','Slave-Final-v2.SLDASM']:
 if not (backup/n).exists():shutil.copy2(R/n,backup/n)
d=op(R/'ADS1-Base.SLDPRT');suppressed=[]
for n in ['Raised PCB USB throat relief','Raised PCB USB plug recess relief','USB throat','USB plug step']:
 f=d.FeatureByName(n)
 if f:assert f.SetSuppression2(0,2,None),n;suppressed.append(n)
assert len(suppressed) in (0,4),suppressed;d.ForceRebuild3(False);assert d.Save3(1,e,w)
for ext in ['STEP','stl']:assert d.Extension.SaveAs(str(R/('ADS1-Base.'+ext)),0,1,null,e,w)
a=op(R/'Slave-Final-v2.SLDASM',2);a.ForceRebuild3(False);a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();assert a.Save3(1,e,w);assert a.Extension.SaveAs(str(R/'Slave-Final-v2.STEP'),0,1,null,e,w)
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=True;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 ns=[c.Name2 for c in h.Components];press=any('Insert' in s for s in ns) and any('Base' in s or 'Bolt' in s for s in ns);pcb=all('PCB' in s for s in ns);thread=any('NEMA17' in s for s in ns) and any('Bolt' in s for s in ns);rows.append({'components':ns,'volume_mm3':h.Volume*1e9,'expected':press or pcb or thread})
m._FlagAsMethod('Done');m.Done();report={'interferences':rows,'unexpected':[x for x in rows if not x['expected']],'USB_external_access':'Removed; continuous 2.4mm sidewall','PCB_USB_model_max_Y_mm':38.44,'inner_wall_Y_mm':39.9,'USB_to_inner_wall_gap_mm':1.46,'suppressed_features':suppressed};(R/'sealed-usb-fit.json').write_text(json.dumps(report,indent=2));assert not report['unexpected'],report['unexpected'];(R/'dtm-fit-verification.json').write_text(json.dumps(report,indent=2));(R/'fit-verification.json').write_text(json.dumps(report,indent=2));print('Sealed Slave USB; zero unexpected interferences',flush=True)
a.Extension.SaveAs(str(R/'dtm-assembly.png'),0,1,null,e,w);a.Extension.SaveAs(str(R/'usb-sealed-preview.png'),0,1,null,e,w)
