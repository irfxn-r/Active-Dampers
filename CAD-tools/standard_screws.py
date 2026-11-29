"""Use stock lid screws without increasing the enclosure height."""
from pathlib import Path
import ast,json,sys,types,shutil
import pythoncom
from win32com.client import VARIANT
T=Path(__file__).resolve().parent;projects=T.parents[1];NAME=sys.argv[1]
assert NAME in ['Slave','EVC']
tree=ast.parse((T/'glue_rear.py').read_text());cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
cfg=cases[NAME];R=projects/cfg[0]
helper=projects/'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py'
__file__=str(helper);exec(helper.read_text().split('for name in [')[0],globals());ROOT=R
_,bn,ln,cn,an,label,W,D,_,side,Z=cfg
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def val(o,k):
    a=getattr(o,k);return a() if isinstance(a,types.MethodType) else a
def op(path,kind=1):
    path=Path(path).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),kind,1,'',e,w)
    assert d,path;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);return d
def depth(d,name,value):
    p=d.Parameter('D1@'+name);assert p,name;p.SystemValue=value;d.ForceRebuild3(False)
backup=R/'Before-standard-screws';backup.mkdir(exist_ok=True)
for name,ext in [(bn,'.SLDPRT'),(ln,'.SLDPRT'),(an,'.SLDASM')]:
    source=(R/(name+ext)).resolve();dest=backup/source.name
    if not dest.exists():shutil.copy2(source,dest)
q=json.loads((R/'low-profile.json').read_text());newlength=20 if NAME=='Slave' else 25
baseline=backup/'assembly-datums.json'
a=op(R/(an+'.SLDASM'),2)
if baseline.exists():before=json.loads(baseline.read_text())
else:
    before={'screw_mm':q['screw_shaft_mm'],'components':[{'name':c.Name2,'path':val(c,'GetPathName'),'transform':list(c.Transform2.ArrayData)} for c in a.GetComponents(True) or []]}
    baseline.write_text(json.dumps(before,indent=2)+'\n')
drop=(before['screw_mm']-newlength)/1000
assert 0<drop<.004
seat=.0036+drop;reinforcement=.004+drop;pocket=.0042+drop
base=op(R/(bn+'.SLDPRT'));depth(base,'Local screw boss radial clearance' if NAME=='Slave' else '0.2mm radial clearance around recessed screw-seat bosses',pocket)
assert len(base.GetBodies2(0,False))==1;assert base.Save3(1,e,w)
lid=op(R/(ln+'.SLDPRT'))
depth(lid,'Local recessed screw reinforcement' if NAME=='Slave' else 'Reinforced recessed screw seats',reinforcement)
depth(lid,'Low profile recessed screw seats' if NAME=='Slave' else '8mm counterbores for cap screws and washers',seat)
assert lid.Save3(1,e,w)
a=op(R/(an+'.SLDASM'),2)
bolts=[c for c in a.GetComponents(True) or [] if '-Lid-Screw-' in c.Name2]
assert len(bolts)==4
source=Path(val(bolts[0],'GetPathName'));dest=backup/source.name
if not dest.exists():shutil.copy2(source,dest)
bolt=op(source);newpath=R/(label+'-Lid-Screw-'+str(newlength)+'mm-STOCK.SLDPRT')
if source.resolve()!=newpath.resolve():assert bolt.Extension.SaveAs(str(newpath),0,1,null,e,w)
f=val(bolt,'FirstFeature');found=False
while f:
    if any(s in f.Name.lower() for s in ['shaft','shank']):depth(bolt,f.Name,newlength/1000);found=True;break
    f=val(f,'GetNextFeature')
assert found;assert bolt.Save3(1,e,w)
a=op(R/(an+'.SLDASM'),2)
sw._FlagAsMethod('GetMathUtility');mu=sw.GetMathUtility();mu._FlagAsMethod('CreateTransform')
original={c['name']:c for c in before['components']}
for c in a.GetComponents(True) or []:
    name=c.Name2
    isbolt=Path(val(c,'GetPathName')).resolve()==newpath.resolve()
    iswasher=('Washer' in name or 'flat-washer' in name) and 'Mount' not in name and 'Hub' not in name and 'sealing' not in name
    if not (isbolt or iswasher):continue
    old=original.get(name)
    if old is None and isbolt:
        idx=name.rsplit('-',1)[-1];old=next(v for v in before['components'] if '-Lid-Screw-' in v['name'] and v['name'].endswith('-'+idx))
    assert old,name
    tr=list(old['transform']);tr[11]-=drop;c.Transform2=mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY|pythoncom.VT_R8,tr))
a.ForceRebuild3(False);assert a.Save3(1,e,w)
m=a.InterferenceDetectionManager;m.TreatSubAssembliesAsComponents=True;m.TreatCoincidenceAsInterference=False;m.IncludeMultibodyPartInterferences=False;m._FlagAsMethod('GetInterferences');rows=[]
for hit in m.GetInterferences() or []:
    names=[c.Name2 for c in hit.Components]
    pcb=all('PCB' in n for n in names)
    insert=any('Insert' in n or 'heat-set-insert' in n for n in names) and any('Base' in n or 'base' in n or 'Lid-Screw' in n for n in names)
    thread=NAME=='Slave' and any('NEMA17' in n for n in names) and any('Lid-Screw' in n for n in names)
    envelope=any('C21-12mm-ENVELOPE' in n for n in names) and all('C21-12mm-ENVELOPE' in n or 'PCB' in n for n in names)
    rows.append({'components':names,'volume_mm3':hit.Volume*1e9,'expected':pcb or insert or thread or envelope})
m._FlagAsMethod('Done');m.Done();bad=[r for r in rows if not r['expected']]
(R/'standard-screws-fit.json').write_text(json.dumps({'interferences':rows,'unexpected':bad},indent=2)+'\n')
print(NAME,'stock screw fit:',len(bad),'unexpected interferences',flush=True)
assert not bad,bad
q['screw_shaft_mm']=newlength;q['standard_screws']=True;q['counterbore_depth_mm']=seat*1000
q['screw_reinforcement_depth_mm']=reinforcement*1000;q['base_boss_pocket_depth_mm']=pocket*1000
q['retained_seat_floor_mm']=2.8
(R/'low-profile.json').write_text(json.dumps(q,indent=2)+'\n')
(R/'low-profile-fit.json').write_text(json.dumps({'interferences':rows,'unexpected':bad},indent=2)+'\n')
for name,d in [(bn,base),(ln,lid)]:
    sw.ActivateDoc3(d.GetTitle,False,0,e);assert d.Save3(1,e,w)
    for ext in ['stl','STEP']:assert d.Extension.SaveAs(str((R/(name+'.'+ext)).resolve()),0,1,null,e,w)
a=op(R/(an+'.SLDASM'),2);a.ForceRebuild3(False);assert a.Save3(1,e,w)
assert a.Extension.SaveAs(str(R/(an+'.STEP')),0,1,null,e,w)
a.ViewZoomtofit2();a.GraphicsRedraw2();assert a.Extension.SaveAs(str(R/'low-profile-preview.png'),0,1,null,e,w)
(R/'standard-screws.json').write_text(json.dumps({'thread':'M3','length_mm':newlength,'quantity':4,'cutting_required':False,'head':'socket cap','washer':'existing flat washer','housing_height_unchanged_mm':q['body_height_mm'],'seat_floor_mm':2.8,'head_recess_below_outer_face_mm':.1+drop*1000,'unexpected_interferences':len(bad)},indent=2)+'\n')
print(NAME,'STANDARD SCREWS AND ASSEMBLY EXPORTED',flush=True)
