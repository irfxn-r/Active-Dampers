import pcbnew,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
b=pcbnew.LoadBoard(str(R.parent/'imu_daughter_board/imu_daughter_board.kicad_pcb'))
def fingerprint(b):
 return hashlib.sha256(repr(sorted([(t.GetClass(),str(t.GetNetname()),t.GetLayer(),t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y,(t.GetWidth(pcbnew.F_Cu) if isinstance(t,pcbnew.PCB_VIA) else t.GetWidth())) for t in b.GetTracks()])).encode()).hexdigest()

assert fingerprint(b)==json.loads((R/'mount-notch-change.json').read_text())['track_fingerprint']
print('Routing unchanged; four corner arcs:',sum(g.GetLayer()==pcbnew.Edge_Cuts and g.GetShape()==pcbnew.SHAPE_T_ARC for g in b.GetDrawings()))
