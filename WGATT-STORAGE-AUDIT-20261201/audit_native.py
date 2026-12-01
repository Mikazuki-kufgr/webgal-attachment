"""Read-only Windows metadata audit. Writes only within this delivery directory.
Directory enumeration supplies NTFS file IDs and allocation; no file payload reads.
"""
import os, sys, ctypes as c, struct, json, csv, time, heapq
from ctypes import wintypes as w
from pathlib import Path
from datetime import datetime, timezone, timedelta
OUT=Path(__file__).resolve().parent
K=c.WinDLL('kernel32',use_last_error=True); N=c.WinDLL('ntdll')
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE
K.CloseHandle.argtypes=[w.HANDLE]
class IOS(c.Structure): _fields_=[('Status',c.c_void_p),('Information',c.c_size_t)]
N.NtQueryDirectoryFile.argtypes=[w.HANDLE,w.HANDLE,c.c_void_p,c.c_void_p,c.POINTER(IOS),c.c_void_p,w.ULONG,c.c_int,w.BOOLEAN,c.c_void_p,w.BOOLEAN]
N.NtQueryDirectoryFile.restype=c.c_long
K.GetVolumeInformationW.argtypes=[w.LPCWSTR,w.LPWSTR,w.DWORD,c.POINTER(w.DWORD),c.POINTER(w.DWORD),c.POINTER(w.DWORD),w.LPWSTR,w.DWORD]
K.GetDiskFreeSpaceExW.argtypes=[w.LPCWSTR,c.POINTER(c.c_ulonglong),c.POINTER(c.c_ulonglong),c.POINTER(c.c_ulonglong)]
def now(): return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
def lp(p): return '\\\\?\\'+str(p) if not str(p).startswith('\\\\?\\') else str(p)
def volume(d):
    label=c.create_unicode_buffer(261);fs=c.create_unicode_buffer(261);serial=w.DWORD();mx=w.DWORD();flags=w.DWORD()
    ok=K.GetVolumeInformationW(d,label,261,c.byref(serial),c.byref(mx),c.byref(flags),fs,261)
    free=c.c_ulonglong();total=c.c_ulonglong();fullfree=c.c_ulonglong();ok2=K.GetDiskFreeSpaceExW(d,c.byref(free),c.byref(total),c.byref(fullfree))
    return dict(drive=d,label=label.value,filesystem=fs.value,serial=f'{serial.value:08X}',total=total.value if ok2 else None,free=fullfree.value if ok2 else None,volume_ok=bool(ok),space_ok=bool(ok2),error=c.get_last_error() if not ok else None)
def entries(p):
    h=K.CreateFileW(lp(p),0x100001,7,None,3,0x02200000,None)
    if h==c.c_void_p(-1).value: raise OSError(c.get_last_error(),'CreateFile directory',p)
    buf=c.create_string_buffer(65536);io=IOS();restart=True
    try:
        while True:
            status=N.NtQueryDirectoryFile(h,None,None,None,c.byref(io),buf,len(buf),37,False,None,restart);restart=False
            if status==-2147483642: break
            if status<0: raise OSError(hex(status&0xffffffff),'NtQueryDirectoryFile',p)
            if not io.Information: break
            off=0
            while True:
                nex=struct.unpack_from('<I',buf,off)[0]; size,alloc,attrs,nlen=struct.unpack_from('<qqII',buf,off+40)
                ident=struct.unpack_from('<Q',buf,off+96)[0];name=buf.raw[off+104:off+104+nlen].decode('utf-16-le')
                if name not in ('.','..'): yield name,size,alloc,attrs,ident
                if not nex:break
                off+=nex
    finally:K.CloseHandle(h)
def writejson(name,x): (OUT/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def csvout(name,rows):
    if not rows:return
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def probe():
    rows=list(entries(str(OUT)))
    vals=[]
    for name,size,alloc,attrs,ident in rows[:12]:
        s=os.stat(OUT/name,follow_symlinks=False)
        vals.append(dict(name=name,size=size,stat_size=s.st_size,id=ident,stat_id=s.st_ino,allocation=alloc,attrs=attrs,size_match=(bool(attrs&16) or size==s.st_size),id_match=ident==s.st_ino))
    writejson('NATIVE_PROBE.json',dict(at=now(),volume=volume('D:\\'),rows=vals))
    print(json.dumps(vals,ensure_ascii=False))
def group(rel):
    a=rel.split('\\')[:-1]
    if not a:return '(root-files)'
    n=2
    if a[0].lower() in ('90_archive',):n=3
    return '\\'.join(a[:n])
def scan(roots):
    start=now();t=time.monotonic();vols={d:volume(d+':\\') for d in 'CDEFS'};writejson('VOLUMES_START.json',vols)
    objs={};buckets={};links=[];errors=[];largest=[];ext={};mods={};rootstats={};dirs=0;files=0;offline=[]
    excludes=[str(OUT).lower()]
    def bucket(key):return buckets.setdefault(key,dict(files=0,path_logical=0,unique_first_logical=0,unique_first_allocation=0,allocation_unknown=0))
    for label,root,scope in roots:
        root=os.path.abspath(root);r=vols.get(root[:1],{});serial=r.get('serial',root[:2]);rs=dict(root=root,scope=scope,files=0,path_logical=0,unique_first_logical=0,unique_first_allocation=0,reparse=0,errors=0);rootstats[label]=rs
        if not os.path.exists(root):rs['missing']=True;continue
        todo=[root]
        while todo:
            path=todo.pop()
            if path.lower() in excludes:continue
            try:
                for name,size,alloc,attrs,fid in entries(path):
                    p=os.path.join(path,name);rel=os.path.relpath(p,root)
                    if attrs&0x400:
                        try:target=os.readlink(p)
                        except OSError as e:target=str(e)
                        links.append(dict(path=p,target=target,root=label,attrs=attrs));rs['reparse']+=1;continue
                    if attrs&16:todo.append(p);continue
                    if attrs&0x1000:offline.append(dict(path=p,size=size));continue
                    g=group(rel);key=(label,g);b=bucket(key);b['files']+=1;b['path_logical']+=size;rs['files']+=1;rs['path_logical']+=size;files+=1
                    extn=os.path.splitext(name)[1].lower() or '(none)';eb=ext.setdefault((label,extn),[0,0]);eb[0]+=1;eb[1]+=size
                    ident=(serial,fid) if fid else (label,rel)
                    obj=objs.get(ident)
                    if obj is None:
                        known=not bool(attrs&(0x200|0x800))
                        obj=[size,alloc if known else None,[(label,g,p)],attrs];objs[ident]=obj
                        b['unique_first_logical']+=size;rs['unique_first_logical']+=size
                        if known:b['unique_first_allocation']+=alloc;rs['unique_first_allocation']+=alloc
                        else:b['allocation_unknown']+=1
                    else:obj[2].append((label,g,p))
                    if 'node_modules' in rel.lower().split('\\'):
                        parts=rel.split('\\');ix=next(i for i,x in enumerate(parts) if x.lower()=='node_modules');m=os.path.join(root,*parts[:ix+1]);mb=mods.setdefault(m,[0,0]);mb[0]+=1;mb[1]+=size
                    if size>=16*1024**2:
                        heapq.heappush(largest,(size,p,alloc,attrs,str(ident)))
                        if len(largest)>500:heapq.heappop(largest)
                dirs+=1
            except OSError as e:errors.append(dict(path=path,error=str(e)));rs['errors']+=1
            if dirs%3000==0:print(json.dumps(dict(at=now(),dirs=dirs,files=files,root=label,seconds=round(time.monotonic()-t,1))),flush=True)
        print(json.dumps(dict(root_done=label,stats=rs,seconds=round(time.monotonic()-t,1))),flush=True)
    brows=[dict(root=k[0],group=k[1],**v) for k,v in buckets.items()]
    dup=[dict(volume=k[0],file_id=k[1],logical=v[0],allocation=v[1],paths=[x[2] for x in v[2]],groups=list({x[0]+'|'+x[1] for x in v[2]})) for k,v in objs.items() if len(v[2])>1]
    shared=sum(x['logical']*(len(x['paths'])-1) for x in dup)
    summary=dict(start=start,end=now(),seconds=round(time.monotonic()-t,2),roots=rootstats,files=files,directories=dirs,unique_objects=len(objs),path_logical=sum(v['path_logical'] for v in rootstats.values()),unique_logical=sum(v[0] for v in objs.values()),known_allocation=sum(v[1] for v in objs.values() if v[1] is not None),unknown_allocation_objects=sum(v[1] is None for v in objs.values()),hardlink_path_overcount=shared,hardlink_groups=len(dup),reparse=len(links),errors=len(errors),offline_files_skipped=len(offline),physical_scope='default stream allocation; excludes ADS, directory/MFT/volume metadata; compressed/sparse unknown; no atomic snapshot',output_excluded=str(OUT))
    csvout('DIRECTORY_STATS.csv',sorted(brows,key=lambda x:-x['path_logical']));csvout('LARGEST_FILES.csv',[dict(logical=x[0],path=x[1],allocation=x[2],attributes=x[3],identity=x[4]) for x in sorted(largest,reverse=True)])
    csvout('EXTENSION_STATS.csv',[dict(root=k[0],extension=k[1],files=v[0],logical=v[1]) for k,v in ext.items()]);csvout('NODE_MODULES.csv',[dict(path=k,files=v[0],logical=v[1]) for k,v in sorted(mods.items(),key=lambda x:-x[1][1])])
    writejson('HARDLINK_GROUPS.json',dup);writejson('LINKS.json',links);writejson('SCAN_ERRORS.json',errors);writejson('OFFLINE_SKIPS.json',offline);writejson('METADATA_SUMMARY.json',summary);writejson('VOLUMES_END.json',{d:volume(d+':\\') for d in 'CDEFS'});print(json.dumps(summary,ensure_ascii=False),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='probe':probe()
    elif sys.argv[1]=='scan':scan(json.loads((OUT/'SCAN_ROOTS.json').read_text(encoding='utf-8-sig')))
