from pathlib import Path
import subprocess,sys
T=Path(__file__).resolve().parent
for name in ['Daughter','Master','Slave','EVC']:
 print('CASE',name,flush=True);subprocess.run([sys.executable,str(T/'glue_rear.py'),name],check=True)
subprocess.run([sys.executable,str(T/'capture_rear_bounds.py')],check=True)
for name in ['Daughter','Master','Slave','EVC']:
 subprocess.run([sys.executable,str(T/'package_glue.py'),name],check=True)
