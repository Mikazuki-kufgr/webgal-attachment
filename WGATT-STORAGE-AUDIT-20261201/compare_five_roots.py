import os,sys,json,time,subprocess,gzip,csv
from pathlib import Path
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
import audit_native as an

def collect(root):
 todo=[root];files={};dirs=set();links=[];serial=an.volume(root[:3])['serial']
 while todo:
  p=todo.pop()
  for name,size,alloc,attrs,fid in an.entries(p):
   q=os.path.join(p,name);rel=os.path.relpath(q,root)
   if attrs&0x400:links.append(rel);continue
   if attrs&16:dirs.add(rel);todo.append(q);continue
   st=os.stat(q,follow_symlinks=False)
   if st.st_size!=size or st.st_ino!=fid:raise RuntimeError('Enumeration/stat identity or size changed: '+q)
   files[rel]=dict(size=size,allocation=alloc if not attrs&(0x200|0x800) else None,mtime_ns=st.st_mtime_ns,file_id=fid,volume_serial=serial,nlink=st.st_nlink)
 return files,dirs,links

def worker(row,dest):
 start=time.monotonic();name=row['root'];r={'root':name,'staging':row['S_user_staging_root'],'classified':row['S_B04_classification_root']}
 try:
  a,ad,al=collect(r['staging']);b,bd,bl=collect(r['classified'])
  missing=sorted(set(a)-set(b));extra=sorted(set(b)-set(a));change=[];same=[];separate=[];external=[];ids=set();release=0;logical=0
  for rel in set(a)&set(b):
   x,y=a[rel],b[rel]
   if (x['size'],x['mtime_ns'])!=(y['size'],y['mtime_ns']):change.append(rel);continue
   if (x['volume_serial'],x['file_id'])==(y['volume_serial'],y['file_id']):same.append(rel)
   else:
    separate.append(rel);logical+=x['size'];key=(x['volume_serial'],x['file_id'])
    if x['nlink']>1:external.append(rel)
    elif key not in ids:
     if x['allocation'] is not None:release+=x['allocation']
     ids.add(key)
  histfile=OUT.parent.parent/'_work/PBVIDEO_PROJECT_CONSOLIDATION_20261114/FIVE_ROOT_MOVE_INDEX_20261115.csv.gz'
  hist={}
  with gzip.open(histfile,'rt',encoding='utf-8-sig',newline='') as f:
   for x in csv.DictReader(f):
    if x['root']==name:hist[x['relative'].replace('/','\\')]=x
  hmissing=sorted(set(hist)-set(a));hadded=sorted(set(a)-set(hist));hchanged=[];hsha=0
  for rel in set(hist)&set(a):
   x=hist[rel]
   if (int(x['bytes']),int(x['mtime_ns']))!=(a[rel]['size'],a[rel]['mtime_ns']):hchanged.append(rel)
   elif x.get('sha256'):hsha+=1
  r.update(status='COMPLETE_METADATA_ONLY',staging_files=len(a),classified_files=len(b),staging_logical_bytes=sum(x['size'] for x in a.values()),classified_logical_bytes=sum(x['size'] for x in b.values()),staging_dirs=len(ad),classified_dirs=len(bd),directory_set_missing=len(ad-bd),directory_set_extra=len(bd-ad),missing_in_classified=len(missing),extra_in_classified=len(extra),size_or_mtime_changed=len(change),reparse_staging=al,reparse_classified=bl,same_file_id_pairs=len(same),same_file_id_logical_bytes=sum(a[x]['size'] for x in same),independent_matched_pairs=len(separate),independent_matched_logical_bytes=logical,staging_nlink_gt1_matched_files=len(external),staging_single_link_known_allocation_bytes=release,historical_index_files=len(hist),historical_missing=len(hmissing),historical_added=len(hadded),historical_size_mtime_changed=len(hchanged),historical_sha_covered_unchanged_metadata=hsha,samples={k:v[:8] for k,v in {'missing':missing,'extra':extra,'changed':change,'historical_missing':hmissing,'historical_added':hadded,'historical_changed':hchanged,'same_file_id':same,'staging_other_hardlinks':external}.items()})
 except (OSError,RuntimeError) as e:r.update(status='STOPPED_FIRST_ERROR',error=str(e))
 r['elapsed_seconds']=round(time.monotonic()-start,3)
 Path(dest).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

if len(sys.argv)>1:worker(json.loads(sys.argv[1]),sys.argv[2]);sys.exit()
facts=json.loads((OUT/'evidence_facts.json').read_text(encoding='utf-8-sig'));results=[]
for i,row in enumerate(facts['five_root_classification']):
 dest=OUT/f'FIVE_ROOT_PAIR_{i+1}.json'
 try:
  p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),json.dumps(row,ensure_ascii=True),str(dest)],capture_output=True,timeout=30)
  results.append(json.loads(dest.read_text(encoding='utf-8')) if p.returncode==0 else dict(root=row['root'],status='WORKER_FAILED',stderr=p.stderr.decode(errors='replace')))
 except subprocess.TimeoutExpired:results.append(dict(root=row['root'],status='STOPPED_AFTER_30_SECONDS',retry=False))
keys=['staging_files','classified_files','staging_logical_bytes','classified_logical_bytes','missing_in_classified','extra_in_classified','size_or_mtime_changed','same_file_id_pairs','same_file_id_logical_bytes','independent_matched_pairs','independent_matched_logical_bytes','staging_nlink_gt1_matched_files','staging_single_link_known_allocation_bytes','historical_index_files','historical_missing','historical_added','historical_size_mtime_changed','historical_sha_covered_unchanged_metadata']
data=dict(at=an.now(),method='Native directory metadata plus os.stat nanosecond mtime/nlink for exact five root pairs; each pair maximum30sec, first error stops; no payload or SHA reads; no reparse traversal',all_complete=all(r['status']=='COMPLETE_METADATA_ONLY' for r in results),results=results,totals={k:sum(r.get(k,0) for r in results) for k in keys},interpretation='Independent objects with matching size/mtime plus 2026-11-15 SHA evidence support historical duplicate classification, not a fresh byte-equality certification. Same-fileID pairs release zero payload allocation. Single-link allocation is a conditional upper estimate if user selects the staging-side copy for retirement; original provenance role is not automatically expendable.',recommendation='D3 / Scheme C user decision; no deletion authorization or execution',limits='Default stream allocation only; excludes ADS and directory/MFT metadata; no atomic snapshot. Future deletion needs fresh identity, dependencies, data integrity and user-selected preserved provenance.')
(OUT/'FIVE_ROOT_CURRENT_COMPARISON.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'all_complete':data['all_complete'],'totals':data['totals'],'statuses':[(r['root'],r['status'],r.get('elapsed_seconds')) for r in results]},ensure_ascii=True))
