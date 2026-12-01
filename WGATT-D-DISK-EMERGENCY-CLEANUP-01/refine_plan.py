"""Only remove proposal entries or change order; never add deletion paths."""
import cleanup as c
import sys,json,hashlib,os
batch=sys.argv[1];plan=c.load(batch+'_PLAN.json');assert plan['state']=='PREPARED_NO_DELETION'
exclude=[]
for other in sys.argv[2:]:exclude.extend(x['path'] for x in c.load(other+'_PLAN.json')['roots'])
exclude=[c.norm(x) for x in exclude]
mf=c.R/(batch+'_FILES.jsonl');before=hashlib.sha256(mf.read_bytes()).hexdigest();assert before==plan['manifest_sha256'];items=[];dropped=0
for line in mf.read_text(encoding='utf-8').splitlines():
    x=json.loads(line);p=os.path.join(plan['roots'][x[0]]['path'],x[1]) if x[1] else plan['roots'][x[0]]['path']
    pn=c.norm(p)
    if c.protected(p) or c.material(p) or any(pn==r or pn.startswith(r+'\\') for r in exclude):dropped+=1
    else:items.append(x)
items.sort(key=lambda x:-(x[5] or x[2]))
active=sorted(set(x[0] for x in items));mapping={old:i for i,old in enumerate(active)};roots=[plan['roots'][i] for i in active]
for r in roots:r['files']=0;r['logical_bytes']=0;r['first_owner_allocation_upper_bytes']=0
seen={}
for x in items:
    x[0]=mapping[x[0]];r=roots[x[0]];r['files']+=1;r['logical_bytes']+=x[2]
    if x[3] not in seen:seen[x[3]]=x[5] or 0;r['first_owner_allocation_upper_bytes']+=x[5] or 0
mf.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in items),encoding='utf-8')
plan.update(roots=roots,files=len(items),logical_bytes=sum(x[2] for x in items),allocation_upper_bytes=sum(seen.values()),manifest_sha256=hashlib.sha256(mf.read_bytes()).hexdigest(),refinement=dict(at=c.a.now(),previous_manifest_sha256=before,dropped_for_new_protection_or_prior_batch=dropped,excluded_batches=sys.argv[2:],order='largest allocation first for emergency release; no added files'))
c.save(batch+'_PLAN.json',plan);print(json.dumps(dict(batch=batch,files=len(items),allocation_upper=plan['allocation_upper_bytes'],dropped=dropped,roots=len(roots))))
