from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'Slave/CAD/Motor-v1';HELPER=Path(r'C:/Users/irfan/Documents/Projects/Exhaust-Valve-System/Exhaust-Valve-Controller/CAD/Square-v4/build_square.py');__file__=str(HELPER);exec(HELPER.read_text().split('for name in [')[0],globals());ROOT=OUT;W=D=.0423
source=(Path(r'C:/Users/irfan/Documents/Projects/Active-Dampers/CAD-tools/build_compact.py')).read_text();exec(source[source.index('def ring'):source.index('def done')],globals())
for n,outer,inner,h in [('Motor-seal-PRINT',.0012,.002,.001),('Motor-seal-COMPRESSED',.0011,.0021,.0008)]:
 d=doc();plane(d);ring(d,outer);ring(d,inner);boss(d,h,name='Motor interface seal clear of NEMA17 chamfers');finish(d,'ADS1-'+n,[.1,.55,.4])
d=doc();plane(d);circle(d,0,0,.003);circle(d,0,0,.0017);boss(d,.0008,name='0.8mm motor gasket compression stop');finish(d,'ADS1-Motor-Spacer',[.6,.62,.65])
