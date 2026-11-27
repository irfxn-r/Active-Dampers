from pathlib import Path
import win32com.client,pythoncom
from win32com.client import VARIANT
r=Path(__file__).resolve().parent;sw=win32com.client.Dispatch('SldWorks.Application');sw.Visible=True;e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);d=sw.OpenDoc6(str(r/'AD-Master-Complete.SLDASM'),2,1,'',e,w);assert d,e.value;d.Visible=True;sw.ActivateDoc3(d.GetTitle,False,0,e);d.ShowNamedView2('*Isometric',7);d.ViewZoomtofit2();print('Opened final Master assembly:',len(d.GetComponents(True)),'components',flush=True)
