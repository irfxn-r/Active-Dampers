from pathlib import Path
SRC=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals())
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter/CAD/Potted-v2');e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);a=sw.GetOpenDocumentByName(str(R/'Daughter-Final.SLDASM'));assert a
c=next(c for c in a.GetComponents(False) if c.Name2.endswith('/imu_daughter_board_PCB.step-1'));c._FlagAsMethod('GetModelDoc2');d=c.GetModelDoc2();d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e)
if not d.FeatureByName('H4 existing KiCad 2.2mm drill - 3D reference correction'):
 assert d.Extension.SaveAs(str(R/'Before-glued-rear-inserts/PCB-reference-before-H4.STEP'),0,1,null,e,w)
 face(d,.0028,.0028,.003,0.,0.,-1.);local_circle(d,[.0028,.0028,.00151],.0011);cut(d,.003,'H4 existing KiCad 2.2mm drill - 3D reference correction')
 d.ForceRebuild3(False)
 assert d.Extension.SaveAs(str(R/'Daughter-PCB-reference.SLDPRT'),0,1,null,e,w),(e.value,w.value)
d.Save3(1,e,w)
p=c.GetParent
for i in range(3):
 if not p:break
 p._FlagAsMethod('GetModelDoc2');md=p.GetModelDoc2();md.ForceRebuild3(False);md.Save3(1,e,w);p=p.GetParent
sw.ActivateDoc3(a.GetTitle,False,0,e);a.ForceRebuild3(False);a.Save3(1,e,w);a.Extension.SaveAs(str(R/'Daughter-Final.STEP'),0,1,null,e,w)
print('Daughter 3D H4 drill corrected; actual KiCad file untouched',flush=True)
