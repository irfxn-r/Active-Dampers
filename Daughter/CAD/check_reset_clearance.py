import pcbnew
from pathlib import Path
b=pcbnew.LoadBoard(str(Path('Active-Dampers/Daughter/imu_daughter_board/imu_daughter_board.kicad_pcb').resolve()))
for r in [1.1,1.6,1.8,2.1]:
 c=pcbnew.SHAPE_CIRCLE(pcbnew.VECTOR2I(pcbnew.FromMM(210.5),pcbnew.FromMM(76.5)),pcbnew.FromMM(r));print(r,[(f.GetReference(),p.GetNumber(),p.GetNetname()) for f in b.GetFootprints() for p in f.Pads() if p.GetEffectiveShape(pcbnew.F_Cu).Collide(c,0)])
