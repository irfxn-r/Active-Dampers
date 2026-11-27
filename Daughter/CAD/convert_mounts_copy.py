from pathlib import Path
import pcbnew,math,shutil,datetime
r=Path(__file__).resolve().parent;p=r/'Mounting-review.kicad_pcb';shutil.copy2(p,r/'Backups'/('before-plated-mounts-'+datetime.datetime.now().strftime('%H%M%S')+'.kicad_pcb'));b=pcbnew.LoadBoard(str(p))
def v(x,y):return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
print('loaded',flush=True)
for existing in list(b.GetFootprints()):
 if existing.GetValue()=='M2 plated GND mount':b.Remove(existing)
for g in list(b.GetDrawings()):
 if g.GetLayer()==pcbnew.Edge_Cuts:b.Remove(g)
print('edges removed',flush=True)
for z in list(b.Zones()):
 if 'corner' in z.GetZoneName():
  z.SetDoNotAllowZoneFills(False);z.SetDoNotAllowTracks(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowVias(False);z.SetZoneName('Grounded mounting pad area')
print("zones removed",flush=True)
xl=210.5;xr=249.;yt=55.475;yb=76.5;rr=2.6
points=[((xl+rr,yt),(xr-rr,yt)),((xr,yt+rr),(xr,yb-rr)),((xr-rr,yb),(xl+rr,yb)),((xl,yb-rr),(xl,yt+rr))]
for a,c in points:
 g=pcbnew.PCB_SHAPE(b);g.SetShape(pcbnew.SHAPE_T_SEGMENT);g.SetLayer(pcbnew.Edge_Cuts);g.SetStart(v(*a));g.SetEnd(v(*c));g.SetWidth(pcbnew.FromMM(.05));b.Add(g)
for x,y,a,c,m in [(xl,yt,(xl,yt+rr),(xl+rr,yt),(xl-rr,yt)),(xr,yt,(xr-rr,yt),(xr,yt+rr),(xr,yt-rr)),(xr,yb,(xr,yb-rr),(xr-rr,yb),(xr+rr,yb)),(xl,yb,(xl+rr,yb),(xl,yb-rr),(xl,yb+rr))]:
 g=pcbnew.PCB_SHAPE(b);g.SetShape(pcbnew.SHAPE_T_ARC);g.SetLayer(pcbnew.Edge_Cuts);g.SetArcGeometry(v(*a),v(*m),v(*c));g.SetWidth(pcbnew.FromMM(.05));b.Add(g)
 print('arc added',flush=True)
 f=pcbnew.FOOTPRINT(b);f.SetReference('H'+str(len([q for q in b.GetFootprints() if q.GetReference().startswith('H')])+1));f.SetValue('M2 plated GND mount');f.SetFPID(pcbnew.LIB_ID('Exhaust_custom','M2_GND_Corner_4mm'));b.Add(f);f.SetPosition(v(x,y));pad=pcbnew.PAD(f);pad.SetNumber('1');pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH);pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE);pad.SetSize(v(4.,4.));pad.SetDrillSize(v(2.2,2.2));pad.SetLayerSet(pcbnew.PAD.PTHMask());pad.SetPosition(v(x,y));pad.SetNet(b.FindNet('GND'));f.Add(pad)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(p),b);print('Four plated M2 GND mounts and outward corner lobes saved')
