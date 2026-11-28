"""Run with KiCad's Python. Read only; no board or schematic changes."""
from pathlib import Path
import hashlib,json
import pcbnew
ROOT=Path(__file__).resolve().parents[2]
EXPECTED={
 'Slave':('Slave/Active-Damper-Slave.kicad_pcb',{
    'U1':{'3':'/DIR_ENC','16':'/STDBY_DRV','17':'/DIR','19':'/STEP','20':'/INDEX',
          '21':'/DIAG','22':'/~{EN}_DRV','26':'Net-(JP1-B)','27':'Net-(JP5-B)',
          '28':'Net-(JP6-B)','29':'/STBY_1','30':'/~{PD}{slash}UART',
          '42':'/SCL','43':'/SDA','45':'/RXD_1','46':'/TXD_1'},
    'U5':{'2':'/~{EN}_DRV','13':'GND','14':'/~{PD}{slash}UART','18':'GND','19':'/DIR','20':'/STDBY_DRV'},
    'IC2':{'5':'Net-(IC2-PGO)','6':'/SDA','7':'/SCL','8':'/DIR_ENC'},
    'IC3':{'1':'/TXD_1','4':'/RXD_1','5':'+3.3V','8':'/STBY_1'},
    'U7':{'1':'GND','4':'/INT1','9':'/INT2','13':'/SCL','14':'/SDA'},
    'J4':{'1':'/CANH_1','2':'/CANL_1','3':'GND','4':'+12V'},
    'J5':{'1':'/CANH_1','2':'/CANL_1','3':'GND','4':'+12V'},
 }),
 'Daughter':('Daughter/imu_daughter_board/imu_daughter_board.kicad_pcb',{
    'U1':{'13':'Net-(JP4-B)','14':'Net-(JP3-B)','15':'Net-(JP2-B)','30':'/SHDNVIO',
          '31':'/STB','32':'/RXD','33':'/TXD','40':'/INT1','41':'/INT2','42':'/SCL','43':'/SDA'},
    'IC1':{'1':'/TXD','4':'/RXD','5':'/SHDNVIO','8':'/STB'},
    'U2':{'4':'/INT1','9':'/INT2','13':'/SCL','14':'/SDA'},
    'J1':{'1':'VIN','2':'/CANP','3':'/CANN','4':'GND'},
 })}
report={}; errors=[]
for name,(relative,expected) in EXPECTED.items():
    path=ROOT/relative; board=pcbnew.LoadBoard(str(path)); parts={}
    for f in board.GetFootprints():
        parts[f.GetReference()]={'value':f.GetValue(),'footprint':f.GetFPID().GetUniStringLibId(),
                                  'pads':{p.GetNumber():p.GetNetname() for p in f.Pads() if p.GetNumber()}}
    for ref,pads in expected.items():
        for pad,net in pads.items():
            actual=parts.get(ref,{}).get('pads',{}).get(pad)
            if actual!=net: errors.append(f'{name} {ref}.{pad}: expected {net}, found {actual}')
    report[name]={'pcb':relative,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                  'parts':{r:p for r,p in parts.items() if r in expected or r.lower().startswith(('x','ye'))}}
report['errors']=errors
out=ROOT/'Firmware/hardware-audit.json'; out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'report':str(out),'errors':errors},indent=2))
raise SystemExit(bool(errors))
