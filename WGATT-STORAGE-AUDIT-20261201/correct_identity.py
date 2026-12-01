import audit_native as a
import json,csv,os,ctypes as c
from pathlib import Path
O=a.OUT
def load(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
class Standard(c.Structure):_fields_=[('AllocationSize',c.c_longlong),('EndOfFile',c.c_longlong),('NumberOfLinks',c.c_ulong),('DeletePending',c.c_ubyte),('Directory',c.c_ubyte)]
a.K.GetFileInformationByHandleEx.argtypes=[a.w.HANDLE,c.c_int,c.c_void_p,a.w.DWORD]
def info(p):
    st=os.stat(a.lp(p),follow_symlinks=False)
    h=a.K.CreateFileW(a.lp(p),0x80,7,None,3,0x02200000,None)
    if h==c.c_void_p(-1).value:raise OSError(c.get_last_error(),p)
    z=Standard()
    try:
        if not a.K.GetFileInformationByHandleEx(h,1,c.byref(z),c.sizeof(z)):raise OSError(c.get_last_error(),p)
    finally:a.K.CloseHandle(h)
    return dict(size=st.st_size,allocation=None if st.st_file_attributes&(0x200|0x800) else z.AllocationSize,links=z.NumberOfLinks,file_id=st.st_ino,attrs=st.st_file_attributes)
def main():
    s=load('METADATA_SUMMARY.json');groups=load('HARDLINK_GROUPS.json');vols={d:a.volume(d+':\\') for d in 'CDEFS'}
    rows=list(csv.DictReader((O/'DIRECTORY_STATS.csv').open(encoding='utf-8-sig')))
    for b in rows:
        for k in ('files','path_logical','unique_first_logical','unique_first_allocation','allocation_unknown'):b[k]=int(b[k])
    bmap={(b['root'],b['group']):b for b in rows};roots=s['roots']
    def place(p):
        for key,r in roots.items():
            root=r['root']
            if p.lower().startswith(root.lower()+'\\'):return key,a.group(os.path.relpath(p,root))
        raise ValueError(p)
    corrected=[];split=0;checks=[]
    for g in groups:
        by={}
        for p in g['paths']:by.setdefault(p[:1].upper(),[]).append(p)
        if len(by)>1:
            split+=len(by)-1
            bk=bmap[place(g['paths'][0])];bk['unique_first_logical']-=g['logical']
            if g['allocation'] is None:bk['allocation_unknown']-=1
            else:bk['unique_first_allocation']-=g['allocation']
        for drive,paths in by.items():
            if len(by)>1:
                i=info(paths[0]);bk=bmap[place(paths[0])];bk['unique_first_logical']+=i['size']
                if i['allocation'] is None:bk['allocation_unknown']+=1
                else:bk['unique_first_allocation']+=i['allocation']
            else:i=dict(size=g['logical'],allocation=g['allocation'])
            if len(paths)>1:corrected.append(dict(volume=vols[drive]['serial'],drive=drive,file_id=g['file_id'],logical=i['size'],allocation=i['allocation'],paths=paths,groups=list({x[0]+'|'+x[1] for x in map(place,paths)})))
    before={k:s[k] for k in ('unique_objects','unique_logical','known_allocation','unknown_allocation_objects','hardlink_groups','hardlink_path_overcount')}
    for key,r in roots.items():
        br=[b for b in rows if b['root']==key]
        r['unique_first_logical']=sum(b['unique_first_logical'] for b in br);r['unique_first_allocation']=sum(b['unique_first_allocation'] for b in br);r['allocation_unknown']=sum(b['allocation_unknown'] for b in br)
    s.update(unique_objects=s['unique_objects']+split,unique_logical=sum(b['unique_first_logical'] for b in rows),known_allocation=sum(b['unique_first_allocation'] for b in rows),unknown_allocation_objects=sum(b['allocation_unknown'] for b in rows),hardlink_groups=len(corrected),hardlink_path_overcount=sum(g['logical']*(len(g['paths'])-1) for g in corrected),identity_correction='VOLUME_IDENTITY_CORRECTION.json',corrected_at=a.now())
    assert s['path_logical']-s['unique_logical']==s['hardlink_path_overcount']
    assert all(b['unique_first_logical']>=0 and b['unique_first_allocation']>=0 for b in rows)
    largest=list(csv.DictReader((O/'LARGEST_FILES.csv').open(encoding='utf-8-sig')))
    for r in largest:
        st=os.stat(a.lp(r['path']),follow_symlinks=False);r['identity']=vols[r['path'][0].upper()]['serial']+':'+str(st.st_ino)
    a.csvout('DIRECTORY_STATS.csv',rows);a.csvout('LARGEST_FILES.csv',largest)
    (O/'HARDLINK_GROUPS.json').write_text(json.dumps(corrected,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    a.writejson('METADATA_SUMMARY.json',s);a.writejson('VOLUMES_CURRENT.json',vols)
    a.writejson('VOLUME_IDENTITY_CORRECTION.json',dict(at=a.now(),reason='First scan passed drive letters without colon to volume API. Directory sizes/IDs correct; volume keys were zero. Only same-ID groups can be affected. Split each group by actual volume; current standard metadata remeasured one representative per volume, then rebuilt all unique counters and bucket allocation. No full tree rescan.',cross_volume_extra_objects=split,before=before,after={k:s[k] for k in before},path_minus_unique_equals_duplicate_overcount=True,all_bucket_counts_nonnegative=True))
    print(json.dumps(s,ensure_ascii=False))
if __name__=='__main__':main()
