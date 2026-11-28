import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib
spec=importlib.util.spec_from_file_location('adcu',Path(__file__).resolve().parents[1]/'tools/adcu.py')
adcu=importlib.util.module_from_spec(spec); spec.loader.exec_module(adcu)
class UpdatePackageTests(unittest.TestCase):
    def test_manifest_and_image_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp); image=struct.pack('<II',0x20005000,0x08002081)+bytes(248)
            path=folder/'slave-app.bin'; path.write_bytes(image)
            (folder/'manifest.json').write_text(json.dumps({'protocol':1,'targets':{'slave':{
                'length':256,'crc32':zlib.crc32(image),'board':1}}}))
            self.assertEqual(adcu.load_update(path,'slave')[0],image)
            path.write_bytes(image[:-1]+b'\x01')
            with self.assertRaises(ValueError): adcu.load_update(path,'slave')
    def test_bad_node(self):
        for node in [-1,16,100]:
            with self.assertRaises(ValueError): adcu.Device(None,node)
    def test_invalid_stack_rejected_even_with_matching_crc(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp); image=struct.pack('<II',0x20006000,0x08002081)+bytes(248)
            path=folder/'slave-app.bin'; path.write_bytes(image)
            (folder/'manifest.json').write_text(json.dumps({'protocol':1,'targets':{'slave':{
                'length':256,'crc32':zlib.crc32(image),'board':1}}}))
            with self.assertRaises(ValueError): adcu.load_update(path,'slave')
if __name__=='__main__': unittest.main()
