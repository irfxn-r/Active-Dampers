from pathlib import Path
import re,uuid,math
r=Path('Active-Dampers/Daughter/CAD');src=r.parent/'imu_daughter_board/imu_daughter_board.kicad_pcb';import shutil,datetime
shutil.copy2(src,r/'Backups'/('before-real-mounts-'+datetime.datetime.now().strftime('%H%M%S')+'.kicad_pcb'))
s=src.read_text();parts=[];depth=0;quoted=False;esc=False;start=None
for i,c in enumerate(s):
 if quoted:
  if esc:esc=False
  elif c=='\\':esc=True
  elif c=='"':quoted=False
 elif c=='"':quoted=True
 elif c=='(':
  depth+=1
  if depth==2:start=i
 elif c==')':
  if depth==2:parts.append((start,i+1,s[start:i+1]))
  depth-=1
for a,b,t in reversed(parts):
 if (t.startswith('(gr_') and '(layer "Edge.Cuts")' in t) or (t.startswith('(zone') and 'corner' in t):s=s[:a]+s[b:]
def uid():return str(uuid.uuid4())
add=[]
for a,b in [((213.3,55.475),(246.2,55.475)),((249,58.275),(249,73.7)),((246.2,76.5),(213.3,76.5)),((210.5,73.7),(210.5,58.275))]:add.append(f'(gr_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))')
for x,y,a,m,b in [(210.5,55.475,(210.5,58.275),(207.7,55.475),(213.3,55.475)),(249,55.475,(246.2,55.475),(249,52.675),(249,58.275)),(249,76.5,(249,73.7),(251.8,76.5),(246.2,76.5)),(210.5,76.5,(213.3,76.5),(210.5,79.3),(210.5,73.7))]:
 add.append(f'(gr_arc (start {a[0]} {a[1]}) (mid {m[0]} {m[1]}) (end {b[0]} {b[1]}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))')
 n=len([t for t in add if t.startswith('(footprint')])+1
 fp=Path('C:/Program Files/KiCad/10.0/share/kicad/footprints/MountingHole.pretty/MountingHole_2.2mm_M2_Pad_TopBottom.kicad_mod').read_text()
 fp=fp.replace('(footprint "MountingHole_', '(footprint "MountingHole:MountingHole_',1)
 fp=re.sub(r'\(version \d+\)|\(generator "[^"]*"\)','',fp)
 fp=fp.replace('(layer "F.Cu")',f'(layer "F.Cu") (uuid "{uid()}") (at {x} {y})',1).replace('"REF**"',f'"H{n}"')
 fp=fp.replace('(at 0 -3.15 0)','(at 0 -3.15 0) (hide yes)').replace('(zone_connect 2)','(zone_connect 2) (net "GND")')
 add.append(fp)
pos=s.rfind(')');s=s[:pos]+'\n'+'\n'.join(add)+'\n'+s[pos:];(src).write_text(s);print('Review copy generated without changing working board')
