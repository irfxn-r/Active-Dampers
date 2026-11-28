# Legacy entry point: external USB access has been retired.
from pathlib import Path
import subprocess,sys
subprocess.run([sys.executable,str(Path(__file__).with_name('seal_slave_usb.py'))],check=True)
