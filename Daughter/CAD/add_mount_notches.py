from pathlib import Path
import pcbnew,shutil,datetime,math,json,hashlib
R=Path(__file__).resolve().parent;P=R.parent/'imu_daughter_board/imu_daughter_board.kicad_pcb';backup=R/'Backups'/('before-M2-notches-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.kicad_pcb');backup.parent.mkdir(exist_ok=True);shutil.copy2(P,backup)
b=pcbnew.LoadBoard(str(P))
def vec(x,y):return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def fingerprint(b):
 return hashlib.sha256(repr(sorted([(t.GetClass(),str(t.GetNetname()),t.GetLayer(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,(t.GetWidth(pcbnew.F_Cu) if isinstance(t,pcbnew.PCB_VIA) else t.GetWidth())) for t in b.GetTracks()])).encode()).hexdigest()
before=fingerprint(b);r=1.1;xl=210.5;yt=55.475;xr=249.;yb=76.5
edges=[g for g in b.GetDrawings() if g.GetLayer()==pcbnew.Edge_Cuts];assert len(edges)==4 and all(g.GetShape()==pcbnew.SHAPE_T_SEGMENT for g in edges),'Outline changed; stop'
for g in edges:
 s=g.GetStart();e=g.GetEnd()
 if s==vec(xl,yt):g.SetStart(vec(xl+r,yt))
 if e==vec(xl,yt):g.SetEnd(vec(xl,yt+r))
 if s==vec(xr,yb):g.SetStart(vec(xr-r,yb))
 if e==vec(xr,yb):g.SetEnd(vec(xr,yb-r))
for start,mid,end in [((xl+r,yt),(xl+r/math.sqrt(2),yt+r/math.sqrt(2)),(xl,yt+r)),((xr,yb-r),(xr-r/math.sqrt(2),yb-r/math.sqrt(2)),(xr-r,yb))]:
 a=pcbnew.PCB_SHAPE(b);a.SetShape(pcbnew.SHAPE_T_ARC);a.SetLayer(pcbnew.Edge_Cuts);a.SetWidth(pcbnew.FromMM(.05));a.SetArcGeometry(vec(*start),vec(*mid),vec(*end));b.Add(a)
for x,y in [(xl,yt),(xr,yb)]:
 z=pcbnew.ZONE(b);z.SetIsRuleArea(True);z.SetZoneName('M2 corner screw seat - 2.1mm copper keepout');layers=pcbnew.LSET();layers.AddLayer(pcbnew.F_Cu);layers.AddLayer(pcbnew.B_Cu);z.SetLayerSet(layers);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False);o=z.Outline();o.NewOutline()
 for k in range(64):o.Append(pcbnew.FromMM(x+2.1*math.cos(2*math.pi*k/64)),pcbnew.FromMM(y+2.1*math.sin(2*math.pi*k/64)))
 b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());assert fingerprint(b)==before;pcbnew.SaveBoard(str(P),b);again=pcbnew.LoadBoard(str(P));assert fingerprint(again)==before
(R/'mount-notch-change.json').write_text(json.dumps({'backup':str(backup),'notches':[{'center_mm':[xl,yt],'radius_mm':r},{'center_mm':[xr,yb],'radius_mm':r}],'copper_keepout_radius_mm':2.1,'routing_unchanged':True,'track_fingerprint':before},indent=2));print('Added two R1.1mm corner notches with R2.1mm copper keepouts; routing unchanged; backup',backup)


