import urllib.request,json
from pathlib import Path
payload={'currentPage':1,'pageSize':25,'searchType':2,'keyword':'LSM6DSVQTR','componentLibraryType':'','preferredComponentFlag':False,'stockFlag':False,'componentAttributes':[],'searchSource':'search'}
u='https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
r=urllib.request.Request(u,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Referer':'https://jlcpcb.com/parts/basic_parts','User-Agent':'Mozilla/5.0'})
d=json.load(urllib.request.urlopen(r,timeout=25));p=next(x for x in d['data']['componentPageInfo']['list'] if x['componentModelEn']=='LSM6DSVQTR')
keys=['componentCode','componentModelEn','componentSpecificationEn','componentLibraryType','preferredComponentFlag','stockCount','urlSuffix','describe','dataManualUrl','assemblyMode','assemblyModeBatch','assemblyComponentFlag','attributes']
o={k:p.get(k) for k in keys};Path('Slave/review/lsm6dsvqtr-current.json').write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(o,ensure_ascii=True))
# Individual detail gives Economic/Standard assembly mode.
url='https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode='+p['componentCode']
x=json.load(urllib.request.urlopen(url,timeout=25))['data'];keys=['componentCode','componentModelEn','componentSpecificationEn','componentLibraryType','stockCount','assemblyMode','assemblyModeBatch','assemblyProcess','componentStatus']
o2={k:x.get(k) for k in keys};Path('Slave/review/lsm6dsvqtr-assembly.json').write_text(json.dumps(o2,indent=2),encoding='utf8');print(json.dumps(o2))
