import pcbnew,json
from pathlib import Path
r=Path(__file__).resolve().parent;b=pcbnew.LoadBoard(str(r.parent/'imu_daughter_board/imu_daughter_board.kicad_pcb'))
for x,y in [(249,55.475),(210.5,76.5)]:
 c=pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y));circle=pcbnew.SHAPE_CIRCLE(c,pcbnew.FromMM(2.1));hits=[]
 for p in [p for f in b.GetFootprints() for p in f.Pads()]+list(b.GetTracks()):
  if not p.IsOnLayer(pcbnew.F_Cu) and not p.IsOnLayer(pcbnew.B_Cu):continue
  try:shape=p.GetEffectiveShape(pcbnew.F_Cu) if isinstance(p,pcbnew.PAD) else p.GetEffectiveShape();hit=shape.Collide(circle,0)
  except Exception as e:print(type(e).__name__,str(e)[:150]);break
  if hit:hits.append((p.GetClass(),str(p.GetNetname())))
 print((x,y),'2.1mm seat copper hits',hits)
print('Edges',[(g.GetShapeStr(),pcbnew.ToMM(g.GetStart().x),pcbnew.ToMM(g.GetStart().y),pcbnew.ToMM(g.GetEnd().x),pcbnew.ToMM(g.GetEnd().y)) for g in b.GetDrawings() if g.GetLayer()==pcbnew.Edge_Cuts])

