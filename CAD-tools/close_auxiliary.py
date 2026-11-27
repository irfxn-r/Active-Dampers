import win32com.client,pythoncom
from win32com.client import VARIANT
sw=win32com.client.Dispatch('SldWorks.Application');sw._FlagAsMethod('GetDocuments');docs=sw.GetDocuments();keep={'daughter-final.sldasm','slave-final-v2.sldasm','ad-master-small-complete.sldasm','evc-final.sldasm'}
def val(o,k):
 a=getattr(o,k);return a() if callable(a) else a
closed=[];unsaved=[];snapshot=[]
for d in docs or []:
 try:snapshot.append((val(d,'GetPathName'),val(d,'GetTitle'),val(d,'GetSaveFlag')))
 except Exception:pass
for path,title,dirty in snapshot:
 if not path or dirty:unsaved.append(title);continue
 if path.replace('\\','/').rsplit('/',1)[-1].lower() in keep:continue
 if '/Projects/' not in path.replace('\\','/'):continue
 sw.CloseDoc(title);closed.append(title)
print('Closed',len(closed),'saved auxiliary views; preserved',len(unsaved),'unsaved documents')
