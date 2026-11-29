from pathlib import Path
import ast,json,types,win32com.client,pythoncom
from win32com.client import VARIANT
T=Path(__file__).resolve().parent;projects=T.parents[1]
tree=ast.parse((T/'glue_rear.py').read_text());cases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
sw=win32com.client.Dispatch('SldWorks.Application')
e=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
def val(o,k):
    x=getattr(o,k);return x() if isinstance(x,types.MethodType) else x
report={}
for name,cfg in cases.items():
    R=projects/cfg[0];ap=R/(cfg[4]+'.SLDASM')
    a=sw.GetOpenDocumentByName(str(ap)) or sw.OpenDoc6(str(ap),2,1,'',e,w);assert a,ap
    a.ResolveAllLightWeightComponents(True)
    rows=[]
    for c in a.GetComponents(False) or []:
        try:
            b=c.GetBox(False,False)
            rows.append({'name':c.Name2,'path':val(c,'GetPathName'),'suppression':val(c,'GetSuppression'),
                         'box_mm':[q*1000 for q in b] if b else None,'transform':list(c.Transform2.ArrayData) if c.Transform2 else None})
        except Exception as ex:rows.append({'name':c.Name2,'error':str(ex)})
    features={}
    for pn in cfg[1:4]:
        path=(R/(pn+'.SLDPRT')).resolve();d=sw.GetOpenDocumentByName(str(path)) or sw.OpenDoc6(str(path),1,1,'',e,w);assert d,path
        fs=[];f=val(d,'FirstFeature')
        while f:
            dims=[]
            try:
                dd=val(f,'GetFirstDisplayDimension')
                while dd:
                    dim=dd.GetDimension2(0);dims.append({'name':val(dim,'FullName'),'value':val(dim,'SystemValue')})
                    dd=f.GetNextDisplayDimension(dd)
            except Exception:pass
            fs.append({'name':f.Name,'kind':val(f,'GetTypeName2'),'suppressed':val(f,'IsSuppressed'),'dims':dims})
            f=val(f,'GetNextFeature')
        features[pn]=fs
    report[name]={'components':rows,'features':features}
    print(name,'inspected',len(rows),'components',flush=True)
(T/'low-profile-before.json').write_text(json.dumps(report,indent=2)+'\n')
