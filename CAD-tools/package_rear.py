from pathlib import Path
import sys,json,struct,collections,zipfile,xml.etree.ElementTree as E,numpy as np,subprocess,shutil
TOOLS=Path(__file__).resolve().parent;projects=TOOLS.parents[1];NAME=sys.argv[1]
folders={'Daughter':'Active-Dampers/Daughter/CAD/Potted-v2','Master':'Active-Dampers/Master/CAD/Compact-v2','Slave':'Active-Dampers/Slave/CAD/Motor-v1','EVC':'Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6'};R=projects/folders[NAME];P=R/'Print'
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
base=source(bn);clear=source(ip);tr=q['transform'];matrix=np.array(tr[:9]).reshape(3,3);clear=clear@matrix+np.array(tr[9:12])*1000;shift=base.reshape(-1,3).min(axis=0);base-=shift;clear-=shift
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';model=E.Element('model',{'unit':'millimeter','xml:lang':'en-US','xmlns':ns});res=E.SubElement(model,'resources');mat=E.SubElement(res,'basematerials',{'id':'10'});E.SubElement(mat,'base',{'name':'Black PETG','displaycolor':'#242424FF'});E.SubElement(mat,'base',{'name':'Clear PETG','displaycolor':'#FFFFFF70'})
for ident,name,ts in [(1,'Black PETG base',base),(2,'Clear Michroma rear identifier',clear)]:
 ob=E.SubElement(res,'object',{'id':str(ident),'name':name,'type':'model','pid':'10','pindex':str(ident-1)});me=E.SubElement(ob,'mesh');vs=E.SubElement(me,'vertices');fs=E.SubElement(me,'triangles');lookup={}
 for t in ts:
  ids=[]
  for v in t:
   key=tuple(round(float(x),6) for x in v)
   if key not in lookup:lookup[key]=len(lookup);E.SubElement(vs,'vertex',dict(zip(['x','y','z'],map(str,key))))
   ids.append(lookup[key])
  E.SubElement(fs,'triangle',dict(zip(['v1','v2','v3'],map(str,ids))))
ob=E.SubElement(res,'object',{'id':'3','name':NAME+' base - keep black and clear aligned','type':'model'});co=E.SubElement(ob,'components')
for i in [1,2]:E.SubElement(co,'component',{'objectid':str(i)})
E.SubElement(E.SubElement(model,'build'),'item',{'objectid':'3'})
with zipfile.ZipFile(P/'01-Base-black-clear-ALIGNED.3mf','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>');z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>');z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
def write(ts,path):
 with path.open('wb') as f:
  f.write(b'Michroma rear lettering - millimetres'.ljust(80,b' '));f.write(struct.pack('<I',len(ts)))
  for t in ts:f.write(struct.pack('<12fH',0.,0.,0.,*t.reshape(-1).tolist(),0))
write(base,P/'01-Base-PETG.stl');write(clear,P/'01-Rear-name-clear-PETG.stl')
rows=[]
for p in P.glob('*.stl'):
 a=mesh(p);edges=collections.Counter()
 for t in a:
  v=[tuple(round(float(z),5) for z in pt) for pt in t]
  for x,y in zip(v,v[1:]+v[:1]):edges[tuple(sorted([x,y]))]+=1
 bad=sum(n!=2 for n in edges.values());vol=float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6);assert vol>0 and bad==0,(p,bad,vol);rows.append({'file':p.name,'nonmanifold_edges':bad,'volume_mm3':vol})
(R/'rear-print-verification.json').write_text(json.dumps(rows,indent=2));assert not json.loads((R/'rear-michroma-fit.json').read_text())['unexpected']
notes=R/('EVC-PRINT.txt' if NAME=='EVC' else 'ASSEMBLY-AND-PRINT.txt');s=notes.read_text();s+='\nCURRENT LETTERING REVISION: Large Michroma '+q['label']+' on the rear wall opposite the cable exit. Small lid identifier removed; TRIAC lid branding retained. Base: slice 01-Base-black-clear-ALIGNED.3mf as one object with black and clear PETG assigned. The clear backing sits within the 2.4mm wall. Lid: use its existing aligned black/clear 3MF. Both colour parts must retain their common coordinates. Separate STL files are supplied for reference.\n';notes.write_text(s)
with zipfile.ZipFile(R/('EVC-Labelled-Print-files.zip' if NAME=='EVC' else NAME+'-Print-files.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p in P.iterdir():z.write(p,'Print/'+p.name)
 z.write(notes,notes.name);z.write(TOOLS/'fonts/OFL.txt','Michroma-font-license.txt')
print(NAME,'REAR PRINT PACKAGE VERIFIED',len(rows),flush=True)
