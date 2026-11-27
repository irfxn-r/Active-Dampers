from pathlib import Path
import subprocess,sys
T=Path(__file__).resolve().parent
for args in [[str(T/'relieve_slave_usb.py')],[str(T/'capture_bounds.py'),'Slave'],[str(T/'package_prints.py'),'Slave'],[str(T/'finish_master.py')],[str(T/'finish_evc.py')]]:
 print('NEXT',args,flush=True);subprocess.run([sys.executable]+args,check=True)
