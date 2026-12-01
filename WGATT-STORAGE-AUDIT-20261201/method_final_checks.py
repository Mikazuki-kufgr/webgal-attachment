import json,csv,os,ctypes as c
from pathlib import Path
import audit_native as a
O=a.OUT
s=json.loads((O/'METADATA_SUMMARY.json').read_text(encoding='utf-8-sig'));gs=json.loads((O/'HARDLINK_GROUPS.json').read_text(encoding='utf-8-sig'));bs=list(csv.DictReader((O/'DIRECTORY_STATS.csv').open(encoding='utf-8-sig')))
for b in bs:
 for k in ['files','path_logical','unique_first_logical','unique_first_allocation','allocation_unknown']:b[k]=int(b[k])
checks={}
checks['sum_bucket_files']=sum(x['files'] for x in bs)==s['files']
checks['sum_bucket_path_logical']=sum(x['path_logical'] for x in bs)==s['path_logical']
checks['sum_bucket_unique_logical']=sum(x['unique_first_logical'] for x in bs)==s['unique_logical']
checks['sum_bucket_allocation']=sum(x['unique_first_allocation'] for x in bs)==s['known_allocation']
checks['sum_bucket_unknown']=sum(x['allocation_unknown'] for x in bs)==s['unknown_allocation_objects']
checks['all_bucket_nonnegative']=all(all(x[k]>=0 for k in ['files','path_logical','unique_first_logical','unique_first_allocation','allocation_unknown']) for x in bs)
checks['all_bucket_unique_le_path']=all(x['unique_first_logical']<=x['path_logical'] for x in bs)
checks['hardlink_group_count']=len(gs)==s['hardlink_groups']
checks['unique_object_count']=s['files']-sum(len(g['paths'])-1 for g in gs)==s['unique_objects']
checks['hardlink_byte_overcount']=sum(g['logical']*(len(g['paths'])-1) for g in gs)==s['hardlink_path_overcount']==s['path_logical']-s['unique_logical']
checks['no_duplicate_group_identity']=len({(g['volume'],g['file_id']) for g in gs})==len(gs)
checks['all_groups_single_drive']=all(len({p[0].upper() for p in g['paths']})==1 for g in gs)
serials={d:a.volume(d+':\\')['serial'] for d in ['D','S']}
checks['all_group_volume_identities']=all(g['volume']==serials[g['paths'][0][0].upper()] for g in gs)
allpaths=[p for g in gs for p in g['paths']]
checks['all_group_paths_once']=len(set(allpaths))==len(allpaths)
perroot={}
for name,r in s['roots'].items():
 br=[b for b in bs if b['root']==name]
 perroot[name]={k:sum(b[k] for b in br)==r[k] for k in ['files','path_logical','unique_first_logical','unique_first_allocation','allocation_unknown']}
checks['per_root_reconciliation']=all(all(v.values()) for v in perroot.values())
large=list(csv.DictReader((O/'LARGEST_FILES.csv').open(encoding='utf-8-sig')))
m=max((r for r in large if Path(r['path']).suffix.lower()=='.mov'),key=lambda r:int(r['logical']))
class STD(c.Structure):_fields_=[('allocation',c.c_longlong),('eof',c.c_longlong),('links',a.w.DWORD),('delete',a.w.BOOLEAN),('directory',a.w.BOOLEAN)]
a.K.GetFileInformationByHandleEx.argtypes=[a.w.HANDLE,c.c_int,c.c_void_p,a.w.DWORD]
p=Path(m['path']);st=os.stat(a.lp(p),follow_symlinks=False);ent=next(x for x in a.entries(str(p.parent)) if x[0]==p.name)
h=a.K.CreateFileW(a.lp(p),0x80,7,None,3,0,None)
if h==c.c_void_p(-1).value:raise OSError(c.get_last_error(),str(p))
try:
 z=STD()
 if not a.K.GetFileInformationByHandleEx(h,1,c.byref(z),c.sizeof(z)):raise OSError(c.get_last_error(),str(p))
finally:a.K.CloseHandle(h)
sample=dict(path=str(p),scan_logical=int(m['logical']),scan_allocation=int(m['allocation']),nt_logical=ent[1],nt_allocation=ent[2],nt_file_id=ent[4],stat_logical=st.st_size,stat_file_id=st.st_ino,handle_logical=z.eof,handle_allocation=z.allocation,handle_links=z.links,scan_identity=m['identity'])
checks['global_largest_mov_size']=int(m['logical'])==ent[1]==st.st_size==z.eof
checks['global_largest_mov_allocation']=int(m['allocation'])==ent[2]==z.allocation
checks['global_largest_mov_id']=ent[4]==st.st_ino and m['identity']==serials[str(p)[0]]+':'+str(st.st_ino)
res=dict(at=a.now(),checks=checks,all_pass=all(checks.values()),bucket_count=len(bs),hardlink_groups=len(gs),hardlink_paths=len(allpaths),per_root_checks=perroot,global_largest_mov=sample,limits='Only existing summary/buckets/groups metadata plus one MOV and parent directory queried; no full rescan. Ranking covers scan roots and top-500 largest table, not all computer media.')
(O/'METHOD_FINAL_INVARIANTS.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(res,ensure_ascii=True))
