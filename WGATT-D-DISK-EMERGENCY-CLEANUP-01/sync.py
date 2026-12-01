import sys,json,re,hashlib,csv
from pathlib import Path
from datetime import datetime,timezone,timedelta
R=Path(__file__).resolve().parent;P=R.parents[2]
sys.path.insert(0,str(P/'deliveries/WGATT-STORAGE-AUDIT-20261201'))
import audit_native as a
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
final=len(sys.argv)>1 and sys.argv[1]=='final';now=datetime.now(timezone(timedelta(hours=8)));iso=now.isoformat(timespec='seconds');rev='CURRENT-'+now.strftime('%Y%m%d%H%M%S')+'-D-DISK-EMERGENCY-CLEANUP';human=now.strftime('%Y-%m-%d %H:%M:%S %z');human=human[:-2]+':'+human[-2:]
results=[load(p) for p in sorted(R.glob('BATCH_*_RESULT.json'))];free=a.volume('D:\\')['free'];start=load(R/'START_STATE.json');removed=sum(x['removed_files'] for x in results);logical=sum(x['removed_logical_bytes'] for x in results);actual=sum(x['actual_free_change_bytes'] for x in results);minimum=free>=60_000_000_000;ideal=free>=70_000_000_000
active=[]
for ip in sorted(R.glob('BATCH_*_DELETE_INTENT.json')):
    bn=ip.name.replace('_DELETE_INTENT.json','')
    if not (R/(bn+'_RESULT.json')).exists():active.append(dict(batch=bn,progress=load(R/(bn+'_PROGRESS.json')) if (R/(bn+'_PROGRESS.json')).exists() else None))
state='IDEAL_TARGET_REACHED' if final and ideal else 'MINIMUM_TARGET_REACHED_STOPPED_SAFE' if final and minimum else 'SAFE_CANDIDATES_EXHAUSTED_BELOW_TARGET' if final else 'IN_PROGRESS'
affected=[]
for result in results:
    plan=load(R/(result['batch']+'_PLAN.json'))
    for x in plan['roots']:
        if x['files']:affected.append(x['path'])
summary=dict(taskId='WGATT-D-DISK-EMERGENCY-CLEANUP-01',status=state,at=iso,baselineFreeBytes=start['freeBytes'],finalOrCurrentFreeBytes=free,minimumFreeBytes=60000000000,idealFreeBytes=70000000000,minimumReached=minimum,idealReached=ideal,removedFiles=removed,removedLogicalBytes=logical,sumBatchFreeChangesBytes=actual,totalObservedFreeChangeSinceBaselineBytes=free-start['freeBytes'],measurement='D volume free-space observations; other concurrent writes mean change is not an exclusive attribution of reclaimed bytes',batches=results,invalidatedAuditPrefixes=sorted(set(affected)),auditSnapshot='deliveries/WGATT-STORAGE-AUDIT-20261201',protectedDependencies='PROTECTED_DEPENDENCIES.json',uniqueMaterialsAndMediaPreserved=True,noBuildOrInstall=True,noGUIOrServer=True,noOtherVolumeWrites=True,unhandledMixedScopes='Per PLAN skips plus original source trees, user games/media/model/Profile/artwork, protected node_modules closure and unconfirmed mixed directories',next='No automatic final sealing; user may install software.' if final else 'Continue only current-preflighted in-scope safe candidates; read actual free after each batch; stop at target.')
save(R/'RESULT.json',summary)
summary['activeBatches']=active;save(R/'RESULT.json',summary)
message=f"WGATT-D-DISK-EMERGENCY-CLEANUP-01 / {state}：已完成{len(results)}批，永久删除{removed:,}个旧软件文件/{logical:,}逻辑字节；D当前实际空闲{free:,}B（{free/1e9:.2f}GB/{free/2**30:.2f}GiB），最低60GB={'达到' if minimum else '未达到'}、理想70GB={'达到' if ideal else '未达到'}。各批实际空闲变化见RESULT.json；同期其他写入不可归本任务。最新候选/两安装补丁/完整间接依赖、三宿主六最终ZIP、早期纪念ZIP、用户资料/模型/媒体保护。无构建/安装/GUI/跨盘迁移。证据00_CURRENT/records/WGATT-D-DISK-EMERGENCY-CLEANUP-01/README.md与RESULT.json。"
message+=' 下一步：本轮收口，用户安装其他软件；若以后继续清理需新范围，Sol6.1 medium先10–20分钟定向评估，未自动开始。' if final else ' 下一步：继续指定历史软件的安全兄弟目录，Sol6.1 medium，5–10分钟暂估；达到目标立即停。'
if active:message+=' 执行中批次：'+','.join(x['batch'] for x in active)+'；中间进度见各PROGRESS，完成批次数/删除量不含执行中批次。'
for rel in ['CURRENT.md','records/ISSUE_LEDGER.md','records/CHANGELOG.md']:
    f=P/'00_CURRENT'/rel;t=f.read_text(encoding='utf-8-sig');t=re.sub(r'状态修订：`[^`]+`','状态修订：`'+rev+'`',t,count=1);t=re.sub(r'更新时间：`[^`]+`','更新时间：`'+human+'`',t,count=1)
    if rel=='CURRENT.md':t=re.sub(r'<!-- D-EMERGENCY-BEGIN -->[\s\S]*?<!-- D-EMERGENCY-END -->','<!-- D-EMERGENCY-BEGIN -->\n'+message+'\n<!-- D-EMERGENCY-END -->',t,count=1)
    else:at=t.find('\n\n');t=t[:at]+'\n\n'+iso+' / '+message+t[at:]
    f.write_text(t,encoding='utf-8')
f=P/'00_CURRENT/TASK_STATE.json';s=load(f);s.update(stateRevision=rev,updatedAt=iso,state=state,taskCompleted=final,nextAction=summary['next']);s['dDiskEmergencyCleanup20261201'].update(status=state,at=iso,currentFreeBytes=free,removedFiles=removed,removedLogicalBytes=logical,batchesCompleted=len(results),report='00_CURRENT/records/WGATT-D-DISK-EMERGENCY-CLEANUP-01/README.md',result='00_CURRENT/records/WGATT-D-DISK-EMERGENCY-CLEANUP-01/RESULT.json',minimumReached=minimum,idealReached=ideal,next=summary['next']);save(f,s)
# Historical audit numbers remain a dated snapshot. Register exact later changes.
A=P/'deliveries/WGATT-STORAGE-AUDIT-20261201';save(A/'POST_AUDIT_CHANGE_REGISTER.json',dict(at=iso,taskId=summary['taskId'],status=state,receipt=str(R/'RESULT.json'),oldTotalsAreCurrent=False,invalidatedPrefixes=sorted(set(affected)),removedFiles=removed,removedPathLogicalBytes=logical,currentDVolumeFreeBytes=free,method='Reuse exact per-batch file manifests and results; no all-disk or project rescan; old whole-root numbers must not be reused as current'))
f=A/'AUDIT_SUMMARY.json';au=load(f);au['post_audit_changes']=dict(at=iso,register='POST_AUDIT_CHANGE_REGISTER.json',originalTotalsAreHistorical=True,latestCleanupReceipt=str(R/'RESULT.json'));save(f,au)
f=A/'README.md';t=f.read_text(encoding='utf-8');notice='<!-- LATER-CHANGE-BEGIN -->\n> 后续现场已变化：D盘应急清理正在执行/已收口。原文数字为18:23审计快照，不能当当前待删清单。当前变更以 POST_AUDIT_CHANGE_REGISTER.json 和 00_CURRENT/records/WGATT-D-DISK-EMERGENCY-CLEANUP-01/RESULT.json 为准。\n<!-- LATER-CHANGE-END -->\n\n'
if '<!-- LATER-CHANGE-BEGIN -->' not in t:t=t.split('\n',1)[0]+'\n\n'+notice+t.split('\n',1)[1]
f.write_text(t,encoding='utf-8')
text='# D盘应急空间释放记录\n\n'+message+'\n\n| 批次 | 删除文件 | 删除逻辑GB | 批前空闲GB | 批后空闲GB | 实际差值GB |\n|---|---:|---:|---:|---:|---:|\n'
for x in results:text+=f"| {x['batch']} | {x['removed_files']} | {x['removed_logical_bytes']/1e9:.3f} | {x['free_before']/1e9:.3f} | {x['free_after']/1e9:.3f} | {x['actual_free_change_bytes']/1e9:.3f} |\n"
text+='\n每批 *_SELECTION、*_PLAN、*_FILES.jsonl（根索引+相对路径+FileID/size/mtime）、*_DELETE_INTENT、*_RESULT 可复核精确删除路径和失败/保留。有失败或部分完成时按RESULT排除，不能把所有计划项视为已删除。未跟随或移除任何重解析链接；空目录仅对受检普通目录rmdir。\n\n保护范围见 PROTECTED_DEPENDENCIES.json（2155个实际目标）及PRIORITY1_PLAN的六最终ZIP、PRIORITY23_PLAN的纪念包。各PLAN列素材/知识记录与依赖跳过项；高风险和未确认混合根保持原位。FIRST-USABLE-RC3.1纪念包代表最早可用时代定稿，不冒称为最早POC源；POC1小型记录亦保留。\n\n本轮用户最新决定：不再默认保留各代完整运行环境；旧宿主最终六ZIP及轻记录暂留，不要求旧展开SOURCE/INSTALL也完整。最新候选/安装修复/真实依赖/用户素材/独立研究不随历史环境退役。视频及生产资料暂留，本轮不压缩、网盘上传或最终封装。\n'
(R/'README.md').write_text(text,encoding='utf-8')
print(json.dumps(dict(status=state,batches=len(results),free=free,removed=removed,logical=logical),ensure_ascii=False))
