from pathlib import Path
import sys,json,math
ROOT=Path(sys.argv[1]).resolve();mode=sys.argv[2];LABEL=sys.argv[3];CX=float(sys.argv[4])/1000;CY=float(sys.argv[5])/1000;TOP=float(sys.argv[6])/1000
OUT=ROOT;HELPER=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(HELPER);exec(HELPER.read_text().split('for name in [')[0],globals());ROOT=OUT
labels=json.loads((Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/CAD-tools/identifier-outlines.json')).read_text());loops=labels[LABEL];name=sys.argv[7];e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
p=ROOT/(name+'.SLDPRT');d=sw.GetOpenDocumentByName(str(p)) or sw.OpenDoc6(str(p),1,1,'',e,w);assert d;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e)
if mode=='black':
 feature='Clear '+LABEL+' aperture'
 if not d.FeatureByName(feature):
  face(d,CX,CY,TOP+.001,0,0,-1)
  for lp in loops:poly(d,[(CX+x/1000,CY+y/1000,TOP) for x,y in lp],True)
  cut(d,TOP+.00001,feature)
else:
 feature='Clear '+LABEL+' face'
 if not d.FeatureByName(feature):
  # Backing reaches the existing logo insert while staying away from screw columns.
  if LABEL!='EVC' and not d.FeatureByName('Identifier backing connected to logo'):
   plane(d)
   if LABEL=='ADCU-M':rect(d,CX-.008,CY-.006,CX+.008,CY+.0016)
   elif LABEL=='ADCU-S':rect(d,CX-.008,CY-.0016,CX+.008,CY+.006)
   elif LABEL=='ADCU-D':rect(d,CX-.008,CY-.0016,CX+.008,CY+.002)
   else:rect(d,CX-.008,CY-.0016,CX+.008,CY+.002)
   boss(d,.0008,True,'Identifier backing connected to logo')
  plane(d)
  for lp in loops:poly(d,[(CX+x/1000,CY+y/1000,0.) for x,y in lp])
  boss(d,TOP,name=feature)
finish(d,name,[.85,.93,1.] if mode!='black' else [.32,.35,.39]);print('LABEL SAVED',LABEL,mode,flush=True)
