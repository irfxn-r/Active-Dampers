from pathlib import Path
import subprocess,sys
r=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Daughter/CAD/Potted-v2');tools=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/CAD-tools')
for args in [[str(tools/'add_clear_identifier.py'),str(r),'black','ADCU-D','24.75','4.7','2.4','ADD2-Lid'],[str(tools/'add_clear_identifier.py'),str(r),'clear','ADCU-D','24.75','4.7','2.4','ADD2-Clear'],[str(tools/'assemble_compact.py'),'Daughter'],[str(tools/'package_prints.py'),'Daughter']]:
 print('RUN',args[0],flush=True);subprocess.run([sys.executable]+args,check=True)
