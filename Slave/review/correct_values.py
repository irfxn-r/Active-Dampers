import re,json,sqlite3,zipfile,csv,collections,hashlib
from pathlib import Path
root=Path('Slave'); review=root/'review'; data=json.loads((review/'jlc-current.json').read_text(encoding='utf8'))
def blocks(s,kind):
 pat=re.compile(r'\('+kind+r'(?=\s)'); pos=0
 while m:=pat.search(s,pos):
  start=m.start(); i=start; level=0; quote=False; esc=False
  while i<len(s):
   ch=s[i]
   if quote:
    if esc: esc=False
    elif ch=='\\': esc=True
    elif ch=='"': quote=False
   elif ch=='"': quote=True
   elif ch=='(': level+=1
   elif ch==')':
    level-=1
    if level==0: break
   i+=1
  yield start,i+1,s[start:i+1]; pos=i+1

def props(b):return dict(re.findall(r'\(property\s+"([^"]+)"\s+"([^"\n]*)"',b))
def prop(b,key,value,add=False,pcb=False):
 value=value.replace('\\','\\\\').replace('"','\\"')
 pattern=r'(\(property\s+"'+re.escape(key)+r'"\s+")[^"\n]*(")'
 if re.search(pattern,b): return re.sub(pattern,lambda m:m[1]+value+m[2],b,count=1)
 if add:
  new='\n\t\t(property "'+key+'" "'+value+'" (at 0 0 0) '+ ('(layer "F.Fab") ' if pcb else '')+'(effects (font (size 1 1)) (hide yes)))'
  i=b.index('\n\t\t(property "Reference"')
  return b[:i]+new+b[i:]
 return b
mapping={}
def assign(refs,code):
 for ref in refs.split(): mapping[ref]=code
assign('R1 R2 R58','C25744');assign('R10 R12','C25741');assign('R56 R57','C25900')
assign('R4 R5','C840607');assign('R6 R7','C23186');assign('R11','C22843')
assign('R8','C23242');assign('R9','C23352');assign('R52 R55','C23090')
assign('C1 C26 C39 C40','C1525');assign('C2 C29','C1555');assign('C10 C28','C15525')
assign('C20 C24 C25 C27','C52923');assign('C22','C21122');assign('C30 C41 C23 C32 C33 C34 C35','C14663')
assign('C31','C12530');assign('C42','C59461');assign('C59 C60','C1546')
assign('IC1','C41707191');assign('IC2','C79815');assign('IC3','C22445415');assign('U7','C126672')
assign('U1','C8734');assign('U5','C2150710');assign('D2','C8598');assign('D5','C64886')
assign('J6','C165948');assign('SW1','C720477');assign('ye1','C115962')
values={'R8':'75k','R9':'24k','R52':'60.4','R55':'60.4','C30':'100nF',**dict.fromkeys('C23 C32 C33 C34 C35'.split(),'100nF')}
paths=[root/'Active-Damper-Slave.kicad_sch',root/'input.kicad_sch',root/'Active-Damper-Slave.kicad_pcb',root/'jlcpcb/project.db',root/'jlcpcb/production_files/BOM-Active-Damper-Slave.csv']
backup=review/'before-value-corrections.zip'
assert not backup.exists(),'Backup already exists; refusing to rerun.'
with zipfile.ZipFile(backup,'w',zipfile.ZIP_DEFLATED) as z:
 for p in paths: z.write(p,str(p.relative_to(root)))
changes=[]
for p in paths[:3]:
 original=p.read_text(encoding='utf8');s=original;pcb=p.suffix=='.kicad_pcb';edits=[]
 for a,z,b in blocks(s,'footprint' if pcb else 'symbol'):
  pr=props(b);ref=pr.get('Reference')
  if ref not in mapping or (not pcb and '(lib_id ' not in b):continue
  old=b;code=mapping[ref];d=data[code]
  assert not d.get('error') and d['stockCount']>0,(ref,code)
  b=prop(b,'Value',values.get(ref,pr['Value']))
  b=prop(b,'LCSC',code,add=True,pcb=pcb)
  # Correct conflicting manufacturer identifiers; add an MPN for newly mapped ICs too.
  b=prop(b,'Manufacturer_Part_Number',d['componentModelEn'],add=True,pcb=pcb)
  for key,val in [('Part',d['componentModelEn']),('Manufacturer',d['componentBrandEn']),('Manufacturer_Name',d['componentBrandEn'])]: b=prop(b,key,val)
  if b!=old:
   changes.append({'file':p.name,'reference':ref,'old_value':pr['Value'],'value':values.get(ref,pr['Value']),'old_lcsc':pr.get('LCSC',''),'lcsc':code,'mpn':d['componentModelEn']})
   edits.append((a,z,b))
 for a,z,b in reversed(edits):s=s[:a]+b+s[z:]
 # Preserve original newline convention.
 with p.open('w',encoding='utf8',newline='\n') as f:f.write(s)
# Synchronize plugin data to the actual board, retaining every existing exclusion.
s=paths[2].read_text(encoding='utf8');db=sqlite3.connect(paths[3]);board={}
for a,z,b in blocks(s,'footprint'):
 pr=props(b);ref=pr.get('Reference');board[ref]=pr
 if ref not in mapping:continue
 fp=re.match(r'\(footprint\s+"([^"]+)"',b)[1].split(':')[-1]
 db.execute('UPDATE part_info SET value=?,footprint=?,lcsc=?,stock=? WHERE reference=?',(pr['Value'],fp,mapping[ref],data[mapping[ref]]['stockCount'],ref))
 if db.execute('SELECT changes()').fetchone()[0]==0:
  db.execute('INSERT INTO part_info VALUES (?,?,?,?,?,0,0)',(ref,pr['Value'],fp,mapping[ref],data[mapping[ref]]['stockCount']))
db.commit()
rows=db.execute('SELECT value,reference,footprint,lcsc FROM part_info WHERE exclude_from_bom=0 ORDER BY value,lcsc,reference').fetchall()
groups={}
for value,ref,fp,code in rows:groups.setdefault((value,fp,code),[]).append(ref)
with paths[4].open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','LCSC','Quantity'])
 for (value,fp,code),refs in groups.items():w.writerow([value,','.join(refs),fp,code,len(refs)])
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
for ref,code in mapping.items():
 assert board[ref]['LCSC']==code
 assert db.execute('select value,lcsc from part_info where reference=?',(ref,)).fetchone()==(board[ref]['Value'],code)
db.close()
(review/'changes.json').write_text(json.dumps(changes,indent=2),encoding='utf8')
print('Updated',len(mapping),'mapped references; schematic/PCB changes:',len(changes))
print('Unique Basic parts:',len({c for c in mapping.values() if data[c]['componentLibraryType']=='base'}))
print('Unique Extended parts:',len({c for c in mapping.values() if data[c]['componentLibraryType']=='expand'}))
