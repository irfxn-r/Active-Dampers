from pathlib import Path
import sys,json,zipfile,collections,struct,re,numpy as np
NAME=sys.argv[1];BASE=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers');R=BASE/NAME/'CAD'/({'Daughter':'Potted-v2','Slave':'Motor-v1','Master':'Compact-v2'}[NAME]);q=json.loads((R/'spec.json').read_text()) if NAME!='Master' else {'W':.056,'D':.0565,'H':.0285,'T':.0044,'prefix':'AD-Master-Small-'}
P=q['prefix'];helper=BASE/'Daughter/CAD/prepare_prints.py';src=helper.read_text();src=src.replace("R=Path(__file__).resolve().parent;P=R/'Print'","R=OUT;P=R/'Print'")
src=src.replace('37.4-v[1]*scale',str(q['D']*1000)+'-v[1]*scale').replace('AD-Daughter-base-v3',P+('base' if NAME=='Master' else 'Base')).replace('AD-Daughter-lid-black-v3',P+('lid-black' if NAME=='Master' else 'Lid')).replace('AD-Daughter-logo-clear-v3',P+('logo-clear' if NAME=='Master' else 'Clear')).replace('AD-Daughter-gasket-PRINT',P+('gasket-PRINT' if NAME=='Master' else 'Gasket-PRINT'))
src=src.replace(' out=[[[v[0]*scale,', " nb=json.loads((R/'native-bounds.json').read_text()).get(name) if (R/'native-bounds.json').exists() else None;dx=(min(xs)*scale-nb[0]) if flip and nb else 0.;dy=(min(v[1]*scale for t in ts for v in t)-nb[1]) if flip and nb else 0.\n out=[[[v[0]*scale-dx,")
src=src.replace(str(q['D']*1000)+'-v[1]*scale if flip',str(q['D']*1000)+'-(v[1]*scale-dy) if flip')
exec(src,{'__file__':str(helper),'OUT':R})
ns={};exec(src[:src.index('base=convert')],{'__file__':str(helper),'OUT':R},ns)
# The generated print meshes are checked for closed edges and positive solid volume.
def mesh(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,80)[0];return [[tuple(struct.unpack_from('<12fH',b,84+50*i)[3+j*3:6+j*3]) for j in range(3)] for i in range(n)]
rows=[]
if NAME=='Slave':
 # Standalone motor-interface gasket: free 1mm TPU geometry, print flat.
 ts=mesh(R/(P+'Motor-seal-PRINT.stl'));b=R/'Print/04-Motor-interface-gasket-TPU.stl';shutil=None;b.write_bytes((R/(P+'Motor-seal-PRINT.stl')).read_bytes());(R/'Print/05-Motor-compression-spacer-PRINT-4.stl').write_bytes((R/(P+'Motor-Spacer.stl')).read_bytes())
for p in (R/'Print').glob('*.stl'):
 ts=mesh(p);edges=collections.Counter()
 for t in ts:
  vs=[tuple(round(z,5) for z in v) for v in t]
  for a,b in zip(vs,vs[1:]+vs[:1]):edges[tuple(sorted([a,b]))]+=1
 a=np.array(ts);vol=float(np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6);row={'file':p.name,'nonmanifold_edges':sum(n!=2 for n in edges.values()),'volume_mm3':vol};rows.append(row);assert vol>0 and not row['nonmanifold_edges'],row
(R/'print-solids-verification.json').write_text(json.dumps(rows,indent=2))
notes=f'''{NAME.upper()} ENCLOSURE - CURRENT REVISION

Full native assembly and portable STEP are in this folder. For Slave use Slave-Final-v2.SLDASM / Slave-Final-v2.STEP. Use the files in Print/ for slicing. Base and lid: black PETG for the prototype; TRIAC insert: clear PETG; gaskets: separate TPU. No G-code or printer presets are supplied. All print geometry is in millimetres. The two lid colours are aligned in one multipart 3MF; assign each material in Bambu Studio without moving the parts. Standard soft TPU uses the external spool rather than the ordinary AMS.

The lid gasket has a 1.2mm wide x0.8mm deep groove and free cross-section 0.8mm wide x1mm high, for 20 percent nominal squeeze against hard stops. Gaskets, printed surfaces and purchased hardware require a physical fit check. These are prototype mechanical designs, without an ingress protection or vibration rating.
'''
if NAME=='Daughter':notes+='''
Body 49.5 x32.025 x18.4mm, plus a short 6mm potting stub. Four M2 mounting holes in the actual PCB, with grounded plated pads and outward corner lobes. Install four provisional M2 inserts (3.2mm OD x3mm long; 2.8mm printed pilot). Four M2x14 socket screws fasten the lid and retain the 1.6mm PCB. The reset-switch corner spacer is relieved on its inward quarter so it clears SW1. No floating edge clamps remain. Four reinforced 6mm-thick hub tabs have 4.5 x8mm M4 slots. Slot centres are X12/37.5mm and Y-5/37.025mm, with adjustment along X. Overall plastic envelope with tabs and potting stub is 55.5 x54.025 x18.4mm. The M4x12 screws are mounting references; choose length for the actual hub/bracket. Use either mounting pair or all four. Solder the four cable leads before lowering the PCB onto its posts. J1: 1 VIN, 2 CANP, 3 CANN, 4 GND. The 9mm potting cavity surrounds a nominal 6.4mm cable. Cable diameter and resin bonding need checking. The missing programming-header, C16 and inductor source models must be checked against real component heights; the enclosure is intended to allow a 6mm header height. The printed potting cup and cured-resin reference are separate from the cable jacket. Do not print the cable or potting reference parts. Route and immobilise conductors before pouring resin. The board's new mounting courtyards overlap nearby component courtyards, and SW1 silk clips the pad; see the PCB DRC report. No new copper clearance or unrouted-net errors were introduced by the mounting pads.
'''
if NAME=='Master':notes+='''
Body 56 x56.5 x32.9mm versus the prior 61.8 x61.8 x36.4mm. The Master keeps its provisional M16 gland, locknut and seal, with a nominal 9.4mm cable. The lowered PCB and a local lid pocket accommodate the gland nut. Confirm the purchased gland fits, including its seal where it approaches the lid seam. Fasteners: four M3x28 socket screws and M3 washers, plus four provisional 4.6mm OD x4mm inserts. Trim M3x30 screws to 28mm if suitable 28mm screws are unavailable; deburr and check engagement before installing. Two M4 mounting holes take 9mm OD steel washers. The USB footprint is HRO while its supplied 3D model is GCT; physically check USB fit. Three status LEDs feed the clear collector; the target gap is 0.8mm. J2 is eight solder leads, not a fitted JST housing: GND, IGN, VIN, CANH_2, CANL_2, CANH_1, CANL_1, GND.
'''
if NAME=='Slave':notes+='''
Body 42.3 x42.3 x24.4mm, matching the NEMA17 reference face, with two short potted CAN/power exits: one incoming and one outgoing to the daughter. The PCB's dogbone outline is retained; its reduced perimeter leaves room for the TPU gasket inside the motor footprint. PCB underside height is 6.5mm, leaving clearance for the programming-header tails. The second TPU gasket sits between the enclosure and motor reference, at 0.8mm compressed thickness, with four 0.8mm compression-stop spacers at the mounting holes. The seal is inset to stay on the chamfered motor face. Use 0.8mm metal shims if available, or print four of the supplied spacer rings; verify the real stack before tightening. Four M3x25 screws and 6mm OD M3 washers use the 31mm mounting pattern. Motor rear-cover thread availability/depth is PROVISIONAL: the standard 31mm NEMA17 pattern does not guarantee rear-cover threaded holes on your motor. The NEMA17 part is a 42.3 x42.3 x40mm envelope with a 5mm shaft on the opposite face, silver end covers and a black lamination body, not manufacturer CAD. Rear motor wire passages and tapped mounting holes are assumed for fit illustration. Confirm the actual motor's internals before drilling or selecting screw engagement. All four AOUT1/AOUT2/BOUT1/BOUT2 wires run downward through the base into the motor reference; they do not exit through the external potted cable cups. The incoming and daughter-output cables retain the J4/J5 wiring: CANH_1, CANL_1, GND, +12V. Do not confuse these cables with the four coil leads. Do not print motor, wire, cable, screw or cured-potting reference parts. Seal the motor-wire passages when potting; verify the real motor cover and gasket contact surface.
'''
(R/'ASSEMBLY-AND-PRINT.txt').write_text(notes)
if (R/'fit-verification.json').exists():
 fit=json.loads((R/'fit-verification.json').read_text());assert not fit['unexpected'],fit['unexpected']
with zipfile.ZipFile(R/(NAME+'-Print-files.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for p in (R/'Print').iterdir():z.write(p,'Print/'+p.name)
 z.write(R/'ASSEMBLY-AND-PRINT.txt','ASSEMBLY-AND-PRINT.txt')
print(NAME,'PRINT PACKAGE VERIFIED',flush=True)
