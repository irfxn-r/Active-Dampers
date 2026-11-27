from pathlib import Path
OUT=Path(__file__).resolve().parent;SRC=OUT.parents[2]/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py';__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());ROOT=OUT
p=ROOT/'AD-Daughter-lid-black-v2.SLDPRT';d=sw.GetOpenDocumentByName(str(p));assert d;d.Visible=True;e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);sw.ActivateDoc3(d.GetTitle,False,0,e)
f=d.FeatureByName('Recessed M3 head and washer counterbores');assert f;data=zz(f,'GetDefinition');assert data.AccessSelections(d,null);data.SetDepth(True,.0031);assert f.ModifyDefinition(data,d,null);f.Name='Recessed M3 cap heads - 0.5mm roof above gasket';finish(d,'AD-Daughter-lid-black-v2')
__file__=str(OUT/'build_wires.py');exec(Path(__file__).read_text(),globals())
