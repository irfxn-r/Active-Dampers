import urllib.request,json
from pathlib import Path
payload={'currentPage':1,'pageSize':2000,'searchType':2,'keyword':None,'componentLibraryType':'base','preferredComponentFlag':True,'stockFlag':False,'componentAttributes':[],'searchSource':'search'}
url='https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Referer':'https://jlcpcb.com/parts/basic_parts','User-Agent':'Mozilla/5.0'})
d=json.load(urllib.request.urlopen(req,timeout=40));p=d['data']['componentPageInfo'];print('TOTAL',p['total'],'RETURNED',len(p['list']))
keepkeys=['componentCode','componentModelEn','componentSpecificationEn','componentLibraryType','preferredComponentFlag','stockCount','urlSuffix','describe','firstSortName','secondSortName','attributes','dataManualUrl']
parts=[{k:x.get(k) for k in keepkeys} for x in p['list']]
Path('Slave/review/basic-promo-catalogue.json').write_text(json.dumps({'total':p['total'],'parts':parts},ensure_ascii=False,indent=2),encoding='utf8')
for x in parts:
 desc=(str(x['componentModelEn'])+' '+str(x['describe'])).lower();pkg=str(x['componentSpecificationEn'])
 if any(q in desc for q in ['tmc22','as5600','lsm6','lmr516','tcan','type-c-31-m-12']) or ('2010' in pkg and ('100m' in desc or '0.1' in desc)) or ('0603'==pkg and any(q in desc for q in ['60.4ω','60ω','62ω'])):
  print(json.dumps(x,ensure_ascii=True))
