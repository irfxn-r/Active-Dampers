"""Replace fragile through-wall name inserts with integral recessed lettering."""
from pathlib import Path
import sys,json,shutil,ast,struct,collections
import numpy as np
from shapely.geometry import Polygon,GeometryCollection
from win32com.client import VARIANT
import pythoncom
TOOLS=Path(__file__).resolve().parent
projects=TOOLS.parents[1]
NAME=sys.argv[1]
tree=ast.parse((TOOLS/'glue_rear.py').read_text())
cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
folder,bn,ln,cn,an,label,W,D,H,side,Z=cases[NAME]; R=projects/folder
helper=projects/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py'
__file__=str(helper)
exec(helper.read_text().split('for name in [')[0],globals())
ROOT=R
folder,bn,ln,cn,an,label,W,D,H,side,Z=cases[NAME]
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def op(name,kind=1):
    p=(R/(name+('.SLDASM' if kind==2 else '.SLDPRT'))).resolve()
    d=sw.GetOpenDocumentByName(str(p)) or sw.OpenDoc6(str(p),kind,1,'',e,w)
    assert d,p
    d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e)
    return d
backup=R/'Before-debossed-names';backup.mkdir(exist_ok=True)
for name,kind in [(bn,1),(an,2)]:
    p=(R/(name+('.SLDASM' if kind==2 else '.SLDPRT'))).resolve()
    if not (backup/p.name).exists():shutil.copy2(p,backup/p.name)
u,v,n=({'-X':([0.,-1.,0.],[0.,0.,1.],[-1.,0.,0.]),'+X':([0.,1.,0.],[0.,0.,1.],[1.,0.,0.]),'+Y':([-1.,0.,0.],[0.,0.,1.],[0.,1.,0.]),'-Y':([1.,0.,0.],[0.,0.,1.],[0.,-1.,0.])}[side])
center=({'-X':[0.,D/2,Z],'+X':[W,D/2,Z],'+Y':[W/2,D,Z],'-Y':[W/2,0.,Z]}[side])
def world(x,y):return [center[i]+u[i]*x/1000+v[i]*y/1000 for i in range(3)]
d=op(bn)
if d.SketchManager.ActiveSketch is not None:d.SketchManager.InsertSketch(True)
suppressed=[]
for fn in ['Rear identifier backing pocket','Michroma rear '+label+' aperture',
           'Glue fit Michroma rear '+label,'Glue recess - 0.2mm adhesive bed and edge clearance']:
    f=d.FeatureByName(fn)
    if f:
        assert f.SetSuppression2(0,2,None),fn
        suppressed.append(fn)
d.ForceRebuild3(False)
feature='Debossed '+label+' - Michroma 0.6mm'
if not d.FeatureByName(feature):
    # Original (unstencilled) font contours; XOR preserves counters in A/D.
    shape=GeometryCollection()
    for loop in json.loads((TOOLS/'michroma-outlines.json').read_text())[label]['loops']:
        shape=shape.symmetric_difference(Polygon(loop))
    shape=shape.buffer(.15,join_style=2).simplify(.008,preserve_topology=True)
    assert shape.is_valid and not shape.is_empty
    polygons=list(shape.geoms) if hasattr(shape,'geoms') else [shape]
    if d.SketchManager.ActiveSketch is not None:d.SketchManager.InsertSketch(True)
    d.ClearSelection2(True)
    assert d.Extension.SelectByRay(*[center[i]+.001*n[i] for i in range(3)],*[-a for a in n],.0001,2,False,0,0)
    d.SketchManager.InsertSketch(True)
    assert d.SketchManager.ActiveSketch is not None,'Side sketch did not open'
    d.SketchManager.AddToDB=True
    d.SketchManager.DisplayWhenAdded=False
    for polygon in polygons:
        for ring in [polygon.exterior,*polygon.interiors]:
            poly(d,[world(x,y) for x,y in list(ring.coords)[:-1]],True)
    cut(d,.0006,feature)
assert d.FeatureByName(feature)
print(NAME,'deboss feature created',flush=True)
d.ForceRebuild3(False)
bodies=d.GetBodies2(0,False);assert len(bodies)==1,(NAME,'base must be one solid',len(bodies))
assert d.Save3(1,e,w),(NAME,'native save',e.value)
print(NAME,'native base saved',flush=True)
for ext in ['stl','STEP']:
    assert d.Extension.SaveAs(str((R/(bn+'.'+ext)).resolve()),0,1,null,e,w)
# Export slicer base in millimetres, translated onto the bed without rotating.
b=(R/(bn+'.stl')).resolve().read_bytes();count=struct.unpack_from('<I',b,80)[0]
assert len(b)==84+50*count
tri=np.array([np.array(struct.unpack_from('<12fH',b,84+50*i)[3:12]).reshape(3,3) for i in range(count)])
if np.ptp(tri[:,:,0])<1:tri*=1000
tri-=tri.reshape(-1,3).min(axis=0)
edges=collections.Counter()
for t in tri:
    points=[tuple(round(float(a),5) for a in p) for p in t]
    for a,b in zip(points,points[1:]+points[:1]):edges[tuple(sorted([a,b]))]+=1
bad=sum(v!=2 for v in edges.values())
volume=float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6)
assert bad==0 and volume>0,(NAME,bad,volume)
P=R/'Print';P.mkdir(exist_ok=True)
with (P/'01-Base-PETG.stl').open('wb') as out:
    out.write(b'Integral debossed name - millimetres'.ljust(80,b' '));out.write(struct.pack('<I',len(tri)))
    for t in tri:out.write(struct.pack('<12fH',0.,0.,0.,*t.reshape(-1).tolist(),0))
old=P/'04-Rear-name-CLEAR-PETG-GLUE.stl'
if old.exists():
    shutil.copy2(old,backup/old.name);old.unlink()
a=op(an,2)
removed=[]
for c in a.GetComponents(True) or []:
    if 'Michroma-Rear-' in c.Name2:
        c.SetSuppression2(0);removed.append(c.Name2)
a.ForceRebuild3(False);assert a.Save3(1,e,w)
print(NAME,'native assembly saved; exporting STEP',flush=True)
assert a.Extension.SaveAs(str(R/(an+'.STEP')),0,1,null,e,w)
# Show rear wall and lid together.
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform')
eye=np.array(n)-.5*np.array(u)+np.array([0.,0.,.65]);eye/=np.linalg.norm(eye)
right=np.cross([0.,0.,1.],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
rot=np.array([right,up,eye]).T.reshape(-1).tolist()
a.ActiveView.Orientation3=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,rot+[0.,0.,0.,1.,0.,0.,0.]))
a.ViewZoomtofit2();a.GraphicsRedraw2()
assert a.Extension.SaveAs(str(R/'rear-debossed.png'),0,1,null,e,w)
report={'label':label,'font':'Michroma Regular','name_style':'integral deboss, no clear insert',
        'depth_mm':.6,'wall_remaining_mm':1.8,'outline_growth_per_side_mm':.15,
        'suppressed_features':suppressed,'suppressed_components':removed,
        'solid_bodies':len(bodies),'nonmanifold_edges':bad,'volume_mm3':volume,
        'bounds_mm':np.ptp(tri.reshape(-1,3),axis=0).tolist()}
(R/'rear-deboss-verification.json').write_text(json.dumps(report,indent=2)+'\n')
notes=R/('EVC-PRINT.txt' if NAME=='EVC' else 'ASSEMBLY-AND-PRINT.txt')
s=notes.read_text().split('CURRENT LETTERING REVISION')[0]
s+='''CURRENT LETTERING REVISION - INTEGRAL DEBOSSED REAR NAME
Base: use 01-Base-PETG.stl in black PETG, floor on bed. Rear Michroma names are recessed 0.6mm into the 2.4mm wall; 1.8mm wall remains. Original closed letters are restored without stencil gaps, and outlines are widened 0.15mm per side. No through-wall lettering, backing recess or separate name insert is needed. No glue is needed for the names. Lid logos remain AMS black/clear using the existing aligned lid 3MF. Other hardware, gaskets and fit requirements remain as described above.
'''
notes.write_text(s)
print(NAME,'DEBOSSED BASE AND ASSEMBLY SAVED',json.dumps(report),flush=True)
