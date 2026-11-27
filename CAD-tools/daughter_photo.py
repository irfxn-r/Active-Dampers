from pathlib import Path
import win32com.client,pythoncom
from win32com.client import VARIANT
R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter/CAD/Potted-v2');sw=win32com.client.DispatchEx('SldWorks.Application');sw.Visible=True;e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=VARIANT(pythoncom.VT_DISPATCH,None);d=sw.OpenDoc6(str(R/'Daughter-Complete.SLDASM'),2,1,'',e,w);assert d;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);d.ShowNamedView2('*Isometric',7);d.ViewZoomtofit2();assert d.Extension.SaveAs(str(R/'assembly-photo.png'),0,1,null,e,w);print('Saved assembly photograph',flush=True)
for c in d.GetComponents(False):
 if 'imu_daughter_board_PCB' in c.Name2:print('BOARD BOUNDS',c.GetBox(False,False),flush=True)
