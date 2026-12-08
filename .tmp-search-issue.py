import importlib.util, sys, re
from pathlib import Path
p=Path("d:/code/my-freely/freely/docs/system/workspace/scripts/sync/platform-adapter.py")
spec=importlib.util.spec_from_file_location("pa",p)
pa=importlib.util.module_from_spec(spec);sys.modules["pa"]=pa;spec.loader.exec_module(pa)
res=pa.list_open_issues()
# search titles for develop dirty / merge bomb / conflict marker / repeated merge
kw=["dirty","脏","merge","冲突","conflict","develop","milestone","residue","残留","markers"]
hits=[]
for k,v in res.items():
    try:
        iss=pa.fetch_issue("gitee",k)
        t=(iss.get("title") or "")
        if any(w.lower() in t.lower() for w in kw):
            hits.append((k,t[:80]))
    except Exception: pass
print("hits:",len(hits))
for k,t in hits[:30]: print(" ",k,"|",t)
