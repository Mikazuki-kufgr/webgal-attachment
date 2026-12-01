import os,json,sys,time,subprocess,datetime
from pathlib import Path
OUT=Path(__file__).resolve().parent

def meta(p):
    s=os.lstat(p)
    return {'path':p,'name':os.path.basename(p),'size':s.st_size,'is_directory':bool(s.st_file_attributes&16),'attributes':s.st_file_attributes,'is_reparse':bool(s.st_file_attributes&1024),'mtime_ns':s.st_mtime_ns,'link_target':os.readlink(p) if s.st_file_attributes&1024 else None}

if len(sys.argv)>1:
    p=sys.argv[1]; deep=sys.argv[2]=='direct'; start=time.monotonic()
    result={'path':p,'root':None,'direct_children':[],'scope':'root_and_direct_children' if deep else 'root_metadata_only'}
    try:
        result['root']=meta(p)
        if deep and result['root']['is_directory'] and not result['root']['is_reparse']:
            with os.scandir(p) as entries:
                for e in entries:
                    try:result['direct_children'].append(meta(e.path))
                    except OSError as ex:
                        result['error']=str(ex);result['status']='STOPPED_ON_FIRST_ERROR';break
        result.setdefault('status','PASS_METADATA_ONLY')
    except OSError as ex:result.update(status='SKIPPED_ON_FIRST_ERROR',error=str(ex))
    result['elapsed_seconds']=time.monotonic()-start
    print(json.dumps(result,ensure_ascii=True));sys.exit()

facts=json.loads((OUT/'evidence_facts.json').read_text(encoding='utf-8-sig'))
direct=set(facts['historical_E_exact_roots'][:4])
# The first four historical groups are the four project-exclusive roots.
paths=facts['historical_E_exact_roots']+[r'C:\Live2D_Cache',r'D:\AI\CodexJobs\WebGAL_Shared_Media_Library']
results=[]
for p in paths:
    start=time.monotonic()
    try:
        c=subprocess.run([sys.executable,str(Path(__file__).resolve()),p,'direct' if p in direct else 'root'],capture_output=True,text=True,encoding='ascii',timeout=5)
        results.append(json.loads(c.stdout) if c.returncode==0 else {'path':p,'status':'SKIPPED_PROCESS_ERROR','stderr':c.stderr})
    except subprocess.TimeoutExpired:results.append({'path':p,'status':'SKIPPED_AFTER_5_SECONDS','elapsed_seconds':time.monotonic()-start,'retry':False})
data={'at':datetime.datetime.now().astimezone().isoformat(),'method':'One child process per exact root; maximum 5 seconds each, no retries, lstat and direct scandir metadata only; no reparse traversal or content reads','results':results,'shared_library':{'path':r'D:\AI\CodexJobs\WebGAL_Shared_Media_Library','reported_items':259913,'reported_logical_bytes':10475861889,'source':'README.md read 2026-12-01','current_fresh_tree_measurement':False,'ownership':'Cross-project shared library; total excluded from Attachment-exclusive footprint and retirement estimates'},'C_Live2D_Cache':'Root metadata only, ownership unconfirmed, no contents enumerated'}
(OUT/'E_BOUNDED_METADATA.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'path':r['path'],'status':r['status'],'direct_children':len(r.get('direct_children',[])),'elapsed_seconds':r.get('elapsed_seconds')} for r in results],ensure_ascii=True))
