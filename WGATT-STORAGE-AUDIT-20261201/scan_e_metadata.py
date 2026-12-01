import os,sys,json,time,subprocess,heapq
from pathlib import Path
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
import audit_native as an

def worker(root,dest):
 start=time.monotonic();seen={};todo=[root];largest=[];groups={};links=[];err=[];files=0;logical=0;dirs=0;unknown=0
 serial=an.volume(root[:3])['serial'];last=0
 def summary(status):
  return dict(root=root,status=status,elapsed_seconds=round(time.monotonic()-start,3),directories=dirs,files=files,path_logical_bytes=logical,unique_files=len(seen),unique_logical_bytes=sum(v[0] for v in seen.values()),known_allocation_bytes=sum(v[1] or 0 for v in seen.values()),unknown_allocation_objects=sum(v[1] is None for v in seen.values()),reparse_skipped=links,errors=err,nonoverlapping_direct_child_groups=groups,largest_20=[dict(logical_bytes=x[0],path=x[1],allocation_bytes=x[2],attributes=x[3],file_id=x[4]) for x in sorted(largest,reverse=True)],volume_serial=serial,remaining_directories=len(todo))
 while todo:
  p=todo.pop()
  try:
   for name,size,alloc,attrs,fid in an.entries(p):
    q=os.path.join(p,name)
    if attrs&0x400:links.append(dict(path=q,attrs=attrs));continue
    if attrs&16:todo.append(q);continue
    if attrs&0x1000:err.append(dict(path=q,error='Offline file attribute; stopped without content read'));raise RuntimeError('offline')
    rel=os.path.relpath(q,root);g=rel.split('\\')[0] if '\\' in rel else '(root-files)'
    gs=groups.setdefault(g,dict(files=0,path_logical_bytes=0,unique_first_logical_bytes=0,known_allocation_bytes=0));gs['files']+=1;gs['path_logical_bytes']+=size
    files+=1;logical+=size;ident=str(fid) if fid else q
    if ident not in seen:
     known=not attrs&(0x200|0x800);seen[ident]=[size,alloc if known else None,q];gs['unique_first_logical_bytes']+=size
     if known:gs['known_allocation_bytes']+=alloc
    heapq.heappush(largest,(size,q,alloc,attrs,str(fid)))
    if len(largest)>20:heapq.heappop(largest)
   dirs+=1
  except (OSError,RuntimeError) as e:
   if not isinstance(e,RuntimeError):err.append(dict(path=p,error=str(e)))
   break
  if time.monotonic()-last>1:
   Path(dest+'.progress').write_text(json.dumps(summary('PARTIAL_IN_PROGRESS'),ensure_ascii=False),encoding='utf-8');last=time.monotonic()
 result=summary('STOPPED_FIRST_ERROR' if err else 'COMPLETE_METADATA_ONLY')
 result['unique_objects']=[dict(volume_serial=serial,file_id=k,logical_bytes=v[0],allocation_bytes=v[1],path=v[2]) for k,v in seen.items()]
 Path(dest).write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')

if len(sys.argv)>1:worker(sys.argv[1],sys.argv[2]);sys.exit()
facts=json.loads((OUT/'evidence_facts.json').read_text(encoding='utf-8-sig'))
roots=facts['historical_E_exact_roots'][:4];results=[];objects={};overcount=0
for i,root in enumerate(roots):
 dest=OUT/f'E_ROOT_{i+1}_METADATA.json'
 try:
  p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),root,str(dest)],capture_output=True,timeout=30)
  if p.returncode!=0:results.append(dict(root=root,status='WORKER_FAILED',error=p.stderr.decode(errors='replace')));continue
  r=json.loads(dest.read_text(encoding='utf-8'));ids=r.pop('unique_objects',[])
  for x in ids:
   k=(x['volume_serial'],x['file_id'])
   if k in objects:overcount+=x['logical_bytes']
   else:objects[k]=x
  results.append(r)
 except subprocess.TimeoutExpired:
  progress=Path(str(dest)+'.progress');r=json.loads(progress.read_text(encoding='utf-8')) if progress.exists() else dict(root=root)
  r.update(status='STOPPED_AFTER_30_SECONDS',complete=False,retries=0);results.append(r)
complete=all(r.get('status')=='COMPLETE_METADATA_ONLY' for r in results)
out=dict(at=an.now(),method='Imported audit_native.entries only, no main scan; native directory metadata, no payload reads, no reparse traversal, four nonoverlapping E roots, each max30sec, first error stops root, no retries',all_roots_complete=complete,roots=results,files=sum(r.get('files',0) for r in results),path_logical_bytes=sum(r.get('path_logical_bytes',0) for r in results),combined_unique_files=len(objects),combined_unique_logical_bytes=sum(x['logical_bytes'] for x in objects.values()),combined_known_allocation_bytes=sum(x['allocation_bytes'] or 0 for x in objects.values()),unknown_allocation_objects=sum(x['allocation_bytes'] is None for x in objects.values()),cross_root_hardlink_logical_overcount=overcount,combined_totals_cover='all four complete roots' if complete else 'only completed worker objects; see per-root partial counters',limits='Allocation default data stream only; no ADS, directory/MFT metadata, atomic snapshot, content equality, or media readability certification; E vs S same-content duplicates not deduced from volume/fileID')
(OUT/'E_CURRENT_STATS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='roots'},ensure_ascii=True))
