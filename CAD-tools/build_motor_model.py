from pathlib import Path
import json
OUT=Path(__file__).resolve().parents[1]/'Slave/CAD/Motor-v1';HELPER=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(HELPER);exec(HELPER.read_text().split('for name in [')[0],globals());ROOT=OUT;W=D=.0423
mounts=[(x,y) for x in [.00565,.03665] for y in [.00565,.03665]];leads=[(x,.005365) for x in [.01425,.01885,.02345,.02805]]
def outline(d):poly(d,[(.003,0,0),(.0393,0,0),(.0423,.003,0),(.0423,.0393,0),(.0393,.0423,0),(.003,.0423,0),(0,.0393,0),(0,.003,0)])
for name,length,color in [('Rear',.007,[.6,.62,.66]),('Laminations',.026,[.11,.12,.13]),('Front',.007,[.6,.62,.66])]:
 d=doc();plane(d);outline(d);boss(d,length,True,'NEMA17 '+name)
 if name=='Rear':
  face(d,.02115,.02115,.001,0,0,-1)
  for x,y in mounts:local_circle(d,[x,y,0],.00125)
  cut(d,.0045,'Provisional rear mounting threads')
  face(d,.02115,.02115,.001,0,0,-1)
  for x,y in leads:local_circle(d,[x,y,0],.0011)
  cut(d,.0071,'Provisional motor wire entry')
 if name=='Front':
  face(d,.02115,.02115,-.008,0,0,1);local_circle(d,[.02115,.02115,-.007],.011);boss(d,.002,name='22mm locating register')
  face(d,.02115,.02115,.001,0,0,-1);local_circle(d,[.02115,.02115,0],.002525);cut(d,.0091,'Shaft bore')
  face(d,.00565,.00565,-.008,0,0,1)
  for x,y in mounts:local_circle(d,[x,y,-.007],.00125)
  cut(d,.0045,'Standard 31mm front mounting pattern')
 finish(d,'ADS1-Motor-'+name,color)
d=doc();plane(d);circle(d,.02115,.02115,.0025);boss(d,.026,True,'5mm shaft with 24mm projection beyond register');finish(d,'ADS1-Motor-Shaft',[.7,.71,.73])
for n in ['Rear','Laminations','Front','Shaft']:
 e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);sw.OpenDoc6(str(ROOT/('ADS1-Motor-'+n+'.SLDPRT')),1,1,'',e,w)
a=sw.NewDocument(sw.GetUserPreferenceStringValue(9),0,0.,0.);sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform')
for name,z,col in [('Rear',0,[.6,.62,.66]),('Laminations',-.007,[.11,.12,.13]),('Front',-.033,[.6,.62,.66]),('Shaft',-.040,[.7,.71,.73])]:
 c=a.AddComponent5(str(ROOT/('ADS1-Motor-'+name+'.SLDPRT')),0,'',False,'',0.,0.,0.);assert c;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[1.,0.,0.,0.,1.,0.,0.,0.,1.,0.,0.,z,1.,0.,0.,0.]));c.Select4(False,null,False);a._FlagAsMethod('FixComponent');a.FixComponent();a.ClearSelection2(True);c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,col+[.3,.8,.2,.15,0.,0.])
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);a.Visible=True;sw.ActivateDoc3(a.GetTitle,False,0,e);a.ForceRebuild3(False);a.ShowNamedView2('*Isometric',7);a.ViewZoomtofit2();assert a.Extension.SaveAs(str(ROOT/'ADS1-NEMA17-Model.SLDASM'),0,1,null,e,w);assert a.Extension.SaveAs(str(ROOT/'ADS1-NEMA17-Model.STEP'),0,1,null,e,w);print('NEMA17 motor reference assembly complete',flush=True)
