from pathlib import Path
import sys,json,struct,collections,zipfile,xml.etree.ElementTree as E,numpy as np,subprocess,shutil
TOOLS=Path(__file__).resolve().parent;projects=TOOLS.parents[1];NAME=sys.argv[1]
folders={'Daughter':'Active-Dampers/Daughter/CAD/Potted-v2','Master':'Active-Dampers/Master/CAD/Compact-v2','Slave':'Active-Dampers/Slave/CAD/Motor-v1','EVC':'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6'};R=projects/folders[NAME];P=R/'Print'
if NAME=='Daughter':subprocess.run([sys.executable,str(TOOLS/'check_daughter_glue.py')],check=True)
if NAME!='EVC':
 subprocess.run([sys.executable,str(TOOLS/'capture_bounds.py'),NAME],check=True);subprocess.run([sys.executable,str(TOOLS/'package_prints.py'),NAME],check=True)
else:
 helper=projects/'Active-Dampers/Daughter/CAD/prepare_prints.py';src=helper.read_text().replace("R=Path(__file__).resolve().parent;P=R/'Print'","R=OUT;P=R/'Print'").replace('37.4-v[1]*scale','61.8-v[1]*scale').replace('AD-Daughter-base-v3','EVC-base-source').replace('AD-Daughter-lid-black-v3','TRIAC-v6-grooved-lid').replace('AD-Daughter-logo-clear-v3','EVC-clear-source').replace('AD-Daughter-gasket-PRINT','TRIAC-v6-TPU-gasket-PRINT').replace('Daughter lid','EVC lid')
 shutil.copy2(R.parent/'Compact-v5/TRIAC-v5-base.stl',R/'EVC-base-source.stl');shutil.copy2(R.parent/'Square-v4/TRIAC-square-clear.stl',R/'EVC-clear-source.stl');exec(src,{'__file__':str(helper),'OUT':R})
q=json.loads((R/'rear-identifier.json').read_text());nb=json.loads((R/'rear-native-bounds.json').read_text());bn=next(k for k in nb if k!=q['insert_part']);ip=q['insert_part']
def mesh(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,80)[0];return np.array([[struct.unpack_from('<12fH',b,84+50*i)[3+j*3:6+j*3] for j in range(3)] for i in range(n)],dtype=float)
def source(n):
 a=mesh((R/(n+'.stl')).resolve());scale=1000 if np.ptp(a[:,:,0])<1 else 1;a*=scale;delta=a.reshape(-1,3).min(axis=0)-np.array(nb[n][:3]);return a-delta
base=source(bn);clear=source(ip);base-=base.reshape(-1,3).min(axis=0);clear-=clear.reshape(-1,3).min(axis=0)

def write(ts,path):
 with path.open('wb') as f:
  f.write(b'Glue fit rear lettering - millimetres'.ljust(80,b' '));f.write(struct.pack('<I',len(ts)))
  for t in ts:f.write(struct.pack('<12fH',0.,0.,0.,*t.reshape(-1).tolist(),0))
write(base,P/'01-Base-PETG.stl');write(clear,P/'04-Rear-name-CLEAR-PETG-GLUE.stl')
for n in ['01-Base-black-clear-ALIGNED.3mf','01-Rear-name-clear-PETG.stl']:
 p=P/n
 if p.exists():p.unlink()
rows=[]
for p in P.glob('*.stl'):
 a=mesh(p);edges=collections.Counter()
 for t in a:
  v=[tuple(round(float(z),5) for z in pt) for pt in t]
  for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
 bad=sum(n!=2 for n in edges.values());vol=float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6);assert vol>0 and bad==0,(p,bad,vol);rows.append({'file':p.name,'nonmanifold_edges':bad,'volume_mm3':vol})
(R/'rear-print-verification.json').write_text(json.dumps(rows,indent=2));assert not json.loads((R/'rear-michroma-fit.json').read_text())['unexpected']
notes=R/('EVC-PRINT.txt' if NAME=='EVC' else 'ASSEMBLY-AND-PRINT.txt');s=notes.read_text();s=s.split('CURRENT LETTERING REVISION')[0];s+='''\nCURRENT LETTERING REVISION - SEPARATE GLUED REAR NAME
LID: use 02-Lid-black-clear-ALIGNED.3mf as one AMS object. Assign black PETG and clear PETG, retaining the two parts' alignment. Print top face on the bed as supplied.
BASE: print 01-Base-PETG.stl in black PETG only, floor on the bed.
REAR NAME: print 04-Rear-name-CLEAR-PETG-GLUE.stl in clear PETG only. Flat retaining flange on the bed; letters point up. This is a separate physical part, not an AMS base print. Do not combine it with the black base in the slicer.
Fit the insert from inside the case before installing the PCB. Michroma lettering is flush with the outside wall. Letter clearance is 0.12mm per side; the retaining flange has 0.2mm clearance per edge in its pocket. A 0.2mm adhesive bed sits between the 0.6mm clear flange and the 0.8mm-deep internal recess. Small stencil bridges retain black centres of closed letters; the clear insert has matching reliefs.
Dry-fit and deburr gently. Hold the letter faces flush against a flat, release-covered surface while bonding. Apply a thin continuous bead of a PETG-compatible adhesive around the retaining flange, keeping adhesive off the visible lettering; close the perimeter and letter gaps if weather sealing is required. Allow full cure before fitting electronics. The printed fit and adhesive seal must be checked physically; this is not an IP-rated enclosure.
''';notes.write_text(s)
with zipfile.ZipFile(R/('EVC-Labelled-Print-files.zip' if NAME=='EVC' else NAME+'-Print-files.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p in P.iterdir():z.write(p,'Print/'+p.name)
 z.write(notes,notes.name);z.write(TOOLS/'fonts/OFL.txt','Michroma-font-license.txt')
print(NAME,'GLUE PRINT PACKAGE VERIFIED',len(rows),flush=True)
