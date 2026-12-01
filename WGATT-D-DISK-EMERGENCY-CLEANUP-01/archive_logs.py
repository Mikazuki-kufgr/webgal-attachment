"""Compact only this task's generated metadata after all deletion workers end."""
from pathlib import Path
import json,gzip,hashlib,os,re,collections
R=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def pack(p):
    assert p.parent==R and re.fullmatch(r'BATCH_\d+_(FILES\.jsonl|PLAN\.json)',p.name)
    assert not p.is_symlink()
    b=p.read_bytes();q=Path(str(p)+'.gz');q.write_bytes(gzip.compress(b,compresslevel=6,mtime=0));assert hashlib.sha256(gzip.decompress(q.read_bytes())).digest()==hashlib.sha256(b).digest()
    return q,hashlib.sha256(b).hexdigest(),len(b),q.stat().st_size
out=[]
for rp in sorted(R.glob('BATCH_*_RESULT.json')):
    res=read(rp);batch=res['batch'];pp=R/(batch+'_PLAN.json');plan=read(pp);mf=R/(batch+'_FILES.jsonl')
    if mf.exists():
        q,sha,n,small=pack(mf);assert sha==res['manifest_sha256'];res.update(manifest=str(q),manifest_encoding='gzip-compressed JSONL; hash refers to decompressed bytes',manifest_uncompressed_bytes=n);plan.update(manifest=str(q),manifest_encoding=res['manifest_encoding']);os.unlink(mf);out.append(dict(source=mf.name,archive=q.name,uncompressed_bytes=n,compressed_bytes=small,uncompressed_sha256=sha))
    # The full plan remains available in metadata gzip; retain a small entry point.
    if 'dirs' in plan or isinstance(plan.get('skips'),list):
        q,sha,n,small=pack(pp);sk=plan.get('skips',[]);plan['retained_skip_summary']=dict(collections.Counter(x['reason'] for x in sk));plan['retained_skip_samples']=sk[:30];plan['original_directory_entries_count']=len(plan.get('dirs',[]));plan.pop('dirs',None);plan.pop('skips',None);plan['full_preexecution_details']=str(q);plan['full_details_uncompressed_sha256']=sha;out.append(dict(source=pp.name,archive=q.name,uncompressed_bytes=n,compressed_bytes=small,uncompressed_sha256=sha))
    plan['state']=res['state'];write(pp,plan);write(rp,res)
write(R/'METADATA_COMPACTION.json',dict(scope='Only task-generated completed-batch metadata; no project assets/media/archive compression or movement',artifacts=out))
print(json.dumps(dict(metadata_files=len(out),before_bytes=sum(x['uncompressed_bytes'] for x in out),compressed_bytes=sum(x['compressed_bytes'] for x in out))))
