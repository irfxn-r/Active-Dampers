from pathlib import Path
import subprocess,sys
r=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/Slave/CAD/Motor-v1');tools=Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/CAD-tools')
for args in [[str(tools/'add_clear_identifier.py'),str(r),'black','ADCU-S','21.15','5','4.4','ADS1-Lid'],[str(tools/'add_clear_identifier.py'),str(r),'clear','ADCU-S','21.15','5','4.4','ADS1-Clear'],[str(tools/'assemble_compact.py'),'Slave'],[str(tools/'capture_bounds.py'),'Slave'],[str(tools/'package_prints.py'),'Slave']]:
 print('RUN',args[0],flush=True);subprocess.run([sys.executable]+args,check=True)
