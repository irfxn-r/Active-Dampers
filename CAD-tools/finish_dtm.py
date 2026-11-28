from pathlib import Path
import sys,subprocess
T=Path(__file__).resolve().parent
for n in ['Daughter','Master','Slave','EVC']:
 print('CASE',n,flush=True);subprocess.run([sys.executable,str(T/'update_dtm_assemblies.py'),n],check=True)
