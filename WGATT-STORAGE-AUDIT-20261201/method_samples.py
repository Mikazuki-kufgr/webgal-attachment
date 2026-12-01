import os,ctypes as c,json,struct
from ctypes import wintypes as w
from pathlib import Path
import audit_native as a
K=a.K
class STD(c.Structure): _fields_=[('allocation',c.c_longlong),('eof',c.c_longlong),('links',w.DWORD),('delete',w.BOOLEAN),('directory',w.BOOLEAN)]
class BHI(c.Structure): _fields_=[('attrs',w.DWORD),('created',w.FILETIME),('accessed',w.FILETIME),('written',w.FILETIME),('serial',w.DWORD),('sizehi',w.DWORD),('sizelo',w.DWORD),('links',w.DWORD),('idhi',w.DWORD),('idlo',w.DWORD)]
K.GetFileInformationByHandleEx.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD];K.GetFileInformationByHandleEx.restype=w.BOOL
K.GetFileInformationByHandle.argtypes=[w.HANDLE,c.POINTER(BHI)];K.GetFileInformationByHandle.restype=w.BOOL
r=Path(r'D:\AI\CodexJobs\WebGAL_Attachment');s=Path(r'S:\WebGAL_Attachment_Public_Beta_Video_Complete_20261114')
pr=s/'01_Premiere工程/插件公测正式'
mov=max(pr.glob('*.mov'),key=lambda p:p.stat().st_size)
small=s/'00_入口与校验/打开这里_20261126.md'
alias=s/'04_既有S资料/公测视频工作区转存-20261018/WV/out/末尾爱音讲解-透明背景.mov'
target=s/'02_直接使用素材/原S来源/公测视频工作区转存-20261018/WV/out/末尾爱音讲解-透明背景.mov'
paths=[r/'PROJECT_CONTEXT.md',small,mov,alias,target]
res=[]
for p in paths:
 st=p.stat(); ent=next(x for x in a.entries(str(p.parent)) if x[0]==p.name)
 h=K.CreateFileW(a.lp(p),0x80,7,None,3,0,None)
 if h==c.c_void_p(-1).value: raise OSError(c.get_last_error(),str(p))
 try:
  std=STD();bi=BHI()
  if not K.GetFileInformationByHandleEx(h,1,c.byref(std),c.sizeof(std)):raise OSError(c.get_last_error())
  if not K.GetFileInformationByHandle(h,c.byref(bi)):raise OSError(c.get_last_error())
  ident=(bi.idhi<<32)|bi.idlo
  res.append(dict(path=str(p),nt_size=ent[1],nt_allocation=ent[2],nt_file_id=ent[4],stat_size=st.st_size,stat_file_id=st.st_ino,handle_size=std.eof,handle_allocation=std.allocation,handle_file_id=ident,handle_volume_serial=f'{bi.serial:08X}',hardlink_count=std.links,size_pass=ent[1]==st.st_size==std.eof,allocation_pass=ent[2]==std.allocation,id_pass=ent[4]==st.st_ino==ident))
 finally:K.CloseHandle(h)
class DIR(c.Structure):
 _fields_=[('NextEntryOffset',w.ULONG),('FileIndex',w.ULONG),('CreationTime',c.c_longlong),('LastAccessTime',c.c_longlong),('LastWriteTime',c.c_longlong),('ChangeTime',c.c_longlong),('EndOfFile',c.c_longlong),('AllocationSize',c.c_longlong),('FileAttributes',w.ULONG),('FileNameLength',w.ULONG),('EaSize',w.ULONG),('ShortNameLength',c.c_ubyte),('ShortName',c.c_wchar*12),('FileId',c.c_longlong),('FileName',c.c_wchar*1)]
offsets={n:getattr(DIR,n).offset for n,_ in DIR._fields_}
obj=dict(at=a.now(),method='existing files only; no payload reads, no file creation outside audit output; max MOV is max immediate Premiere master directory, not all-project claim',volumes={x:a.volume(x+':\\') for x in ['D','S']},offsets=offsets,standard_info_struct_size=c.sizeof(STD),rows=res,hardlink_pair_same= res[-1]['handle_file_id']==res[-2]['handle_file_id'] and res[-1]['handle_volume_serial']==res[-2]['handle_volume_serial'])
(a.OUT/'METHOD_SAMPLES.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(obj,ensure_ascii=False))
