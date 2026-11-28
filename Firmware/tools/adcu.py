"""ADCU bench service tool. Requires python-can for real CAN adapters.
No hardware is accessed by importing this module.
"""
import argparse
import json
import struct
import time
import zlib
from pathlib import Path

STATES = ['uncalibrated','needs reference','idle','moving','seeking zero',
          'seeking maximum','checking zero','range learned; click count needed','fault']

def load_update(path, target):
    path=Path(path)
    blob=path.read_bytes()
    manifest=json.loads((path.parent/'manifest.json').read_text())
    meta=manifest['targets'][target]
    if manifest['protocol']!=1 or len(blob)!=meta['length'] or zlib.crc32(blob)!=meta['crc32']:
        raise ValueError('Image length/CRC/manifest mismatch')
    if not 256<=len(blob)<=55296 or len(blob)%2:
        raise ValueError('Invalid application size')
    sp,pc=struct.unpack_from('<II',blob)
    if not 0x20000008<=sp<=0x20005000 or sp%8 or not pc&1 or not 0x08002000<=(pc&~1)<0x08002000+len(blob):
        raise ValueError('Invalid application vectors')
    return blob,meta

class Device:
    def __init__(self,bus,node):
        if not 0<=node<=15: raise ValueError('Node must be 0..15')
        self.bus,self.node,self.sequence=bus,node,0
    def send(self,ident,payload):
        import can
        self.bus.send(can.Message(arbitration_id=ident,is_extended_id=False,data=payload),timeout=0.2)
    def receive(self,ident,timeout=1):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            f=self.bus.recv(max(0,end-time.monotonic()))
            if f is not None and not f.is_extended_id and not f.is_remote_frame and not f.is_error_frame and f.arbitration_id==ident:
                return bytes(f.data)
        raise TimeoutError(f'No reply from node {self.node} on CAN {ident:03x}')
    def command(self,op,args=b''):
        self.sequence=(self.sequence+1)&255
        payload=bytes([op,self.sequence])+args.ljust(6,b'\0')
        if len(payload)!=8: raise ValueError('Command too long')
        for attempt in range(3):
            self.send(0x600+self.node,payload)
            try:
                end=time.monotonic()+1
                while time.monotonic()<end:
                    r=self.receive(0x620+self.node,end-time.monotonic())
                    if len(r)==8 and r[0]==op and r[1]==self.sequence:
                        if r[2]: raise RuntimeError(f'Command rejected: {r[2]}, state {r[3]}')
                        return r
            except TimeoutError:
                if attempt==2: raise
    def status(self):
        # Periodic status packets avoid a request/response race with the command ACK.
        # Discard stale queued telemetry, particularly after a manual teach pause.
        for _ in range(4096):
            if self.bus.recv(0) is None: break
        s=self.receive(0x400+self.node)
        r=self.receive(0x420+self.node)
        if len(s)!=8 or len(r)!=8 or s[0]!=1: raise ValueError('Unknown status protocol')
        span,pos=struct.unpack('<ii',r)
        return dict(board=s[1],state=s[2],state_name=STATES[s[2]] if s[2]<len(STATES) else 'unknown',error=s[3],
                    clicks=s[4],target=s[5],referenced=bool(s[6]&1),
                    driver_ready=bool(s[6]&2),imu_ok=bool(s[6]&4),span=span,position=pos)
    def wait_motion(self,expected,timeout=185):
        end=time.monotonic()+timeout; last=None
        while time.monotonic()<end:
            self.command(1)
            s=self.status()
            if s['state_name']!=last:
                print(json.dumps(s)); last=s['state_name']
            if s['state']==8: raise RuntimeError(f'Controller fault {s["error"]}')
            if s['state'] in expected: return s
            time.sleep(0.15)
        self.command(2); raise TimeoutError('Motion timeout; motor stopped')
    def boot_exchange(self,payload,timeout=1,expected_sequence=None):
        for attempt in range(3):
            self.send(0x700+self.node,payload)
            try:
                end=time.monotonic()+timeout
                while time.monotonic()<end:
                    r=self.receive(0x710+self.node,end-time.monotonic())
                    if len(r)!=8 or r[0]!=payload[0]: continue
                    seq=struct.unpack_from('<H',r,2)[0]
                    if expected_sequence is not None and seq!=expected_sequence: continue
                    if r[1]: raise RuntimeError(f'Bootloader error {r[1]}, opcode {r[0]}, sequence {seq}')
                    return r
            except TimeoutError:
                if attempt==2: raise
    def update(self,path,target,recovery=False):
        blob,meta=load_update(path,target)
        if (self.node<8)!=(target=='slave'): raise ValueError('Target does not match node type')
        if not recovery:
            self.command(0x7f,b'BOOT'); time.sleep(0.25)
        self.boot_exchange(bytes([0,0,0,0,0,0,0,0]))
        self.boot_exchange(bytes([1,meta['board'],1,0])+struct.pack('<I',len(blob)))
        # Erase may take several seconds. This stage is intentionally not retried:
        # if its ACK is lost, restart the whole update using --recovery.
        payload=bytes([2,0,0,0])+struct.pack('<I',meta['crc32'])
        self.send(0x700+self.node,payload)
        r=self.receive(0x710+self.node,10)
        if len(r)!=8 or r[:2]!=bytes([2,0]): raise RuntimeError('Erase failed; retry with --recovery')
        for seq,offset in enumerate(range(0,len(blob),4)):
            payload=bytes([3])+struct.pack('<H',seq)+blob[offset:offset+4].ljust(4,b'\xff')+b'\0'
            self.boot_exchange(payload,expected_sequence=seq+1)
        self.boot_exchange(bytes([4,0,0,0,0,0,0,0]))
        self.send(0x700+self.node,bytes([5,0,0,0,0,0,0,0]))
        print('Image verified and committed; checking restarted application...')
        print(json.dumps(self.status(),indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--interface',default='slcan',help='python-can backend, e.g. slcan, pcan, socketcan')
    p.add_argument('--channel',required=True,help='e.g. COM5, PCAN_USBBUS1, can0')
    p.add_argument('--node',type=int,required=True)
    s=p.add_subparsers(dest='action',required=True)
    for name in ['status','stop','home','monitor']: s.add_parser(name)
    e=s.add_parser('eol'); e.add_argument('--current-ma',type=int,required=True)
    e.add_argument('--max-turns',type=int,required=True)
    e.add_argument('--speed',type=int,default=200,help='16-microstep STEP pulses/sec (100..800)')
    e.add_argument('--reverse',action='store_true')
    n=s.add_parser('clicks'); n.add_argument('count',type=int,help='Number of intervals from first to last position')
    t=s.add_parser('teach'); t.add_argument('--known-clicks',type=int,default=5)
    m=s.add_parser('move'); m.add_argument('click',type=int)
    u=s.add_parser('update'); u.add_argument('image'); u.add_argument('--target',choices=['slave','daughter'],required=True)
    u.add_argument('--recovery',action='store_true',help='Already in resident bootloader')
    a=p.parse_args()
    import can
    with can.Bus(interface=a.interface,channel=a.channel,bitrate=250000) as bus:
        d=Device(bus,a.node)
        try:
            if a.action=='status': print(json.dumps(d.status(),indent=2))
            elif a.action=='monitor':
                while True: print(json.dumps(d.status())); time.sleep(.5)
            elif a.action=='stop': d.command(2)
            elif a.action=='eol':
                if not 50<=a.current_ma<=300 or not 1<=a.max_turns<=16 or not 100<=a.speed<=800:
                    raise ValueError('Current 50..300 mA, max-turns 1..16, speed 100..800 required')
                d.command(3,struct.pack('<HBHB',a.current_ma,a.max_turns,a.speed,int(a.reverse)))
                d.wait_motion([7]); print('Range saved. Establish the click spacing with teach, or enter the known total using clicks.')
            elif a.action=='home': d.command(4); d.wait_motion([2,7],65)
            elif a.action=='clicks':
                if not 1<=a.count<=200: raise ValueError('Count 1..200 required')
                d.command(5,struct.pack('<H',a.count)); print(json.dumps(d.status()))
            elif a.action=='teach':
                before=d.status()
                if before['state']!=7: raise ValueError('Complete EOL (or home an uncounted range) first')
                if not 1<=a.known_clicks<=50: raise ValueError('Use 1..50 known click intervals')
                print('Motor is disabled. Turn the adjuster toward the opposite end, counting click INTERVALS.')
                input(f'Move exactly {a.known_clicks} clicks, then press Enter: ')
                after=d.status(); delta=abs(after['position']-before['position'])
                if delta<16*a.known_clicks: raise ValueError('Insufficient measured travel')
                estimate=abs(before['span'])*a.known_clicks/delta; count=round(estimate)
                if not 1<=count<=200 or abs(estimate-count)>.2:
                    raise ValueError(f'Inconsistent spacing ({estimate:.2f} intervals over travel); repeat with more clicks')
                print(f'Measured {delta/a.known_clicks:.1f} encoder counts/click; inferred total {count}.')
                if input('Confirm both physical stops and this count (type SAVE): ').strip()!='SAVE': return
                d.command(5,struct.pack('<H',count)); print('Click spacing saved. Run home before the first positioning test.')
            elif a.action=='move':
                if not 0<=a.click<=200: raise ValueError('Click must be 0..configured maximum')
                d.command(6,struct.pack('<H',a.click)); d.wait_motion([2],65)
            elif a.action=='update': d.update(a.image,a.target,a.recovery)
        except KeyboardInterrupt:
            if a.action in ['eol','home','move']:
                try: d.command(2)
                except Exception: pass
            print('Stopped. If communication was lost, the motion lease expires within 2 seconds.')
if __name__=='__main__': main()
