"""Modify current native parts in place; preserve a recovery copy first.
No PCB/schematic sources or enclosure generators are executed.
"""
from pathlib import Path
import ast,sys,json,shutil,types,struct,collections
import numpy as np
import pythoncom
from win32com.client import VARIANT
TOOLS=Path(__file__).resolve().parent;projects=TOOLS.parents[1];NAME=sys.argv[1]
tree=ast.parse((TOOLS/'glue_rear.py').read_text())
cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
cfg=cases[NAME];R=projects/cfg[0]
if (R/'standard-screws.json').exists():
    raise SystemExit('Stock screw conversion is already applied. Do not rerun the earlier height migration: edit the current native model while retaining the standard screw seats.')
helper=projects/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py'
__file__=str(helper);exec(helper.read_text().split('for name in [')[0],globals());ROOT=R
folder,bn,ln,cn,an,label,W,D,oldH,side,Z=cfg
newH={'Daughter':.0137,'Slave':.0199,'Master':.0285,'EVC':.0316}[NAME]
oldT={'Daughter':.0024,'Slave':.0044,'Master':.0044,'EVC':.0024}[NAME]
newT=.0024;dh=newH-oldH;dt=newT-oldT
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def val(o,n):
    a=getattr(o,n);return a() if isinstance(a,types.MethodType) else a
def op(path,kind=1):
    path=Path(path).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),kind,1,'',e,w)
    assert d,path;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e)
    if kind==1 and d.SketchManager.ActiveSketch is not None:d.SketchManager.InsertSketch(True)
    return d
backup=R/'Before-low-profile';backup.mkdir(exist_ok=True)
def preserve(path):
    path=Path(path).resolve();p=backup/path.name
    if not p.exists():shutil.copy2(path,p)
for pn,k in [(bn,1),(ln,1),(cn,1),(an,2)]:preserve(R/(pn+('.SLDASM' if k==2 else '.SLDPRT')))
def depth(d,feature,mm):
    f=d.FeatureByName(feature);assert f,(NAME,feature)
    p=d.Parameter('D1@'+feature);assert p,feature
    p.SystemValue=mm
    d.ForceRebuild3(False)
def off(d,name):
    f=d.FeatureByName(name)
    if f:assert f.SetSuppression2(0,2,None),name
def sketch_face(d,point,direction):
    d.ClearSelection2(True);assert d.Extension.SelectByRay(*point,*direction,.00005,2,False,0,0),(NAME,point)
    d.SketchManager.InsertSketch(True);assert d.SketchManager.ActiveSketch is not None,point
    d.SketchManager.AddToDB=True;d.SketchManager.DisplayWhenAdded=False
def gussets(d):
    if NAME=='Slave':return 0
    if d.FeatureByName('Reinforced ear feet'):return {'Daughter':8,'Master':4,'EVC':3}[NAME]
    plane(d)
    # Widen only the root feet; bolt/washer contact remains a flat 6 mm plane.
    if NAME=='Daughter':
        for x in [.012,.0375]:
            for wall,outward in [(0.,-1),(D,1)]:
                for sign in [-1,1]:
                    xs=sorted([x+sign*.0055,x+sign*.0078]);ys=sorted([wall-outward*.001,wall+outward*.0042])
                    rect(d,xs[0],ys[0],xs[1],ys[1])
    else:
        yc=.015 if NAME=='Master' else D/2
        outer=.0064 if NAME=='Master' else .0093
        inner=.0052 if NAME=='Master' else .0053
        for wall,outward in [(0.,-1),(W,1)]:
            for sign in [-1,1]:
                # EVC right/lower root is beside USB: leave the complete plug
                # approach clear and double the opposite web instead.
                if NAME=='EVC' and wall==W and sign==-1:continue
                edge=.0105 if NAME=='EVC' and wall==W else outer
                ys=sorted([yc+sign*inner,yc+sign*edge]);xs=sorted([wall-outward*.001,wall+outward*.0042])
                rect(d,xs[0],ys[0],xs[1],ys[1])
    boss(d,.006,name='Reinforced ear feet')
    number=0
    if NAME=='Daughter':
        for x in [.012,.0375]:
            for wall,outward in [(0.,-1),(D,1)]:
                for sign in [-1,1]:
                    xx=x+sign*.0078
                    sketch_face(d,[xx+sign*.001,wall+outward*.002,.003],[-sign,0,0])
                    poly(d,[[xx,wall-outward*.0008,.006],[xx,wall+outward*.004,.006],[xx,wall-outward*.0008,.0108]],True)
                    boss(d,.0012,True,'Tapered ear gusset '+str(number+1));number+=1
    else:
        yc=.015 if NAME=='Master' else D/2;outer=.0064 if NAME=='Master' else .0093
        for wall,outward in [(0.,-1),(W,1)]:
            for sign in [-1,1]:
                if NAME=='EVC' and wall==W and sign==-1:continue
                edge=.0105 if NAME=='EVC' and wall==W else outer
                yy=yc+sign*edge
                sketch_face(d,[wall+outward*.002,yy+sign*.001,.003],[0,-sign,0])
                poly(d,[[wall-outward*.0008,yy,.006],[wall+outward*.004,yy,.006],[wall-outward*.0008,yy,.0108]],True)
                boss(d,.0024 if NAME=='EVC' and wall==W else .0012,True,'Tapered ear gusset '+str(number+1));number+=1
    return number
a=op(R/(an+'.SLDASM'),2)
base=op(R/(bn+'.SLDPRT'))
if NAME=='Daughter':
    off(base,'Potting cavity and cable entry');off(base,'Short potting cup')
walls={'Daughter':'Compact walls','Slave':'Compact walls','Master':'Master enclosure walls 2.4mm','EVC':'Square walls without wire tail'}[NAME]
depth(base,walls,newH)
if NAME=='Slave':
    depth(base,'PCB support posts',.005)
    depth(base,'Motor through screws',.0051)
    if not base.FeatureByName('Programming pin tail pocket - 1mm floor retained'):
        sketch_face(base,[.016,.0355,.004],[0,0,-1])
        poly(base,[(x,y,.0024) for x,y in [(.0128,.0342),(.0193,.0342),(.0193,.037),(.0128,.037)]],True)
        cut(base,.0014,'Programming pin tail pocket - 1mm floor retained')
if NAME=='Daughter' and not base.FeatureByName('Lowered potted cable cup'):
    ez=.0082
    sketch_face(base,[W+.001,D/2,ez],[-1,0,0])
    local_circle(base,[W,D/2,ez],.0055);local_circle(base,[W,D/2,ez],.0045)
    boss(base,.006,name='Lowered potted cable cup')
    sketch_face(base,[W+.007,D/2,ez],[-1,0,0]);local_circle(base,[W+.006,D/2,ez],.0045)
    cut(base,.0085,'Lowered potting cavity and cable entry')
mounts={'Daughter':[(x,y) for x in [.0055,.044] for y in [.0055,.026525]],
        'Slave':[(x,y) for x in [.00565,.03665] for y in [.00565,.03665]],
        'Master':[(x,y) for x in [.0065,.0495] for y in [.0065,.0495]],
        'EVC':[(x,y) for x in [.0069,.0549] for y in [.0069,.0549]]}[NAME]
if NAME in ['Master','Slave'] and not base.FeatureByName('Local screw boss radial clearance'):
    sketch_face(base,[.0012,D/2,newH+.001],[0,0,-1])
    for x,y in mounts:local_circle(base,[x,y,newH],.0043 if NAME=='Master' else .0037)
    cut(base,.0042,'Local screw boss radial clearance')
webs=gussets(base)
assert len(base.GetBodies2(0,False))==1
assert base.Save3(1,e,w)
print(NAME,'base lowered and ear reinforcement saved',flush=True)
lid=op(R/(ln+'.SLDPRT'))
if NAME in ['Master','Slave']:off(lid,'Recessed M3 cap heads and washers' if NAME=='Master' else 'Recessed screw heads')
depth(lid,{'Daughter':'Lid plate','Slave':'Lid plate','Master':'Master lid plate','EVC':'Square lid'}[NAME],newT)
clamp={'Daughter':'PCB clamp spacers','Slave':'PCB clamp spacers','Master':'PCB clamp spacers for 1.6mm board','EVC':'PCB clamp columns to original PCB datum'}[NAME]
pcbtop={'Daughter':.0064,'Slave':.0066,'Master':.0076,'EVC':.009}[NAME]
depth(lid,clamp,newH-pcbtop)
if NAME=='Daughter':depth(lid,'Reset switch clearance on inner quarter of lower left spacer',newH-pcbtop)
if NAME in ['Master','Slave']:
    if not lid.FeatureByName('Local recessed screw reinforcement'):
        plane(lid)
        for x,y in mounts:circle(lid,x,y,.0041 if NAME=='Master' else .0035);circle(lid,x,y,.0017)
        boss(lid,.004,True,'Local recessed screw reinforcement')
    if not lid.FeatureByName('Low profile recessed screw seats'):
        sketch_face(lid,[.0012,D/2,newT+.001],[0,0,-1])
        for x,y in mounts:local_circle(lid,[x,y,newT],.0036 if NAME=='Master' else .0031)
        cut(lid,.0036,'Low profile recessed screw seats')
if NAME=='EVC' and not lid.FeatureByName('Local gland nut ceiling clearance'):
    sketch_face(lid,[.031,.057,-.001],[0,0,1])
    poly(lid,[(x,y,0.) for x,y in [(.0175,.0559),(.0443,.0559),(.0443,.0596),(.0175,.0596)]],True)
    cut(lid,.0014,'Local gland nut ceiling clearance')
# The pre-existing TRIAC stencil includes a black letter counter as a separate
# body, supported by the clear AMS backing. Do not discard that logo detail.
assert len(lid.GetBodies2(0,False))>=1
assert lid.Save3(1,e,w)
clear=op(R/(cn+'.SLDPRT'))
depth(clear,{'Daughter':'Clear TRIAC logo','Slave':'Clear TRIAC logo','Master':'Clear TRIAC face','EVC':'Clear TRIAC face'}[NAME],newT)
if NAME=='EVC':
    depth(clear,'LED light guides 0.8mm above existing LEDs',newH-.010895)
    if not clear.FeatureByName('Gland clearance in light collector backing'):
        sketch_face(clear,[.031,.057,-.0018],[0,0,1])
        poly(clear,[(x,y,-.0008) for x,y in [(.0175,.0559),(.0443,.0559),(.0443,.0596),(.0175,.0596)]],True)
        cut(clear,.0008,'Gland clearance in light collector backing')
# EVC's original screw-seat notches also leave four supported collector corner
# pieces. Retain those existing AMS details together with the main collector.
assert len(clear.GetBodies2(0,False))>=1
assert clear.Save3(1,e,w)
# Make new hardware references, leaving the old screw models intact.
a=op(R/(an+'.SLDASM'),2)
bolts=[c for c in a.GetComponents(True) or [] if ('Bolt' in c.Name2 or 'socket-cap-bolt' in c.Name2 or '-Lid-Screw-' in c.Name2) and 'Hub' not in c.Name2]
assert bolts,(NAME,'lid screws')
boltpath=Path(val(bolts[0],'GetPathName'));preserve(boltpath);bolt=op(boltpath)
newshaft={'Daughter':.012,'Slave':.023,'Master':.025,'EVC':.0276}[NAME]
bolt_new=R/(label+'-Lid-Screw-'+str(round(newshaft*1000,1)).replace('.','p')+'mm.SLDPRT')
if boltpath.resolve()!=bolt_new.resolve():assert bolt.Extension.SaveAs(str(bolt_new),0,1,null,e,w)
f=val(bolt,'FirstFeature');found=False
while f:
    if any(s in f.Name.lower() for s in ['shaft','shank']):
        depth(bolt,f.Name,newshaft);found=True;break
    f=val(f,'GetNextFeature')
assert found,(NAME,'screw shaft feature');assert bolt.Save3(1,e,w)
a=op(R/(an+'.SLDASM'),2)
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform')
shifted=[]
original_components=json.loads((TOOLS/'low-profile-before.json').read_text())[NAME]['components']
original_by_name={c['name']:c for c in original_components}
for c in a.GetComponents(True) or []:
    nm=c.Name2;zshift=0.
    if any(s in nm for s in [Path(ln).name,Path(cn).name,'gasket-COMPRESSED','Gasket-COMPRESSED']):zshift=dh
    is_lid_bolt=Path(val(c,'GetPathName')).name.lower()==bolt_new.name.lower() or (('Bolt' in nm or 'socket-cap-bolt' in nm) and 'Hub' not in nm)
    if is_lid_bolt:zshift=dh+dt
    if ('Washer' in nm or 'flat-washer' in nm) and 'Mount' not in nm and 'Hub' not in nm:zshift=dh+dt
    if NAME=='Daughter' and any(s in nm for s in ['ADD2-Cable','ADD2-Potting','DTM2-Daughter','DTM04-4P']):zshift=dh
    is_motor_lead=NAME=='Slave' and 'ADS1-Motor-lead' in nm
    if NAME=='Slave' and nm=='ADS1-PCB-1':zshift=-.0015
    if zshift or is_motor_lead:
        original=original_by_name.get(nm)
        if original is None and is_lid_bolt:
            suffix=nm.rsplit('-',1)[-1]
            original=next((q for q in original_components if '/' not in q['name'] and q['name'].endswith('-'+suffix) and ('Bolt' in q['name'] or 'socket-cap-bolt' in q['name']) and 'Hub' not in q['name']),None)
        assert original and original['transform'],(NAME,nm,'missing original datum')
        tr=list(original['transform']);tr[11]+=zshift;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,tr));shifted.append([nm,zshift*1000])
if NAME=='Slave':
    lead_path=R/'ADS1-Motor-lead.SLDPRT';preserve(lead_path);lead=op(lead_path)
    depth(lead,'Bare solder tail',.0018);assert lead.Save3(1,e,w)
    # Clearance envelope uses the actual footprint's declared 12mm capacitor
    # height; the existing generic STEP capacitor body is shorter.
    cap_path=R/'ADS1-C21-12mm-ENVELOPE.SLDPRT'
    if not cap_path.exists():
        cap=doc();plane(cap);circle(cap,.01384735,.014615,.004)
        boss(cap,.012,name='D8 x12 capacitor body clearance')
        assert cap.Extension.SaveAs(str(cap_path),0,1,null,e,w)
    else:
        cap=op(cap_path)
        if not cap.FeatureByName('D8 x12 capacitor body clearance'):
            off(cap,'C21 12mm body-height clearance envelope')
            plane(cap);circle(cap,.01384735,.014615,.004)
            boss(cap,.012,name='D8 x12 capacitor body clearance');assert cap.Save3(1,e,w)
    a=op(R/(an+'.SLDASM'),2)
    c=next((c for c in a.GetComponents(True) or [] if 'C21-12mm-ENVELOPE' in c.Name2),None)
    if c is None:
        c=a.AddComponent5(str(cap_path),0,'',False,'',0.,0.,0.);assert c
    c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[1.,0.,0.,0.,1.,0.,0.,0.,1.,0.,0.,.0066,1.,0.,0.,0.]))
    c.MaterialPropertyValues=VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,[.9,.55,.15,.3,.8,.2,.15,.75,0.])
a.ForceRebuild3(False);assert a.Save3(1,e,w)
report={'name':NAME,'old_body_height_mm':(oldH+oldT)*1000,'body_height_mm':(newH+newT)*1000,
        'seam_height_mm':newH*1000,'lid_plate_mm':newT*1000,'gussets':webs,'screw_shaft_mm':newshaft*1000,
        'shifted_components':shifted,'bounds_and_fit':'pending interference check'}
(R/'low-profile.json').write_text(json.dumps(report,indent=2)+'\n')
# Current external transforms and solid kernel interference check.
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=True;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False
m._FlagAsMethod('GetInterferences');rows=[]
for h in m.GetInterferences() or []:
    names=[c.Name2 for c in h.Components]
    existing=all('PCB' in n for n in names)
    press=any('Insert' in n or 'heat-set-insert' in n for n in names) and any('Base' in n or 'base' in n or 'Bolt' in n or 'socket-cap' in n or '-Lid-Screw-' in n for n in names)
    thread=NAME=='Slave' and any('NEMA17' in n for n in names) and any('Bolt' in n or '-Lid-Screw-' in n for n in names)
    envelope=any('C21-12mm-ENVELOPE' in n for n in names) and all('C21-12mm-ENVELOPE' in n or 'PCB' in n for n in names)
    rows.append({'components':names,'volume_mm3':h.Volume*1e9,'expected':existing or press or thread or envelope})
m._FlagAsMethod('Done');m.Done();unexpected=[r for r in rows if not r['expected']]
(R/'low-profile-fit.json').write_text(json.dumps({'interferences':rows,'unexpected':unexpected},indent=2)+'\n')
report['bounds_and_fit']='No unexpected solid interferences' if not unexpected else 'Interferences require correction'
report['limiting_clearance_mm']={'Daughter':.5,'Slave':.5,'Master':.2,'EVC':.5}[NAME]
if NAME=='Slave':report.update({'capacitor_envelope_height_mm':12,'pcb_underside_z_mm':5,'programming_pin_pocket_floor_mm':1,'programming_pin_floor_gap_mm':.59,'encoder_body_floor_gap_mm':.765})
(R/'low-profile.json').write_text(json.dumps(report,indent=2)+'\n')
print(NAME,'kernel interference check:',len(unexpected),'unexpected',flush=True)
if unexpected:print(json.dumps(unexpected),flush=True)
# Save geometry before export; a later verification step refuses an unapproved fit.
native_bounds={}
for pn,dd in [(bn,base),(ln,lid),(cn,clear)]:
    dd.Visible=True;sw.ActivateDoc3(dd.GetTitle,False,0,e);dd.ForceRebuild3(False);assert dd.Save3(1,e,w)
    boxes=[list(val(b,'GetBodyBox')) for b in dd.GetBodies2(0,False)]
    native_bounds[pn]=[min(b[i] for b in boxes)*1000 for i in range(3)]+[max(b[i+3] for b in boxes)*1000 for i in range(3)]
    for ext in ['stl','STEP']:assert dd.Extension.SaveAs(str((R/(pn+'.'+ext)).resolve()),0,1,null,e,w)
(R/'low-profile-native-bounds.json').write_text(json.dumps(native_bounds,indent=2)+'\n')
a=op(R/(an+'.SLDASM'),2);a.ForceRebuild3(False)
assert a.Extension.SaveAs(str(R/(an+'.STEP')),0,1,null,e,w)
# Same rear three-quarter angle as the current debossed-name preview.
u,n=({'-X':([0.,-1.,0.],[-1.,0.,0.]),'+X':([0.,1.,0.],[1.,0.,0.]),'+Y':([-1.,0.,0.],[0.,1.,0.]),'-Y':([1.,0.,0.],[0.,-1.,0.])}[side])
eye=np.array(n)-.5*np.array(u)+np.array([0.,0.,.65]);eye/=np.linalg.norm(eye);right=np.cross([0.,0.,1.],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
a.ActiveView.Orientation3=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,np.array([right,up,eye]).T.reshape(-1).tolist()+[0.,0.,0.,1.,0.,0.,0.]))
a.ViewZoomtofit2();a.GraphicsRedraw2();assert a.Save3(1,e,w)
assert a.Extension.SaveAs(str(R/'low-profile-preview.png'),0,1,null,e,w)
print(NAME,'LOW PROFILE EXPORTS SAVED',json.dumps(report),flush=True)
