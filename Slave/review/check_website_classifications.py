import urllib.request,json,csv,concurrent.futures
from pathlib import Path
rows=list(csv.DictReader(open('Slave/jlcpcb/production_files/BOM-Active-Damper-Slave.csv',encoding='utf8')))
ids=sorted({r['LCSC'] for r in rows if r['LCSC']})
url='https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
def check(code):
 payload={'currentPage':1,'pageSize':25,'searchType':2,'keyword':code,'componentLibraryType':'','preferredComponentFlag':False,'stockFlag':False,'componentAttributes':[],'searchSource':'search'}
 try:
  req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Referer':'https://jlcpcb.com/parts/basic_parts','User-Agent':'Mozilla/5.0'})
  d=json.load(urllib.request.urlopen(req,timeout=25));matches=[p for p in d['data']['componentPageInfo']['list'] if p['componentCode']==code]
  assert len(matches)==1,(code,'exact match missing')
  p=matches[0]
  keep={k:p.get(k) for k in ['componentCode','componentModelEn','componentSpecificationEn','componentLibraryType','preferredComponentFlag','stockCount','urlSuffix','describe']}
  keep['classification']='Basic' if p['componentLibraryType']=='base' else ('Promotional Extended' if p['preferredComponentFlag'] else 'Extended')
  keep['source']='https://jlcpcb.com/partdetail/'+p['urlSuffix']
  return code,keep
 except Exception as e:return code,{'error':str(e)}
results=dict(concurrent.futures.ThreadPoolExecutor(max_workers=6).map(check,ids))
Path('Slave/review/jlc-website-classifications.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
for code,p in results.items():print(code,p.get('componentModelEn'),p.get('classification'),p.get('error',''))
