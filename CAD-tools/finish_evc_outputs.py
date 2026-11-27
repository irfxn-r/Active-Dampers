from pathlib import Path
import sys,json,shutil,win32com.client,pythoncom,zipfile
from win32com.client import VARIANT
R=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6');C=R.parent/'Square-v4';sw=win32com.client.Dispatch('SldWorks.Application');null=VARIANT(pythoncom.VT_DISPATCH,None);e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def op(p,k):
 d=sw.GetOpenDocumentByName(str(p)) or sw.OpenDoc6(str(p),k,1,'',e,w);assert d,str(p);return d
d=op(R/'TRIAC-Complete-v6.SLDASM',2);d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);d.ForceRebuild3(False);assert d.Extension.SaveAs(str(R/'EVC-Final.SLDASM'),0,1,null,e,w);assert d.Extension.SaveAs(str(R/'EVC-Final.STEP'),0,1,null,e,w)
m=d.InterferenceDetectionManager;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');hits=m.GetInterferences();rows=[]
for h in hits or []:
 names=[c.Name2 for c in h.Components];expected=any('TRIAC-v5-base' in n for n in names) and any('heat-set-insert' in n for n in names);existing=all('TRIAC-PCB' in n for n in names);rows.append({'components':names,'volume_mm3':h.Volume*1e9,'expected':expected or existing})
m._FlagAsMethod('Done');m.Done();(R/'labelled-fit-verification.json').write_text(json.dumps({'interferences':rows,'unexpected':[r for r in rows if not r['expected']]},indent=2));print('EVC FIT',rows,flush=True)
# Core assembly photograph makes the identifier readable without the long harness.
v=op(R/'TRIAC-Enclosure-v6.SLDASM',2);v.Visible=True;sw.ActivateDoc3(v.GetTitle,False,0,e);v.ForceRebuild3(False);v.ShowNamedView2('*Isometric',7);v.ViewZoomtofit2();v.Extension.SaveAs(str(R/'EVC-preview.png'),0,1,null,e,w)
# Export geometry-only print files; preserve the two lid materials' common coordinates.
helper=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter/CAD/prepare_prints.py');src=helper.read_text().replace("R=Path(__file__).resolve().parent;P=R/'Print'","R=OUT;P=R/'Print'").replace('37.4-v[1]*scale','61.8-v[1]*scale').replace('AD-Daughter-base-v3','EVC-base-source').replace('AD-Daughter-lid-black-v3','TRIAC-v6-grooved-lid').replace('AD-Daughter-logo-clear-v3','EVC-clear-source').replace('AD-Daughter-gasket-PRINT','TRIAC-v6-TPU-gasket-PRINT').replace('Daughter lid','EVC lid')
shutil.copy2(R.parent/'Compact-v5/TRIAC-v5-base.stl',R/'EVC-base-source.stl');shutil.copy2(C/'TRIAC-square-clear.stl',R/'EVC-clear-source.stl');exec(src,{'__file__':str(helper),'OUT':R})
(R/'EVC-PRINT.txt').write_text('EVC identifier and TRIAC logo are clear PETG, base and lid black PETG; print the lid as one aligned multipart object. TPU gasket separately. All files are millimetres, geometry only; slice for your actual printer and filaments. Native full assembly: EVC-Final.SLDASM; portable full model: EVC-Final.STEP. Existing valve enclosure geometry and wiring retained apart from clear EVC lettering. The older Print-X1C folder is not the updated labelled geometry; use Print/ and EVC-Labelled-Print-files.zip. Physical gland/USB and sealing checks remain required.\n')
with zipfile.ZipFile(R/'EVC-Labelled-Print-files.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in (R/'Print').iterdir():z.write(p,'Print/'+p.name)
 z.write(R/'EVC-PRINT.txt','EVC-PRINT.txt')
print('EVC labelled assembly and print package saved',flush=True)
