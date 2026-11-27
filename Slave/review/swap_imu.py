from pathlib import Path
import re,json,csv,sqlite3,zipfile,datetime,uuid
root=Path('Slave');review=root/'review';ns={};exec((review/'correct_values.py').read_text(encoding='utf8').split('mapping={}')[0],ns)
blocks,props,prop=ns['blocks'],ns['props'],ns['prop']
mpn='LSM6DSVQTR';code='C17496470';libid='Slave_Devices:'+mpn;ds='https://www.st.com/resource/en/datasheet/lsm6dsv.pdf';desc='LSM6DSV 6-axis IMU, I2C/SPI/I3C, 1.71V to 3.6V; auxiliary interface unused in this design'
paths=[root/'Active-Damper-Slave.kicad_sch',root/'Active-Damper-Slave.kicad_pcb',root/'jlcpcb/project.db',root/'jlcpcb/production_files/BOM-Active-Damper-Slave.csv',root/'sym-lib-table',root/'Slave_Devices.kicad_sym']
orig={p:p.read_bytes() for p in paths if p.exists()}
with zipfile.ZipFile(review/('before-imu-swap-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p,b in orig.items():z.writestr(str(p.relative_to(root)),b)
s=orig[paths[0]].decode('utf8').replace('\r\n','\n')
cached=next((a,z,b) for a,z,b in blocks(s,'symbol') if b.startswith('(symbol "Sensor_Motion:LSM6DSL"'))
a,z,symbol=cached
# Keep all connected pin positions unchanged; expose the two newly functional, unused auxiliary pins.
pin_edits=[]
for pa,pz,b in blocks(symbol,'pin'):
 n=re.search(r'\(number "(10|11)"',b)
 if n:
  name,typ=('OCS_Aux','input') if n[1]=='10' else ('SDO_Aux','output')
  b=b.replace('(pin no_connect line','(pin '+typ+' line',1).replace('(name "NC"','(name "'+name+'"',1).replace('(at 12.7 ','(at 15.24 ',1).replace('(length 3.81)','(length 2.54)',1)
  b=re.sub(r'\s*\(hide yes\)','',b,count=1);pin_edits.append((pa,pz,b))
assert len(pin_edits)==2
for pa,pz,b in reversed(pin_edits):symbol=symbol[:pa]+b+symbol[pz:]
symbol=symbol.replace('Sensor_Motion:LSM6DSL',libid).replace('LSM6DSL_','LSM6DSVQTR_');symbol=prop(symbol,'Value',mpn);symbol=prop(symbol,'Datasheet',ds);symbol=prop(symbol,'Description',desc)
s=s[:a]+symbol+s[z:]
# Update U7 instance fields and library binding.
instances=[]
for a,z,b in blocks(s,'symbol'):
 if '(lib_id ' in b and props(b).get('Reference')=='U7':
  assert props(b)['LCSC']=='C126672'
  b=b.replace('(lib_id "Sensor_Motion:LSM6DSL")','(lib_id "'+libid+'")',1)
  for k,v in [('Value',mpn),('LCSC',code),('Manufacturer_Part_Number',mpn),('Datasheet',ds),('Description',desc)]:b=prop(b,k,v)
  assert '(at 90.17 176.53 0)' in b
  instances.append((a,z,b))
assert len(instances)==1
for a,z,b in reversed(instances):s=s[:a]+b+s[z:]
# Explicit no-connect flags on unused auxiliary pins, as allowed by the LSM6DSV mode-1 connection table.
for y in [181.61,179.07]:
 assert not re.search(r'\(no_connect\s+\(at 105\.41 '+str(y),s)
 s=s[:-s[::-1].index(')')-1] if False else s
 i=s.rfind(')');s=s[:i]+'\t(no_connect (at 105.41 '+str(y)+') (uuid "'+str(uuid.uuid4())+'"))\n'+s[i:]
assert paths[0].read_bytes()==orig[paths[0]]
paths[0].write_text(s,encoding='utf8',newline='\n')
# Add a project-local, accurate symbol so a later library update cannot restore LSM6DSL pin names.
libsymbol=symbol.replace('(symbol "'+libid+'"','(symbol "'+mpn+'"',1)
paths[5].write_text('(kicad_symbol_lib (version 20251024) (generator "kicad_symbol_editor") (generator_version "10.0")\n'+libsymbol+'\n)\n',encoding='utf8')
assert not paths[4].exists(),'Project symbol table appeared; refusing overwrite'
paths[4].write_text('(sym_lib_table\n  (version 7)\n  (lib (name "Slave_Devices") (type "KiCad") (uri "${KIPRJMOD}/Slave_Devices.kicad_sym") (options "") (descr "Slave IMU symbol"))\n)\n',encoding='utf8')
s=orig[paths[1]].decode('utf8').replace('\r\n','\n');edits=[]
for a,z,b in blocks(s,'footprint'):
 if props(b).get('Reference')=='U7':
  for k,v in [('Value',mpn),('LCSC',code),('Manufacturer_Part_Number',mpn),('Datasheet',ds),('Description',desc)]:b=prop(b,k,v)
  pad_edits=[]
  for pa,pz,pad in blocks(b,'pad'):
   n=re.match(r'\(pad "(10|11)"',pad)
   if n:
    name,typ=('OCS_Aux','input') if n[1]=='10' else ('SDO_Aux','output')
    pad=pad.replace('(pinfunction "NC_'+n[1]+'")','(pinfunction "'+name+'")').replace('(pintype "no_connect")','(pintype "'+typ+'")')
    pad=pad.replace('unconnected-(U7-NC-Pad'+n[1]+')','unconnected-(U7-'+name+'-Pad'+n[1]+')');pad_edits.append((pa,pz,pad))
  for pa,pz,pad in reversed(pad_edits):b=b[:pa]+pad+b[pz:]
  edits.append((a,z,b))
assert len(edits)==1
for a,z,b in reversed(edits):s=s[:a]+b+s[z:]
assert paths[1].read_bytes()==orig[paths[1]];paths[1].write_text(s,encoding='utf8',newline='\n')
part=json.loads((review/'lsm6dsvqtr-current.json').read_text(encoding='utf8'));db=sqlite3.connect(paths[2]);db.execute('update part_info set value=?,lcsc=?,stock=? where reference="U7"',(mpn,code,part['stockCount']));db.commit()
groups={}
for value,ref,fp,c in db.execute('select value,reference,footprint,lcsc from part_info where exclude_from_bom=0 order by value,lcsc,reference'):groups.setdefault((value,fp,c),[]).append(ref)
with paths[3].open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','LCSC','Quantity'])
 for (value,fp,c),refs in groups.items():w.writerow([value,','.join(refs),fp,c,len(refs)])
assert db.execute('pragma integrity_check').fetchone()[0]=='ok';db.close()
print('Updated U7, auxiliary pin names/no-connect flags, project symbol, PCB metadata, plugin DB and BOM. Existing footprint, pad positions and routes retained.')
