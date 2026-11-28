"""Exercise the real host tool over python-can's in-memory adapter, including
lost ACKs and a stale ACK. No connected hardware or physical CAN is accessed.
"""
import importlib.util
from pathlib import Path
import struct
import threading
import unittest
try:
    import can
except ImportError:
    can=None
spec=importlib.util.spec_from_file_location('service',Path(__file__).resolve().parents[1]/'tools/adcu.py')
adcu=importlib.util.module_from_spec(spec); spec.loader.exec_module(adcu)
@unittest.skipIf(can is None,'Install Firmware/requirements.txt for virtual CAN tests')
class ServiceCanTests(unittest.TestCase):
    def test_lost_command_ack_retries_identical_transaction(self):
        channel='adcu-test-command'
        with can.Bus(interface='virtual',channel=channel) as host, can.Bus(interface='virtual',channel=channel) as peer:
            packets=[]; errors=[]
            def responder():
                try:
                    for n in range(2):
                        f=peer.recv(3); self.assertIsNotNone(f); packets.append(bytes(f.data))
                        self.assertEqual(f.arbitration_id,0x600)
                        if n==0: continue # Deliberately lose ACK.
                        data=bytes([f.data[0],f.data[1],0,2,0,0,0,0])
                        peer.send(can.Message(arbitration_id=0x620,is_extended_id=False,data=data))
                except BaseException as e: errors.append(e)
            thread=threading.Thread(target=responder); thread.start()
            result=adcu.Device(host,0).command(6,struct.pack('<H',5))
            thread.join(5)
            self.assertFalse(thread.is_alive()); self.assertFalse(errors)
            self.assertEqual(packets[0],packets[1]); self.assertEqual(result[2],0)
    def test_data_ack_sequence_filters_stale_and_retries(self):
        channel='adcu-test-update'
        with can.Bus(interface='virtual',channel=channel) as host, can.Bus(interface='virtual',channel=channel) as peer:
            packets=[]; errors=[]
            def responder():
                try:
                    for n in range(2):
                        f=peer.recv(3); self.assertIsNotNone(f); packets.append(bytes(f.data))
                        self.assertEqual(f.arbitration_id,0x703)
                        if n==0:
                            stale=bytes([3,0])+struct.pack('<HI',1,4)
                            peer.send(can.Message(arbitration_id=0x713,is_extended_id=False,data=stale))
                            continue
                        reply=bytes([3,0])+struct.pack('<HI',2,8)
                        peer.send(can.Message(arbitration_id=0x713,is_extended_id=False,data=reply))
                except BaseException as e: errors.append(e)
            thread=threading.Thread(target=responder); thread.start()
            payload=bytes([3])+struct.pack('<H',1)+b'abcd\0'
            result=adcu.Device(host,3).boot_exchange(payload,timeout=.1,expected_sequence=2)
            thread.join(5)
            self.assertFalse(thread.is_alive()); self.assertFalse(errors)
            self.assertEqual(packets[0],packets[1]); self.assertEqual(struct.unpack_from('<H',result,2)[0],2)
if __name__=='__main__': unittest.main()
