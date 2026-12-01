"""Explicit D-project retirement batches. No reparse traversal, no broad rmtree.
prepare writes an exact candidate manifest; execute only consumes that manifest.
"""
import os,sys,json,stat,time,csv,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;P=R.parents[2]
sys.path.insert(0,str(P/'deliveries/WGATT-STORAGE-AUDIT-20261201'))
import audit_native as a
from correct_identity import info
a.K.GetFileAttributesW.argtypes=[a.w.LPCWSTR];a.K.GetFileAttributesW.restype=a.w.DWORD
ALLOWED=[P/'_work'/x for x in ['MYGO300_FROZEN_BETA_MIGRATION_20261011','MYGO311_FROZEN_BETA_MIGRATION_20261008','MYGO320_FROZEN_BETA_MIGRATION_20261011','WEBGAL-ATTACHMENT-MIGRATION-PUBLIC-BETA-1','CUBISM3_LOCAL_UPGRADE_20261003','MYGO321_MIGRATION_20260919','HAND_ATTACHMENT_INTEGRATION_20260927','WEBVIDEO_COMPAT_LOCAL_20260930']]+[P/'90_ARCHIVE/work-history/20261002-pre-public-beta-work-retirement',P/'90_ARCHIVE/legacy-root/artifacts-and-evidence']
def load(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,x):(R/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def norm(p):return os.path.normcase(os.path.abspath(str(p).replace('\\\\?\\',''))).rstrip('\\')
def inside(p,r):return norm(p)==norm(r) or norm(p).startswith(norm(r)+'\\')
PROJECT_NORM=norm(P);ALLOWED_NORMS=[norm(x) for x in ALLOWED]
def addpaths(items):
    out=[]
    for x in items:
        p=x if isinstance(x,str) else x.get('path',x.get('target'))
        if p:out.append(norm(p))
    return out
dep=load('PROTECTED_DEPENDENCIES.json');p1=load('PRIORITY1_PLAN.json');p23=load('PRIORITY23_PLAN.json')
PROTECT=addpaths(dep['protectedRootsAndFiles'])+addpaths(dep['allDependencyTargets'])+addpaths(p1['final_archives'])+addpaths(p23['preserve'])
_minimal=[]
for _p in sorted(set(PROTECT),key=len):
    if not any(_p==q or _p.startswith(q+'\\') for q in _minimal):_minimal.append(_p)
PROTECT=_minimal
_last=R/'PRIORITY1_LAST_SOFTWARE_SHELL_PLAN.json'
if _last.exists():
    for _row in load(_last.name).get('root_details',[]):
        PROTECT+=addpaths(_row.get('explicit_source_files_to_preserve_for_pending_fixture_resource_compare',[]))
# Domain assets and production media are never candidates in this task.
MEDIA=set('.png .jpg .jpeg .webp .gif .bmp .psd .psb .kra .blend .prproj .aep .mov .mp4 .webm .wav .mp3 .ogg .flac .moc .moc3 .mtn .motion3 .exp .physics .wmdl'.split())
USERPARTS={'figure','figures','model','models','motions','textures','vocal','scene','attachments','attachments-v2','profiles','profile','adaptation','adaptations','user-data','user-data-library','authoring','workspace','workspaces','game','games','exported_games'}
RECORDWORDS=('readme','task','report','result','manifest','provenance','delivery','checksum','sha256','audit','validation','receipt','source_origins','selection','path_map','config','profile','adaptation','placement','user','custom')
def guard(p):
    p=norm(p)
    if not p.startswith(PROJECT_NORM+'\\') or not p.startswith('d:\\') or not any(p.startswith(r+'\\') for r in ALLOWED_NORMS):raise ValueError('OUTSIDE_EXACT_AUTHORIZED_DESCENDANTS: '+p)
    cur=p;stop=norm(P.parent)
    while cur!=stop:
        attrs=a.K.GetFileAttributesW(a.lp(cur))
        if attrs==0xffffffff:raise OSError('ANCESTOR_UNREADABLE: '+cur)
        if attrs&0x400:raise ValueError('REPARSE_ANCESTOR: '+cur)
        cur=cur.rsplit('\\',1)[0]
    return p
def protected(p):
    p=norm(p)
    return any(p==q or p.startswith(q+'\\') for q in PROTECT)
def material(p):
    parts=set(norm(p).split('\\'));ext=Path(p).suffix.lower()
    if any('authoring' in x or 'workspace' in x or x.startswith('user-') or x.startswith('user_') for x in parts):return 'authoring/user workspace retained'
    if ext in MEDIA or parts&USERPARTS:return 'media/model/user-content protected'
    if 'node_modules' not in parts and not parts&{'cache','build-cache'}:
        n=Path(p).name.lower()
        if ext in {'.md','.json','.jsonl','.csv','.tsv','.txt','.log','.sha256'} and any(w in n for w in RECORDWORDS):return 'lightweight history record retained'
    return None
def prepare(batch,paths):
    dest=R/(batch+'_FILES.jsonl');assert not dest.exists(),'manifest already exists'
    chosen=[]
    for x in paths:
        p=x['path'];
        if not any(inside(p,r) and norm(p)!=norm(r) for r in ALLOWED):continue
        if not os.path.lexists(a.lp(p)):continue
        if not any(inside(p,q['path']) for q in chosen):chosen=[q for q in chosen if not inside(q['path'],p)]+[x]
    skips=[];stats=[];dirs=[];seen={};start=a.now()
    with dest.open('x',encoding='utf-8') as f:
        for ix,row in enumerate(chosen):
            root=guard(row['path']);todo=[root];count=0;logical=0;alloc=0
            while todo:
                d=todo.pop()
                if protected(d):skips.append(dict(path=d,reason='protected dependency/root'));continue
                st=os.lstat(a.lp(d))
                if st.st_file_attributes&0x400:skips.append(dict(path=d,reason='reparse not followed'));continue
                if stat.S_ISDIR(st.st_mode):
                    dirs.append(d)
                    try:es=list(a.entries(d))
                    except OSError as er:skips.append(dict(path=d,reason=str(er)));continue
                    for n,sz,al,attrs,fid in es:
                        q=os.path.join(d,n)
                        if attrs&0x400:skips.append(dict(path=q,reason='reparse not followed'));continue
                        if attrs&16:todo.append(q);continue
                        if protected(q):skips.append(dict(path=q,reason='protected dependency/file'));continue
                        why=material(q)
                        if why:skips.append(dict(path=q,reason=why));continue
                        z=os.lstat(a.lp(q));rec=[ix,os.path.relpath(q,root),sz,fid,z.st_mtime_ns,al]
                        f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n');count+=1;logical+=sz
                        if fid not in seen:seen[fid]=al;alloc+=al
                else:
                    if protected(d) or material(d):skips.append(dict(path=d,reason='protected file/material'));continue
                    ii=info(d);f.write(json.dumps([ix,'',ii['size'],ii['file_id'],st.st_mtime_ns,ii['allocation']],ensure_ascii=False)+'\n');count+=1;logical+=ii['size'];alloc+=ii['allocation'] or 0;seen.setdefault(ii['file_id'],ii['allocation'] or 0)
            stats.append(dict(path=root,files=count,logical_bytes=logical,first_owner_allocation_upper_bytes=alloc,basis=row.get('reason',row.get('basis',row.get('kind','')))))
    plan=dict(batch=batch,prepared_at=start,finished_at=a.now(),authorization='TASK.md latest explicit user deletion authorization; only approved historical software descendants',roots=stats,dirs=dirs,skips=skips,files=sum(x['files'] for x in stats),logical_bytes=sum(x['logical_bytes'] for x in stats),allocation_upper_bytes=sum(seen.values()),free_before=a.volume('D:\\')['free'],manifest=str(dest),manifest_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),state='PREPARED_NO_DELETION',no_reparse_following=True)
    save(batch+'_PLAN.json',plan);print(json.dumps({k:v for k,v in plan.items() if k not in ('dirs','skips','roots')},ensure_ascii=False),flush=True)
def execute(batch):
    plan=load(batch+'_PLAN.json');assert plan['state']=='PREPARED_NO_DELETION'
    assert not (R/(batch+'_RESULT.json')).exists(),'BATCH_REPLAY_GUARD'
    mf=Path(plan['manifest']);assert hashlib.sha256(mf.read_bytes()).hexdigest()==plan['manifest_sha256']
    if a.volume('D:\\')['free']>=70_000_000_000:print('TARGET_ALREADY_REACHED');return
    # Every absolute candidate was resolved and checked before the destructive pass.
    for r in plan['roots']:guard(r['path'])
    failures=[];removed=0;logical=0;started=a.now();before=a.volume('D:\\')['free'];partial=False;since_check=0;touched=set()
    intent=dict(batch=batch,at=started,manifest_sha256=plan['manifest_sha256'],free_before=before,roots=[r['path'] for r in plan['roots']],files=plan['files'],allocation_upper_bytes=plan['allocation_upper_bytes'],authorization='TASK.md sections 1/5/6; permanent deletion of explicit historical software files only')
    save(batch+'_DELETE_INTENT.json',intent)
    with mf.open(encoding='utf-8') as f:
        for line in f:
            ix,rel,size,fid,mtime,allocation=json.loads(line);root=plan['roots'][ix]['path']
            if rel and (os.path.isabs(rel) or '..' in Path(rel).parts):raise ValueError('UNSAFE_MANIFEST_RELATIVE_PATH')
            p=os.path.join(root,rel) if rel else root
            if not inside(p,root):raise ValueError('MANIFEST_ROOT_ESCAPE')
            try:
                guard(p)
                if protected(p) or material(p):raise ValueError('PROTECTION_CHANGED')
                st=os.lstat(a.lp(p))
                if st.st_file_attributes&0x400 or st.st_ino!=fid or st.st_size!=size or st.st_mtime_ns!=mtime:raise ValueError('CURRENT_IDENTITY_DRIFT')
                os.unlink(a.lp(p));removed+=1;logical+=size;since_check+=allocation or size
                par=os.path.dirname(p)
                while inside(par,root):
                    touched.add(par)
                    if norm(par)==norm(root):break
                    par=os.path.dirname(par)
            except (OSError,ValueError) as er:failures.append(dict(path=p,error=str(er)))
            if (removed and removed%1000==0) or since_check>=128*1024**2 or size>=64*1024**2:
                free=a.volume('D:\\')['free'];save(batch+'_PROGRESS.json',dict(at=a.now(),removed=removed,removed_logical=logical,free=free,failures=len(failures)))
                since_check=0
                if free>=70_000_000_000:partial=True;break
    # Only remove verified in-scope directories that became empty; links survive.
    rd=0
    if not partial and len(touched)<=1000:
        for d in sorted(touched,key=len,reverse=True):
            if protected(d):continue
            try:
                guard(d)
                z=os.lstat(a.lp(d))
                if not z.st_file_attributes&0x400:os.rmdir(a.lp(d));rd+=1
            except (OSError,ValueError):pass
    after=a.volume('D:\\')['free'];res=dict(batch=batch,started_at=started,finished_at=a.now(),state='STOPPED_TARGET_REACHED' if partial else 'BATCH_COMPLETE',removed_files=removed,removed_logical_bytes=logical,removed_empty_directories=rd,failures=failures,free_before=before,free_after=after,actual_free_change_bytes=after-before,minimum_reached=after>=60_000_000_000,ideal_reached=after>=70_000_000_000,retained_skips=len(plan['skips']),manifest=str(mf),manifest_sha256=plan['manifest_sha256'],no_links_removed=True,scope='only exact approved D project historical software paths; no recursive deletion helper')
    res['empty_directory_cleanup_deferred']=len(touched)>1000
    save(batch+'_RESULT.json',res);plan['state']=res['state'];save(batch+'_PLAN.json',plan);print(json.dumps({k:v for k,v in res.items() if k!='failures'},ensure_ascii=False),flush=True)
if __name__=='__main__':
    cmd,batch=sys.argv[1:3]
    if cmd=='prepare':prepare(batch,load(sys.argv[3]))
    elif cmd=='execute':execute(batch)
