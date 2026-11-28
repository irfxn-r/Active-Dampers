"""Reproducible STM32F103C8 builds, factory images and native logic tests."""
from pathlib import Path
import argparse, json, shutil, struct, subprocess, zlib, hashlib
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
CMSIS = REPO / 'Daughter/daughter/Drivers/CMSIS'
def run(args):
    subprocess.run([str(a) for a in args], check=True, cwd=ROOT)
def main():
    p = argparse.ArgumentParser()
    p.add_argument('--test', action='store_true')
    p.add_argument('--release', action='store_true',help='Also refresh the unzipped releases/bench-v1 handoff')
    p.add_argument('--hse', type=int, choices=[0,8000000,12000000,16000000], default=None,
                   help='Override both boards; default Slave 8 MHz, Daughter 12 MHz from BOM')
    a = p.parse_args()
    out = ROOT/'build'; out.mkdir(exist_ok=True)
    if a.test:
        exe = out/'logic-tests.exe'
        run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-Wconversion','-Iinclude',
             'src/core.c','src/update.c','tests/test_core.c','-o',exe])
        run([exe]); run(['python','-m','unittest','discover','-s','tests','-p','test_*.py'])
    gcc = shutil.which('arm-none-eabi-gcc')
    if not gcc:
        raise SystemExit('Install ARM GNU toolchain and put arm-none-eabi-gcc on PATH.')
    prefix = Path(gcc).parent
    source_hash=hashlib.sha256()
    inputs=sorted((ROOT/'src').glob('*.c'))+sorted((ROOT/'include').glob('*.h'))+[ROOT/'link.ld',Path(__file__)]
    for path in inputs:
        source_hash.update(path.relative_to(ROOT).as_posix().encode()); source_hash.update(path.read_bytes())
    manifest = {'protocol':1,'can_bitrate':250000,'source_sha256':source_hash.hexdigest(),
                'compiler':subprocess.check_output([gcc,'--version'],text=True).splitlines()[0],'targets':{}}
    for board,name in [(1,'slave'),(2,'daughter')]:
        hse = a.hse if a.hse is not None else (8000000 if board==1 else 12000000)
        binaries = {}
        for kind,origin,length in [('boot',0x08000000,8192),('app',0x08002000,55296)]:
            stem=out/f'{name}-{kind}'; elf=stem.with_suffix('.elf')
            src=['src/core.c','src/platform.c','src/startup.c']
            src += ['src/boot.c','src/update.c'] if kind=='boot' else ['src/app.c']
            flags=['-mcpu=cortex-m3','-mthumb','-std=c11','-Os','-g3','-Wall','-Wextra',
                   '-Werror','-Wshadow','-ffunction-sections','-fdata-sections','-fno-common',
                   '-fno-unwind-tables','-fno-asynchronous-unwind-tables','-fno-builtin',
                   '-DSTM32F103xB',f'-DBOARD={board}',f'-DHSE_HZ={hse}',
                   '-Iinclude','-I'+str(CMSIS/'Include'),
                   '-I'+str(CMSIS/'Device/ST/STM32F1xx/Include')]
            link=['-nostartfiles','--specs=nano.specs','--specs=nosys.specs','-Tlink.ld',
                  f'-Wl,--defsym=FLASH_ORIGIN={origin},--defsym=FLASH_LENGTH={length}',
                  '-Wl,--gc-sections',f'-Wl,-Map={stem}.map']
            run([gcc,*flags,*src,*link,'-o',elf])
            run([prefix/'arm-none-eabi-size',elf])
            run([prefix/'arm-none-eabi-objcopy','-O','binary',elf,stem.with_suffix('.bin')])
            run([prefix/'arm-none-eabi-objcopy','-O','ihex',elf,stem.with_suffix('.hex')])
            binaries[kind]=stem.with_suffix('.bin').read_bytes()
        app=binaries['app']
        if len(app)%2: app+=b'\xff'
        if len(app)>55296 or len(binaries['boot'])>8192: raise RuntimeError('Flash overflow')
        (out/f'{name}-app.bin').write_bytes(app)
        crc=zlib.crc32(app)
        header=struct.pack('<5I',0x41444932,board,len(app),crc,1)
        header+=struct.pack('<I',zlib.crc32(header))
        factory=bytearray(b'\xff'*0xfc00) # deliberately excludes calibration page
        factory[:len(binaries['boot'])]=binaries['boot']
        factory[0x2000:0x2000+len(app)]=app
        factory[0xf800:0xf800+len(header)]=header
        (out/f'{name}-factory.bin').write_bytes(factory)
        manifest['targets'][name]={'board':board,'hse_hz':hse,'length':len(app),'crc32':crc,
            'sha256':hashlib.sha256(app).hexdigest(),'factory_address':'0x08000000',
            'factory_sha256':hashlib.sha256(factory).hexdigest(),
            'app_address':'0x08002000','boot_bytes':len(binaries['boot'])}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if a.release:
        release=ROOT/'releases/bench-v1'; release.mkdir(parents=True,exist_ok=True)
        for filename in ['slave-app.bin','daughter-app.bin','slave-factory.bin','daughter-factory.bin','manifest.json']:
            shutil.copyfile(out/filename,release/filename)
            assert (release/filename).read_bytes()==(out/filename).read_bytes()
        print('Unzipped bench release refreshed:',release)
    print('Built both applications, both CAN bootloaders and both SWD factory images.')
if __name__=='__main__': main()
