from pathlib import Path
SRC=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals())
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Slave/CAD/Motor-v1');d=sw.GetOpenDocumentByName(str(R/'ADS1-Base.SLDPRT'));e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);sw.ActivateDoc3(d.GetTitle,False,0,e)
if not d.FeatureByName('Raised PCB USB throat relief'):
 face(d,.02855,.0433,.0095,0,-1,0);rounded(d,[.02855,.0423,.0095],[1,0,0],[0,0,1],.014,.009,.001);cut(d,.0021,'Raised PCB USB plug recess relief')
 face(d,.02855,.0433,.0095,0,-1,0);rounded(d,[.02855,.0402,.0095],[1,0,0],[0,0,1],.0104,.0044,.001);cut(d,.0025,'Raised PCB USB throat relief')
 d.ForceRebuild3(False);d.Save3(1,e,w)
a=sw.GetOpenDocumentByName(str(R/'Slave-Final-v2.SLDASM'));sw.ActivateDoc3(a.GetTitle,False,0,e);a.ForceRebuild3(False);a.Save3(1,e,w);a.Extension.SaveAs(str(R/'Slave-Final-v2.STEP'),0,1,VARIANT(pythoncom.VT_DISPATCH,None),e,w);a.Extension.SaveAs(str(R/'preview.png'),0,1,VARIANT(pythoncom.VT_DISPATCH,None),e,w)
print('USB relief follows raised PCB; removal only, no new interfering solids',flush=True)
