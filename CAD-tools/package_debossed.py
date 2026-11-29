"""Refresh the existing material-sorted handoff after all four native edits."""
from pathlib import Path
import ast,json,hashlib,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
T=Path(__file__).resolve().parent; projects=T.parents[1]
tree=ast.parse((T/'glue_rear.py').read_text())
cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
handoff=projects/'Active-Dampers/CAD/Print-Files'
rows=json.loads((handoff/'file-manifest.json').read_text())
removed=[]; updated=[]
for row in rows:
    dest=handoff/row['file']
    if 'Rear-name' in row['file']:
        if dest.exists():
            backup=projects/'Active-Dampers/CAD/Before-debossed-names';backup.mkdir(exist_ok=True)
            shutil.copy2(dest,backup/dest.name);dest.unlink()
        removed.append(row);continue
    source=Path(row['source'])
    if '_Base_' in dest.name:
        shutil.copy2(source,dest)
    expected=hashlib.sha256(source.read_bytes()).hexdigest() if source.is_file() else row['sha256']
    assert hashlib.sha256(dest.read_bytes()).hexdigest()==expected,dest
    row['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest();updated.append(row)
(handoff/'file-manifest.json').write_text(json.dumps(updated,indent=2)+'\n')
p=handoff/'PRINT-LIST.txt';s=p.read_text();start=s.index('TRANSLUCENT ONLY');end=s.index('TPU GASKETS',start)
s=s[:start]+'''SIDE / REAR NAMES
ADCU-M, ADCU-D, ADCU-S and EVC names are now integral debosses in the black bases.
No separate translucent name inserts or glue are needed. Names are recessed 0.6mm;
the 2.4mm wall retains 1.8mm beneath the lettering. Michroma strokes are widened
0.15mm per side, and no stencil bridges/through-wall letter gaps remain.
Use the updated Black only base STL files. Clear lid TRIAC logos remain unchanged.

'''+s[end:];p.write_text(s)
# Keep existing archives internally consistent, although the delivery remains unzipped.
sheet=Image.new('RGB',(1600,1200),'#eef0f3');draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype(str(T/'fonts/Michroma-Regular.ttf'),22)
for index,name in enumerate(['Daughter','Master','Slave','EVC']):
    cfg=cases[name];r=projects/cfg[0];label=cfg[5]
    report=json.loads((r/'rear-deboss-verification.json').read_text())
    assert report['solid_bodies']==1 and report['nonmanifold_edges']==0
    old=r/'rear-identifier.json';backup=r/'Before-debossed-names'
    if old.exists() and not (backup/old.name).exists():shutil.copy2(old,backup/old.name)
    current=dict(report,side=cfg[9],assembly_method='Integral deboss in black base; no insert')
    old.write_text(json.dumps(current,indent=2)+'\n')
    archive=r/('EVC-Labelled-Print-files.zip' if name=='EVC' else name+'-Print-files.zip')
    note=r/('EVC-PRINT.txt' if name=='EVC' else 'ASSEMBLY-AND-PRINT.txt')
    if name=='Slave':
        text=note.read_text()
        text+='\nThe Slave USB exterior remains a continuous sealed wall. Motor-wire passages, potted cable exits and the existing motor/lid gaskets are retained. Firmware and recovery instructions are in Slave/Firmware/README.md.\n'
        note.write_text(text)
    if archive.exists():
        # Update the existing members, preserving current unrelated lid/gasket files.
        with zipfile.ZipFile(archive) as z: members={n:z.read(n) for n in z.namelist() if 'Rear-name' not in n and 'Rear-name' not in n.lower()}
        members['Print/01-Base-PETG.stl']=(r/'Print/01-Base-PETG.stl').read_bytes()
        members[note.name]=note.read_bytes()
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for n,b in members.items():z.writestr(n,b)
    im=Image.open(r/'rear-debossed.png').convert('RGB')
    import numpy as np
    a=np.asarray(im);ys,xs=np.where(a.max(axis=2)<150)
    im=im.crop((max(0,int(xs.min())-20),max(0,int(ys.min())-20),min(im.width,int(xs.max())+21),min(im.height,int(ys.max())+21)))
    im.thumbnail((740,510),Image.Resampling.LANCZOS)
    x=(index%2)*800;y=(index//2)*600
    sheet.paste(im,(x+(800-im.width)//2,y+60+(510-im.height)//2));draw.text((x+25,y+20),label,font=font,fill='#242c35')
sheet.save(projects/'Active-Dampers/CAD/ADCU-EVC-Debossed-Names.png')
aggregate=projects/'Active-Dampers/CAD/ADCU-EVC-Print-Files.zip'
if aggregate.exists():
    with zipfile.ZipFile(aggregate) as z:members={n:z.read(n) for n in z.namelist() if 'Rear-name' not in n}
    for name,cfg in cases.items():
        r=projects/cfg[0];label=cfg[5];note=r/('EVC-PRINT.txt' if name=='EVC' else 'ASSEMBLY-AND-PRINT.txt')
        members[label+'/Print/01-Base-PETG.stl']=(r/'Print/01-Base-PETG.stl').read_bytes();members[label+'/'+note.name]=note.read_bytes()
    members['START-HERE.txt']=b'Current bases use integral debossed rear names. No clear rear insert is required. Lids retain AMS black/clear TRIAC logos. Use the unzipped CAD/Print-Files handoff; quantities and material groups are in PRINT-LIST.txt.\n'
    with zipfile.ZipFile(aggregate,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in members.items():z.writestr(n,b)
print('Updated',len(updated),'material-sorted files; removed',len(removed),'obsolete rear name inserts.')
