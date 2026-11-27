import json,urllib.request,concurrent.futures
from pathlib import Path
ids=['C1546','C23242','C23352','C25744','C25741','C25900','C22843','C23186','C23098','C25961','C137768','C2960862','C23090','C840607','C2999624','C309644','C1525','C52923','C15525','C1555','C12530','C21122','C14663','C59461','C14858','C22445415','C79815','C126672','C41707191','C8734','C2150710','C64886','C8598','C165948','C115962','C720477']
def fetch(code):
 try:
  d=json.load(urllib.request.urlopen('https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode='+code,timeout=25))['data']
  return code,d
 except Exception as e: return code,{'error':str(e)}
results=dict(concurrent.futures.ThreadPoolExecutor(max_workers=8).map(fetch,ids))
Path('Slave/review/jlc-current.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
for code,d in results.items():
 print(code,json.dumps({k:d.get(k) for k in ['componentModelEn','componentSpecificationEn','componentLibraryType','assemblyComponentFlag','stockCount','describe','error']},ensure_ascii=True))
