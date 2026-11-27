from pathlib import Path
import subprocess,sys
T=Path(__file__).resolve().parent;R=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD')
for args in [[str(T/'add_clear_identifier.py'),str(R/'Gasket-v6'),'black','EVC','30.9','4.7','2.4','TRIAC-v6-grooved-lid'],[str(T/'add_clear_identifier.py'),str(R/'Square-v4'),'clear','EVC','30.9','4.7','2.4','TRIAC-square-clear'],[str(T/'finish_evc_outputs.py')]]:subprocess.run([sys.executable]+args,check=True)
