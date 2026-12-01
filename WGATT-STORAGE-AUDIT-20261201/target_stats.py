"""Limited deeper metadata for eight exact D1 proposals; no payload reads."""
import audit_native as a
from correct_identity import info
import json,os,time
O=a.OUT
facts=json.loads((O/'classification_facts.json').read_text(encoding='utf-8-sig'))['rows']
results=[]
for f in facts:
    if f['recommendation']!='D1':continue
    root=f['path'];todo=[root];objs={};errors=[];links=[];files=0;logical=0;t=time.monotonic()
    while todo:
        d=todo.pop()
        try:
            for name,size,alloc,attrs,fid in a.entries(d):
                p=os.path.join(d,name)
                if attrs&0x400:links.append(p);continue
                if attrs&16:todo.append(p);continue
                files+=1;logical+=size
                if fid not in objs:objs[fid]=dict(size=size,allocation=alloc,paths=[p])
                else:objs[fid]['paths'].append(p)
        except OSError as e:errors.append(str(e));break
    rel=0;outside=0;unknown=0
    for x in objs.values():
        try:
            i=info(x['paths'][0])
            if i['links']>len(x['paths']):outside+=1
            elif i['allocation'] is not None:rel+=i['allocation']
            else:unknown+=1
        except OSError as e:errors.append(str(e));unknown+=1
    results.append(dict(path=root,files=files,path_logical=logical,unique_logical=sum(x['size'] for x in objs.values()),allocation=sum(x['allocation'] for x in objs.values()),release_if_selected_root_removed_and_no_future_refs=rel,external_hardlink_objects=outside,unknown_allocation_objects=unknown,reparse=links,errors=errors,seconds=round(time.monotonic()-t,3)))
a.writejson('D1_CURRENT_STATS.json',dict(at=a.now(),method='Native directory enumeration plus FileStandardInfo links/allocation per unique object; no content reads; classification/provenance from historical evidence; no deletion authorized',rows=results))
print(json.dumps(results,ensure_ascii=False))
