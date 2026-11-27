from pathlib import Path
import pcbnew,shutil,datetime,math,json
R=Path(__file__).resolve().parent;P=R.parent/'imu_daughter_board/imu_daughter_board.kicad_pcb';backup=R/'Backups'/('before-four-M2-notches-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.kicad_pcb');shutil.copy2(P,backup);b=pcbnew.LoadBoard(str(P))
def v(x,y):return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
xl=210.5;xr=249.;yt=55.475;yb=76.5;r=1.1;egs=[g for g in b.GetDrawings() if g.GetLayer()==pcbnew.Edge_Cuts];assert len(egs)==6
for g in egs:
 if g.GetShape()!=pcbnew.SHAPE_T_SEGMENT:continue
 s=g.GetStart();e=g.GetEnd()
 if s==v(xr,yt):g.SetStart(v(xr,yt+r))
 if e==v(xr,yt):g.SetEnd(v(xr-r,yt))
 if s==v(xl,yb):g.SetStart(v(xl,yb-r))
 if e==v(xl,yb):g.SetEnd(v(xl+r,yb))
for start,mid,end in [((xr-r,yt),(xr-r/math.sqrt(2),yt+r/math.sqrt(2)),(xr,yt+r)),((xl,yb-r),(xl+r/math.sqrt(2),yb-r/math.sqrt(2)),(xl+r,yb))]:
 a=pcbnew.PCB_SHAPE(b);a.SetShape(pcbnew.SHAPE_T_ARC);a.SetLayer(pcbnew.Edge_Cuts);a.SetWidth(pcbnew.FromMM(.05));a.SetArcGeometry(v(*start),v(*mid),v(*end));b.Add(a)
for x,y,cr in [(xr,yt,2.1),(xl,yb,1.8)]:
 z=pcbnew.ZONE(b);z.SetIsRuleArea(True);z.SetZoneName('M2 corner seat - plastic retaining plate - copper keepout');ls=pcbnew.LSET();ls.AddLayer(pcbnew.F_Cu);ls.AddLayer(pcbnew.B_Cu);z.SetLayerSet(ls);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False);o=z.Outline();o.NewOutline()
 for k in range(64):o.Append(pcbnew.FromMM(x+cr*math.cos(k*math.pi/32)),pcbnew.FromMM(y+cr*math.sin(k*math.pi/32)))
 b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(P),b)
p=R/'mount-notch-change.json';d=json.loads(p.read_text());d['notches']=[{'center_mm':[x,y],'radius_mm':r} for x,y in [(xl,yt),(xr,yt),(xr,yb),(xl,yb)]];d['additional_backup']=str(backup);d['note']='Four corner M2 notches; plastic retaining plate isolates screw heads. SW1-adjacent corner keepout radius1.8mm to preserve its GND pad; other corners2.1mm.';p.write_text(json.dumps(d,indent=2));print('Saved four R1.1mm corner mounting notches')
