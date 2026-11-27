import pcbnew
from pathlib import Path
p=Path('Active-Dampers/Daughter/imu_daughter_board/imu_daughter_board.kicad_pcb').resolve();b=pcbnew.LoadBoard(str(p));pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(str(p),b);print('Refilled review board')
