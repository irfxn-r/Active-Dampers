"""Verify current native geometry, regenerate aligned lid prints and refresh handoff."""
from pathlib import Path
import ast,json,struct,collections,types,shutil,hashlib,zipfile,xml.etree.ElementTree as E
import numpy as np
import win32com.client,pythoncom
from win32com.client import VARIANT
from PIL import Image,ImageDraw,ImageFont
T=Path(__file__).resolve().parent;projects=T.parents[1]
tree=ast.parse((T/'glue_rear.py').read_text());cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
sw=win32com.client.Dispatch('SldWorks.Application')
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def val(o,k):
    x=getattr(o,k);return x() if isinstance(x,types.MethodType) else x
def load_mesh(p):
    b=p.read_bytes();n=struct.unpack_from('<I',b,80)[0];assert len(b)==84+n*50,p
    return np.array([np.array(struct.unpack_from('<12fH',b,84+i*50)[3:12]).reshape(3,3) for i in range(n)])
def write_mesh(a,p):
    with p.open('wb') as out:
        out.write(b'Low-profile ADCU EVC - millimetres'.ljust(80,b' '));out.write(struct.pack('<I',len(a)))
        for tri in a:out.write(struct.pack('<12fH',0.,0.,0.,*tri.reshape(-1).tolist(),0))
def verify(a,p):
    edges=collections.Counter()
    for tri in a:
        v=[tuple(round(float(n),5) for n in pt) for pt in tri]
        for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
    bad=sum(v!=2 for v in edges.values());vol=float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6)
    assert not bad and vol>0,(p,bad,vol)
    assert a[:,:,2].min()>-.001,(p,'below bed')
    return {'file':p.name,'triangles':len(a),'nonmanifold_edges':bad,'volume_mm3':vol,'bounds_mm':[a.reshape(-1,3).min(axis=0).tolist(),a.reshape(-1,3).max(axis=0).tolist()]}
sheet=Image.new('RGB',(1600,1200),'#edf0f3');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(T/'fonts/Michroma-Regular.ttf'),22)
summaries=[]
for idx,name in enumerate(['Daughter','Master','Slave','EVC']):
    cfg=cases[name];R=projects/cfg[0];label=cfg[5];P=R/'Print'
    q=json.loads((R/'low-profile.json').read_text());fit=json.loads((R/'low-profile-fit.json').read_text());assert not fit['unexpected'],(name,fit['unexpected'])
    assert q['screw_shaft_mm']=={'Daughter':12,'Master':25,'Slave':20,'EVC':25}[name],(name,'stock screw conversion incomplete')
    q['standard_screws']=True
    q['screw_spec']=('M2' if name=='Daughter' else 'M3')+'x'+str(int(q['screw_shaft_mm']))
    q['screw_cutting_required']=False
    q['bounds_and_fit']='No unexpected solid interferences'
    q['limiting_clearance_mm']={'Daughter':.5,'Master':.2,'Slave':.5,'EVC':.5}[name]
    parts=[];bounds={}
    for pn in cfg[1:4]:
        path=(R/(pn+'.SLDPRT')).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),1,1,'',e,w);assert d,path
        boxes=[list(val(b,'GetBodyBox')) for b in d.GetBodies2(0,False)]
        native=np.array([min(b[i] for b in boxes)*1000 for i in range(3)]+[max(b[i+3] for b in boxes)*1000 for i in range(3)])
        bounds[pn]=native.tolist();a=load_mesh((R/(pn+'.stl')).resolve())
        if np.ptp(a[:,:,0])<1:a*=1000
        a-=a.reshape(-1,3).min(axis=0)-native[:3]
        parts.append(a)
    base,black,clear=parts
    base-=base.reshape(-1,3).min(axis=0)
    for a in [black,clear]:
        a[:,:,1]=cfg[7]*1000-a[:,:,1];a[:,:,2]=q['lid_plate_mm']-a[:,:,2]
        # Two-axis reflection preserves outward winding and common alignment.
    rows=[]
    for a,fn in [(base,'01-Base-PETG.stl'),(black,'02-Lid-black-PETG.stl'),(clear,'02-Logo-clear-PETG.stl')]:
        path=P/fn;write_mesh(a,path);rows.append(verify(a,path))
    # Same native 3MF structure as the previous working two-material lid.
    source=(projects/'Active-Dampers/Daughter/CAD/prepare_prints.py').read_text()
    fragment=source[source.index("ns='http:"):source.index('report={}')]
    fragment=fragment.replace('Daughter lid - keep black and clear aligned',label+' lid - keep black and clear aligned')
    exec(fragment,{'P':P,'black':black.tolist(),'clear':clear.tolist(),'E':E,'zipfile':zipfile})
    with zipfile.ZipFile(P/'02-Lid-black-clear-ALIGNED.3mf') as z:
        assert z.testzip() is None
        root=E.fromstring(z.read('3D/3dmodel.model'));assert root.attrib['unit']=='millimeter'
    (R/'low-profile-print-verification.json').write_text(json.dumps(rows,indent=2)+'\n')
    (R/'low-profile-native-bounds.json').write_text(json.dumps(bounds,indent=2)+'\n')
    (R/'low-profile.json').write_text(json.dumps(q,indent=2)+'\n')
    if name in ['Daughter','Slave']:
        spec=R/'spec.json';s=json.loads(spec.read_text());s['H']=q['seam_height_mm']/1000;s['T']=q['lid_plate_mm']/1000;s['overall_body_mm'][2]=q['body_height_mm']
        if name=='Daughter':s['cable_origin'][2]=.0082
        if name=='Slave':s['pcb_origin'][2]=.005
        spec.write_text(json.dumps(s,indent=2)+'\n')
    note=R/('EVC-PRINT.txt' if name=='EVC' else 'ASSEMBLY-AND-PRINT.txt')
    text=note.read_text().split('LOW PROFILE REVISION')[0]
    if name=='Daughter':
        text=text.replace('49.5 x32.025 x18.4mm','49.5 x32.025 x16.1mm').replace('55.5 x54.025 x18.4mm','55.5 x54.025 x16.1mm').replace('M2x14 socket screws','M2x12 socket screws')
    if name=='Master':
        text=text.replace('56 x56.5 x32.9mm','56 x56.5 x30.9mm').replace('four M3x28 socket screws','four M3x25 socket screws').replace('Trim M3x30 screws to 28mm if suitable 28mm screws are unavailable; deburr and check engagement before installing.','Use M3x25 lid screws and check actual engagement before installing.')
    if name=='Slave':
        text=text.replace('42.3 x42.3 x24.4mm','42.3 x42.3 x22.3mm').replace('PCB underside height is 6.5mm','PCB underside height is 5mm').replace('Four M3x25 screws and','Four M3x20 socket screws and').replace('Four M3 lid screws with 23mm shafts and','Four M3x20 socket screws and')
    text+=f'''\nLOW PROFILE REVISION - CURRENT GEOMETRY
Body height: {q['body_height_mm']:.1f}mm, previously {q['old_body_height_mm']:.1f}mm (excluding motor/harness).
Lid plate: {q['lid_plate_mm']:.1f}mm. Existing gasket footprint/groove is retained.
Lid screws: four stock {q['screw_spec']} socket-cap screws per enclosure. No screw cutting or custom screw spacers are required. This replaces earlier lid screw lengths. Confirm engagement on actual hardware before assembly.
Use updated 01-Base-PETG.stl in black PETG and 02-Lid-black-clear-ALIGNED.3mf for the AMS lid. Clear TRIAC logo and debossed rear name are retained. Keep the two lid parts aligned. Gaskets are unchanged and printed separately in TPU.
'''
    if name=='Daughter':text+='Eight tapered ear-root gussets and widened root feet keep the full M4 slot/washer travel clear. Fitted 6mm programming-header envelope retained, 0.5mm modelled clearance to clear backing. Potted cable exit and external harness lowered 2.3mm. Use M2x12 lid screws.\n'
    if name=='Master':text+='Four tapered ear-root gussets retain flat M4 washer seats. Lid is thinner with local 4mm-deep screw reinforcement. M16 gland and its local ceiling pocket remain; this sets the minimum height. Use M3x25 lid screws, with 3.2mm modelled insert engagement.\n'
    if name=='Slave':text+='The Slave mounts through its four motor-pattern columns, without external ears. Use stock M3x20 lid screws and the existing flat washers. Screw seats are 3mm deeper with 7mm local reinforcement and 2.8mm retained seat floors, preserving motor-thread engagement without taller housing or custom spacers. Actual rear-cover threading remains provisional. PCB underside is lowered to 5mm; a local programming-pin pocket retains 1mm of sealed floor, with 0.59mm pin-tail clearance and 0.765mm encoder-body clearance to the normal floor. Sealed USB wall, two potted bus exits and motor gasket remain. C21 uses a 12mm-high clearance envelope from its footprint description rather than the shorter generic STEP body, giving 0.5mm clearance to the clear backing. Confirm actual capacitor height and motor-magnet/encoder gap before assembly. The amber clearance envelope is not a printed part.\n'
    if name=='EVC':text+='Mounting-ear gussets retain flat seats for 12mm OD M4 washers and full slot travel. The USB-side ear uses one double-thickness web to keep the plug approach open. A local lid/clear-backing pocket gives 0.5mm gland-nut clearance and leaves 1mm black roof. LED guides retain their original 0.8mm LED gap. Use stock M3x25 lid screws and the existing flat washers. Seats are 2.6mm deeper with 6.6mm local reinforcement and 2.8mm retained seat floors; no screw trimming, extra spacers or taller enclosure is required.\n'
    text+='All clearances are to current CAD models/envelopes. Verify real capacitors, fitted header, gland and printed fit before installation; no strength or sealing rating is inferred from the geometry check.\n'
    note.write_text(text)
    archive=R/('EVC-Labelled-Print-files.zip' if name=='EVC' else name+'-Print-files.zip')
    if archive.exists():
        with zipfile.ZipFile(archive) as z:members={n:z.read(n) for n in z.namelist()}
        for path in P.iterdir():members['Print/'+path.name]=path.read_bytes()
        members[note.name]=note.read_bytes()
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in members.items():z.writestr(n,b)
    im=Image.open(R/'low-profile-preview.png').convert('RGB');a=np.asarray(im);ys,xs=np.where(a.max(axis=2)<150)
    im=im.crop((max(0,int(xs.min())-15),max(0,int(ys.min())-15),min(im.width,int(xs.max())+16),min(im.height,int(ys.max())+16)));im.thumbnail((740,490),Image.Resampling.LANCZOS)
    x=idx%2*800;y=idx//2*600;sheet.paste(im,(x+(800-im.width)//2,y+85+(490-im.height)//2))
    draw.text((x+22,y+12),label,font=font,fill='#24303b');draw.text((x+22,y+45),f"{q['old_body_height_mm']:.1f} -> {q['body_height_mm']:.1f} mm",font=font,fill='#3d5967')
    summaries.append(q);print(name,'print geometry verified',flush=True)
handoff=projects/'Active-Dampers/CAD/Print-Files';manifest=json.loads((handoff/'file-manifest.json').read_text())
for row in manifest:
    dest=handoff/row['file'];source=Path(row['source'])
    if '_Base_' in dest.name or '_Lid_AMS_' in dest.name:shutil.copy2(source,dest)
    row['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
    if source.is_file():assert source.read_bytes()==dest.read_bytes(),dest
(handoff/'file-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
notes=handoff/'PRINT-LIST.txt';s=notes.read_text().split('LOW PROFILE REVISION')[0]
s+='\nLOW PROFILE REVISION - UPDATED BASES AND AMS LIDS\n'
for q in summaries:s+=f"{q['name']}: {q['body_height_mm']:.1f}mm body height (was {q['old_body_height_mm']:.1f}mm); four stock {q['screw_spec']} socket-cap lid screws per enclosure.\n"
s+='No lid screws need cutting. Full-vehicle lid screw quantities: 16 M2x12, 16 M3x20, 8 M3x25. Use the existing 6mm OD M3 flat washers on Slaves and 7mm OD M3 flat washers on Master/EVC. Threaded inserts remain as specified. All print quantities and material groups above remain valid. Re-slice both base and AMS lid for the Slave and EVC because the local screw-seat geometry changed. Gaskets are unchanged. Read each current assembly note for engagement and modelled clearance limits.\n';notes.write_text(s)
(handoff/'HARDWARE.txt').write_text('''STOCK LID HARDWARE - NO SCREW CUTTING

Use metric socket-cap screws. Length is measured UNDER the head.

ADCU-D Daughter: four M2x12 per enclosure; 16 for four Daughters.
ADCU-S Slave: four M3x20 per enclosure; 16 for four Slaves.
ADCU-M Master: four M3x25 for one Master.
EVC: four M3x25 for one EVC.

TOTAL: 16 M2x12, 16 M3x20, 8 M3x25 socket-cap screws.

Slave lid washers: M3, 6mm outside diameter, existing 0.5mm modelled thickness; 16 total.
Master/EVC lid washers: M3, 7mm outside diameter, existing 0.5mm modelled thickness; 8 total.
Existing threaded inserts remain unchanged. No extra lid screw spacers are required.
The Slave's existing motor-interface gasket compression stops remain separate parts.

Use the UPDATED Slave and EVC bases and aligned AMS lid files; earlier prints had shallower screw seats.
Housing heights and gasket geometry are unchanged by this screw-length revision.
External M4 mounting screw lengths depend on the vehicle bracket/hub stack.
The NEMA17 rear-cover thread pattern/depth remains provisional; confirm on the actual motor.
''')
sheet.save(projects/'Active-Dampers/CAD/ADCU-EVC-Low-Profile.png')
(projects/'Active-Dampers/CAD/low-profile-summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
aggregate=projects/'Active-Dampers/CAD/ADCU-EVC-Print-Files.zip'
if aggregate.exists():
    with zipfile.ZipFile(aggregate) as z:members={n:z.read(n) for n in z.namelist()}
    for name,cfg in cases.items():
        r=projects/cfg[0];label=cfg[5];note=r/('EVC-PRINT.txt' if name=='EVC' else 'ASSEMBLY-AND-PRINT.txt')
        for path in (r/'Print').iterdir():members[label+'/Print/'+path.name]=path.read_bytes()
        members[label+'/'+note.name]=note.read_bytes()
    members['ALL-FOUR-PREVIEW.png']=(projects/'Active-Dampers/CAD/ADCU-EVC-Low-Profile.png').read_bytes()
    with zipfile.ZipFile(aggregate,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in members.items():z.writestr(n,b)
print('Updated unzipped material-sorted print files and current assembly notes.')
