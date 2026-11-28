from pathlib import Path
import zipfile,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'Active-Dampers/CAD';TOOLS=ROOT/'Active-Dampers/CAD-tools'
cases=[('ADCU-D','Active-Dampers/Daughter/CAD/Potted-v2','Daughter-Print-files.zip','Daughter-Final.SLDASM'),('ADCU-M','Active-Dampers/Master/CAD/Compact-v2','Master-Print-files.zip','AD-Master-Small-Complete.SLDASM'),('ADCU-S','Active-Dampers/Slave/CAD/Motor-v1','Slave-Print-files.zip','Slave-Final-v2.SLDASM'),('EVC','Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Gasket-v6','EVC-Labelled-Print-files.zip','EVC-Final.SLDASM')]
sheet=Image.new('RGB',(1800,1450),'#eef0f3');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(TOOLS/'fonts/Michroma-Regular.ttf'),25)
for i,(label,folder,pkg,asm) in enumerate(cases):
 r=ROOT/folder;assert not json.loads((r/'dtm-fit-verification.json').read_text())['unexpected'];im=Image.open(r/'dtm-assembly.png').convert('RGB');a=np.asarray(im);ys,xs=np.where(a.max(axis=2)<175);im=im.crop((max(0,int(xs.min())-25),max(0,int(ys.min())-25),min(im.width,int(xs.max())+26),min(im.height,int(ys.max())+26)));im.thumbnail((850,620),Image.Resampling.LANCZOS);sheet.paste(im,((i%2)*900+(900-im.width)//2,(i//2)*720+75+(620-im.height)//2));draw.text(((i%2)*900+35,(i//2)*720+24),label,font=font,fill='#242c35')
 note=r/('EVC-PRINT.txt' if label=='EVC' else 'ASSEMBLY-AND-PRINT.txt');s=note.read_text()
 if label=='ADCU-S':
  s=s.split('SEALED USB REVISION')[0];s+='\nSEALED USB REVISION\nThe outside USB opening has been removed. A continuous 2.4mm printed wall covers the internal connector. USB is accessible only with the lid removed. The lid, gasket, motor seal, potted cable exits and glued nameplate are retained. Normal installed updates are planned over private CAN using a custom resident bootloader, initially installed and recoverable via SWD. CAN bootloader firmware is not yet implemented or hardware-tested. See Slave/Firmware/README.md. Validate actual sealing; no IP rating is claimed.\n';note.write_text(s)
 with zipfile.ZipFile(r/pkg,'w',zipfile.ZIP_DEFLATED) as z:
  for p in (r/'Print').iterdir():z.write(p,'Print/'+p.name)
  z.write(note,note.name);z.write(r/'dtm-assembly.png','Previews/DTM-assembly.png');z.write(TOOLS/'fonts/OFL.txt','Michroma-font-license.txt')
photo=OUT/'ADCU-EVC-DTM-Assemblies.png';sheet.save(photo)
with zipfile.ZipFile(OUT/'ADCU-EVC-Print-Files.zip','w',zipfile.ZIP_DEFLATED) as z:
 for label,folder,pkg,asm in cases:
  r=ROOT/folder
  with zipfile.ZipFile(r/pkg) as q:
   assert q.testzip() is None
   for n in q.namelist():z.writestr(label+'/'+n,q.read(n))
 z.write(photo,'ALL-FOUR-PREVIEW.png');z.writestr('START-HERE.txt','CURRENT PRINT FILES\n\nLids: AMS black + clear PETG, use aligned lid 3MF. Bases: black PETG. Rear Michroma names: separate clear PETG inserts glued from inside. Gaskets: TPU. Read each folder notes for glue allowances and hardware.\n\nSlave USB access is now closed by a continuous wall; use the updated Slave base. CAN firmware updating is planned, not implemented.\n\nPurchased reference connector housings, cables and hardware are not printed. Slice for your actual X1C and filaments.\n')
print('Refreshed print bundle, including sealed Slave base')
