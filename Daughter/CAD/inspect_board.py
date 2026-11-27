import pcbnew,json
from pathlib import Path
r=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter');b=pcbnew.LoadBoard(str(r/'imu_daughter_board/imu_daughter_board.kicad_pcb'));bb=b.GetBoardEdgesBoundingBox();out={'outline_mm':[pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight())],'thickness_mm':pcbnew.ToMM(b.GetDesignSettings().GetBoardThickness()),'footprints':[]}
for f in b.GetFootprints():
 p=f.GetPosition();out['footprints'].append({'ref':f.GetReference(),'value':f.GetValue(),'footprint':str(f.GetFPID().GetLibItemName()),'xy':[pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)],'rotation':f.GetOrientationDegrees(),'side':f.GetLayerName(),'pads':[{'pin':p.GetNumber(),'xy':[pcbnew.ToMM(p.GetPosition().x),pcbnew.ToMM(p.GetPosition().y)],'net':p.GetNetname(),'drill':[pcbnew.ToMM(p.GetDrillSize().x),pcbnew.ToMM(p.GetDrillSize().y)]} for p in f.Pads()],'models':[m.m_Filename for m in f.Models()]})
(r/'CAD/board-inspection.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='footprints'}));print(json.dumps([f for f in out['footprints'] if f['ref'].startswith(('J','H','SW','U'))],indent=2))
