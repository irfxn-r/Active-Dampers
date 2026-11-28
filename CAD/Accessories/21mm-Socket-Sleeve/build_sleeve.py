from pathlib import Path
import win32com.client,pythoncom,math,json,struct,collections,numpy as np,shutil
from win32com.client import VARIANT
R=Path(__file__).resolve().parent;OUT=R;SRC=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(SRC);exec(SRC.read_text().split('for name in [')[0],globals());R=OUT;ROOT=OUT;sw.Visible=True;null=VARIANT(pythoncom.VT_DISPATCH,None);e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);name='21mm-Socket-Sleeve-ID28p4-OD30p4-L58';path=R/(name+'.SLDPRT');d=sw.GetOpenDocumentByName(str(path))
if not d:
 d=doc();d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);plane(d);circle(d,0.,0.,.0152);circle(d,0.,0.,.0142);f=boss(d,.058,name='58mm sleeve - 28.4mm bore, 1mm wall');d.ClearSelection2(True)
 b=d.GetBodies2(0,False)[0];edges=b.GetEdges;edges=edges() if callable(edges) else edges;count=0
 for ed in edges:
  ed._FlagAsMethod('GetCurve');curve=ed.GetCurve();curve._FlagAsMethod('IsCircle')
  if curve.IsCircle():assert ed.Select4(True,null);count+=1
 assert count==4,count;f=d.FeatureManager.InsertFeatureChamfer(4,1,.0002,math.pi/4,0.,0.,0.,0.);assert f;f.Name='0.2mm rim chamfers - both ends open';d.ClearSelection2(True)
d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);d.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.30,.33,.37,.3,.8,.2,.15,0.,0.]);d.ForceRebuild3(False);d.ShowNamedView2('*Isometric',7);d.ViewZoomtofit2()
for ext in ['SLDPRT','STEP','stl']:assert d.Extension.SaveAs(str(R/(name+'.'+ext)),0,1,null,e,w),(ext,e.value)
d.Extension.SaveAs(str(R/'preview.png'),0,1,null,e,w)
b=(R/(name+'.stl')).read_bytes();n=struct.unpack_from('<I',b,80)[0];a=np.array([[struct.unpack_from('<12fH',b,84+50*i)[3+j*3:6+j*3] for j in range(3)] for i in range(n)]);scale=1000. if np.ptp(a[:,:,2])<1 else 1.;a*=scale;a[:,:,2]-=a[:,:,2].min();edges=collections.Counter()
for t in a:
 v=[tuple(round(float(z),5) for z in p) for p in t]
 for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
bad=sum(v!=2 for v in edges.values());vol=float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6);assert bad==0 and vol>0,(bad,vol);assert abs(np.ptp(a[:,:,2])-58)<.01
out=R.parents[1]/'Print-Files/Black only/21mm_Socket-protector_ID28p4_OD30p4_L58_x1.stl'
with out.open('wb') as f:
 f.write(b'21mm socket sleeve - PETG - millimetres'.ljust(80,b' '));f.write(struct.pack('<I',len(a)))
 for t in a:f.write(struct.pack('<12fH',0.,0.,0.,*t.reshape(-1).tolist(),0))
(R/'dimensions-and-print.txt').write_text('21mm impact socket protective sleeve\nSocket body: 28mm OD, 58mm long.\nSleeve bore: 28.4mm (0.2mm radial clearance). Outside: 30.4mm. Wall: 1mm. Length: 58mm. Both ends open; 0.2mm chamfers on all four rim edges.\nBlack PETG slip-fit prototype. Print upright as supplied; no supports. Add a brim if needed. Fit depends on actual socket coating and printer calibration. No retention lip is included, so it can slide off for cleaning/replacement. This is a protective cover, not a load-bearing socket component.\n')
(R/'mesh-verification.json').write_text(json.dumps({'units':'mm','ID_mm':28.4,'OD_mm':30.4,'length_mm':58,'wall_mm':1,'closed_mesh':bad==0,'volume_mm3':vol,'triangles':n,'print_file':str(out)},indent=2));print('Created sleeve',out,flush=True)
