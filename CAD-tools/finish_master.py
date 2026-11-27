from pathlib import Path
import subprocess,sys
T=Path(__file__).resolve().parent;R=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Master/CAD/Compact-v2')
for args in [[str(R/'build_small.py')],[str(T/'add_clear_identifier.py'),str(R),'black','ADCU-M','28','52','4.4','AD-Master-Small-lid-black'],[str(T/'add_clear_identifier.py'),str(R),'clear','ADCU-M','28','52','4.4','AD-Master-Small-logo-clear'],[str(R/'assemble_small.py')],[str(T/'capture_bounds.py'),'Master'],[str(T/'package_prints.py'),'Master']]:
 print('RUN',args[0],flush=True);subprocess.run([sys.executable]+args,check=True)
