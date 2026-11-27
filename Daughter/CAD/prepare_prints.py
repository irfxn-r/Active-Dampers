from pathlib import Path
import struct,re,json,zipfile,xml.etree.ElementTree as E
R=Path(__file__).resolve().parent;P=R/'Print';P.mkdir(exist_ok=True)
def mesh(p):
 data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0] if len(data)>84 else 0
 if len(data)==84+50*n:return [[tuple(struct.unpack_from('<12fH',data,84+50*i)[3+j*3:6+j*3]) for j in range(3)] for i in range(n)]
 a=[tuple(map(float,m)) for m in re.findall(rb'vertex\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)',data)];return [a[i:i+3] for i in range(0,len(a),3)]
def convert(name,dst,width,flip=False):
 ts=mesh(R/(name+'.stl'));xs=[v[0] for t in ts for v in t];scale=1000. if max(xs)-min(xs)<1. else 1.;z0=min(v[2]*scale for t in ts for v in t);z1=max(v[2]*scale for t in ts for v in t)
 out=[[[v[0]*scale,37.4-v[1]*scale if flip else v[1]*scale,z1-v[2]*scale if flip else v[2]*scale-z0] for v in t] for t in ts]
 with open(P/(dst+'.stl'),'wb') as f:
  f.write(b'AD Daughter - millimetres - print orientation'.ljust(80,b' '));f.write(struct.pack('<I',len(out)))
  for t in out:f.write(struct.pack('<12fH',0.,0.,0.,*sum(t,[]),0))
 return out
base=convert('AD-Daughter-base-v3','01-Base-PETG',75.)
black=convert('AD-Daughter-lid-black-v3','02-Lid-black-PETG',54.,True)
clear=convert('AD-Daughter-logo-clear-v3','02-Logo-clear-PETG',22.4,True)
gasket=convert('AD-Daughter-gasket-PRINT','03-Gasket-TPU',52.4)
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';model=E.Element('model',{'unit':'millimeter','xml:lang':'en-US','xmlns':ns});res=E.SubElement(model,'resources');mat=E.SubElement(res,'basematerials',{'id':'10'});E.SubElement(mat,'base',{'name':'Black PETG','displaycolor':'#242424FF'});E.SubElement(mat,'base',{'name':'Clear PETG','displaycolor':'#FFFFFF70'})
for ident,name,ts in [(1,'Black PETG lid',black),(2,'Clear PETG logo',clear)]:
 ob=E.SubElement(res,'object',{'id':str(ident),'name':name,'type':'model','pid':'10','pindex':str(ident-1)});me=E.SubElement(ob,'mesh');vs=E.SubElement(me,'vertices');fs=E.SubElement(me,'triangles');lookup={}
 for t in ts:
  ids=[]
  for v in t:
   key=tuple(round(x,6) for x in v)
   if key not in lookup:lookup[key]=len(lookup);E.SubElement(vs,'vertex',dict(zip(['x','y','z'],map(str,key))))
   ids.append(lookup[key])
  E.SubElement(fs,'triangle',dict(zip(['v1','v2','v3'],map(str,ids))))
ob=E.SubElement(res,'object',{'id':'3','name':'Daughter lid - keep black and clear aligned','type':'model'});co=E.SubElement(ob,'components')
for i in [1,2]:E.SubElement(co,'component',{'objectid':str(i)})
E.SubElement(E.SubElement(model,'build'),'item',{'objectid':'3'})
with zipfile.ZipFile(P/'02-Lid-black-clear-ALIGNED.3mf','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>');z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>');z.writestr('3D/3dmodel.model',E.tostring(model,encoding='utf-8',xml_declaration=True))
report={}
for name,ts in [('base',base),('black lid',black),('clear logo',clear),('TPU gasket',gasket)]:
 pts=[p for t in ts for p in t];report[name]={'triangles':len(ts),'bounds_mm':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)]}
(R/'print-mesh-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
