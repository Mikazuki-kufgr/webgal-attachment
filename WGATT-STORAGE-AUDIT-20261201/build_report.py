import audit_native as a
import os,json,csv,re,hashlib
from pathlib import Path
O=a.OUT;P=O.parent.parent
def j(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
def cr(n):return list(csv.DictReader((O/n).open(encoding='utf-8-sig')))
def gb(n):return f'{n/1e9:.2f} GB'
def gib(n):return f'{n/2**30:.2f} GiB'
def norm(p):return str(p).replace('/','\\').rstrip('\\').lower()
def within(p,r):return norm(p)==norm(r) or norm(p).startswith(norm(r)+'\\')
def full(p):return str(P/Path(p)) if not re.match(r'^[A-Za-z]:',p) else p
def text(n,s):(O/n).write_text(s,encoding='utf-8')
s=j('METADATA_SUMMARY.json');supp=j('supplementary/METADATA_SUMMARY.json');e=j('E_CURRENT_STATS.json');vols=j('VOLUMES_CURRENT.json');facts=j('classification_facts.json')['rows'];bf=j('B_scope_facts.json');d1=j('D1_CURRENT_STATS.json')['rows'];five=j('FIVE_ROOT_CURRENT_COMPARISON.json');hl=j('HARDLINK_GROUPS.json');ln=j('LINKS.json')
rows=cr('DIRECTORY_STATS.csv')
for r in rows:
    for k in ('files','path_logical','unique_first_logical','unique_first_allocation','allocation_unknown'):r[k]=int(r[k])
    r['path']=os.path.join(s['roots'][r['root']]['root'],r['group']) if r['group']!='(root-files)' else s['roots'][r['root']]['root']
projectrows=[r for r in rows if s['roots'][r['root']]['scope']=='project']
primaryroots={k:v for k,v in s['roots'].items() if v['scope']=='project'}
private=supp['roots']['D-private-community'];shared=supp['roots']['D-shared-library']
elog=sum(r['unique_logical_bytes'] for r in e['roots']);ealloc=sum(r['known_allocation_bytes'] for r in e['roots'])
total_log=sum(r['unique_first_logical'] for r in primaryroots.values())+elog+private['unique_first_logical']
total_alloc=sum(r['unique_first_allocation'] for r in primaryroots.values())+ealloc+private['unique_first_allocation']
total_paths=sum(r['path_logical'] for r in primaryroots.values())+sum(r['path_logical_bytes'] for r in e['roots'])+private['path_logical']
project_files=sum(r['files'] for r in primaryroots.values())+sum(r['files'] for r in e['roots'])+private['files']
external_alloc=sum(v['unique_first_allocation'] for v in s['roots'].values() if v['scope']=='shared-external')+shared['unique_first_allocation']
new_b=[full(x) for x in bf['parentAlternatives']]+[full(x['path']) for x in facts if x['recommendation']=='D2']+[full(bf['c1Hand']['path'])]
b_roots=[]
for p in new_b:
    if not any(within(p,q) for q in b_roots):b_roots=[q for q in b_roots if not within(q,p)]+[p]
def candidate_upper(roots):
    # Start with first-owner allocation, then repair groups whose first owner is
    # outside selection or whose other observed paths survive selection.
    v=sum(r['unique_first_allocation'] for r in projectrows if any(within(r['path'],p) for p in roots))
    for g in hl:
        selected=[any(within(x,p) for p in roots) for x in g['paths']]
        if selected[0] and not all(selected):v-=g['allocation'] or 0
        # All selected but first outside cannot occur; first outside/some selected
        # still has a surviving name, therefore contributes zero reclaim.
    return v
Bextra=candidate_upper(b_roots)
B_byvol={d:candidate_upper([p for p in b_roots if p[:1].upper()==d]) for d in 'DES'}
A=sum(x['release_if_selected_root_removed_and_no_future_refs'] for x in d1)
Cextra=five['totals']['staging_single_link_known_allocation_bytes']
assert A>0 and Bextra>0 and Cextra>0
def matchfact(p):
    found=[f for f in facts if within(p,f['path'])]
    return max(found,key=lambda f:len(f['path'])) if found else None
def defaultclass(p,scope):
    low=p.lower()
    if scope=='shared-external':return 'F','U','共享资产，仅单列关联体积，不能全归本项目或退役。'
    if 'model-library' in low or '模型合集' in low:return 'C','K2','模型/动作/来源数据有跨产品价值；原始与派生、许可及运行验收分别保留。'
    if any(x in low for x in ('00_current','docs\\','current-snapshots','organization-manifests','document-history')):return 'E','K3','保留轻量知识、问题和来源记录。'
    if any(x in low for x in ('upstream-','host-baselines','host-data','.pnpm-store')):return 'A/F','U','来源/SDK/共享构建依赖，未证明可完整重取及无现行依赖。'
    if any(within(p,q) for q in b_roots):return 'A/B','D2','最终封存及K1/K2/K3例外保全后评估；本轮只计条件上界。'
    if any(x in low for x in ('perspective','bodysuit','3d_plane','occlusion','anchor','mesh')):return 'B','K2','独立研究或未合入成果，不能按年代整体废弃。'
    if p.startswith('S:') or any(x in low for x in ('video','voice','wv\\','pbvideo','cover')):return 'D/F','D3','视频/音频混合材料；需区分作者工程、原始素材、候选与缓存。'
    if any(x in low for x in ('mygo','migration','hotfix','plugin','terre','hand_','repair')):return 'A/B','U','工程/测试历史身份可辨，唯一源码和依赖例外尚未完整分离。'
    if 'deliveries' in low:return 'C/E/F','U','混合交付目录，按专项记录判断；目录名不足以认定可删。'
    return 'F','U','归属或独立价值未确认，保留。'
assets=[]
for i,r in enumerate(rows):
    scope=s['roots'][r['root']]['scope'];f=matchfact(r['path']);cat,cl,basis=defaultclass(r['path'],scope)
    if f:cat=f['asset_type'].split(':')[0];cl=f['recommendation'];basis=f['basis']
    assets.append(dict(asset_id=f'A{i+1:04d}',volume=r['path'][:2],path=r['path'],actual_target=r['path'],scope=scope,asset_type=cat,retirement_class=cl,files=r['files'],path_logical_bytes=r['path_logical'],unique_first_logical_bytes=r['unique_first_logical'],default_stream_allocation_first_owner_bytes=r['unique_first_allocation'],allocation_unknown_objects=r['allocation_unknown'],reparse_descendants=sum(within(x['path'],r['path']) for x in ln),unique_content='未全量认证；文件ID仅识别同一对象，不证明不同对象内容相同',dependency_and_value=basis,protected_exceptions=f.get('protect_exceptions','') if f else '见FINAL_ARCHIVE_DEPENDENCIES.md及专项报告',confidence=f.get('confidence','bounded') if f else 'bounded',evidence=f.get('evidence','DIRECTORY_STATS.csv; local metadata') if f else 'DIRECTORY_STATS.csv; local metadata',row_scope='非重叠目录桶；首次归属量不是该桶删除释放量',deletion_authorized=False))
for n,r in enumerate(e['roots']):
    assets.append(dict(asset_id=f'E{n+1:03d}',volume='E:',path=r['root'],actual_target=r['root'],scope='project',asset_type='D/F',retirement_class='U',files=r['files'],path_logical_bytes=r['path_logical_bytes'],unique_first_logical_bytes=r['unique_logical_bytes'],default_stream_allocation_first_owner_bytes=r['known_allocation_bytes'],allocation_unknown_objects=r['unknown_allocation_objects'],reparse_descendants=len(r['reparse_skipped']),unique_content='旧抢救源含恢复/partial，未读媒体，不证明完好或与S内容相同',dependency_and_value='当前元数据可读；保留恢复来源与未统一最终母版',protected_exceptions='03/04讲解MOV、partial MOV及恢复合并MOV均不可只凭旧报告判丢失或冗余',confidence='metadata-only',evidence='E_CURRENT_STATS.json; E_ROOT_*_METADATA.json',row_scope='非重叠实体根；不含E共享模型/GSOV等',deletion_authorized=False))
for key,v,scope,cat,cl in [('D-shared-library',shared,'shared-external','C/F','K2'),('D-private-community',private,'project-private','E/F','U')]:
    assets.append(dict(asset_id=key,volume='D:',path=v['root'],actual_target=v['root'],scope=scope,asset_type=cat,retirement_class=cl,files=v['files'],path_logical_bytes=v['path_logical'],unique_first_logical_bytes=v['unique_first_logical'],default_stream_allocation_first_owner_bytes=v['unique_first_allocation'],allocation_unknown_objects=0,reparse_descendants=v['reparse'],unique_content='未做内容重复认证',dependency_and_value='共享库单列不计项目独占；私有社区只统计，不披露原文/分析卡',protected_exceptions='全部原始/共享/私人数据',confidence='metadata-only',evidence='supplementary/METADATA_SUMMARY.json',row_scope='独立根，父子不重复',deletion_authorized=False))
a.csvout('ASSET_INVENTORY.csv',assets)
# Semantic candidates are an overlapping advisory view, never a sum of rows.
ret=[]
for f in facts:
    if f['recommendation'] not in ('D1','D2','D3','U'):continue
    p=f['path'];known=[r for r in projectrows if within(r['path'],p)];exact=next((x for x in d1 if norm(x['path'])==norm(p)),None)
    size=sum(x['path_logical'] for x in known) if known else None;allocation=sum(x['unique_first_allocation'] for x in known) if known else None
    if exact:size=exact['path_logical'];allocation=exact['allocation']
    if os.path.isfile(a.lp(p)):
        from correct_identity import info
        ii=info(p);size=ii['size'];allocation=ii['allocation']
    conditional=exact['release_if_selected_root_removed_and_no_future_refs'] if exact else None
    fi=next((x for x in five['results'] if norm(x['staging'])==norm(p)),None)
    if fi:size=fi['staging_logical_bytes'];allocation=fi['staging_single_link_known_allocation_bytes'];conditional=allocation
    ret.append(dict(path=p,volume=p[:2],asset_type=f['asset_type'],logical_bytes=size,measured_first_owner_or_target_allocation_bytes=allocation,recommendation=f['recommendation'],estimated_conditional_release_bytes=conditional,has_links=bool(exact and (exact['reparse'] or exact['external_hardlink_objects'])) or any(within(x['path'],p) for x in ln),unique_content='详见依据及保护例外；未认证全根唯一性',current_or_other_project_dependency=f['basis'],alternative_source=f['evidence'],protected_exceptions=f['protect_exceptions'],retirement_prerequisites=f['retirement_prerequisites'],confidence=f['confidence'],metric_limitation='父子/方案视图重叠不可相加；null不是0；D2混合根不计精确净释放',deletion_authorized=False))
for p in b_roots:
    if any(norm(x['path'])==norm(p) for x in ret):continue
    r=[x for x in projectrows if within(x['path'],p)]
    ret.append(dict(path=p,volume=p[:2],asset_type='A/B:历史软件/宿主fixture',logical_bytes=sum(x['path_logical'] for x in r),measured_first_owner_or_target_allocation_bytes=sum(x['unique_first_allocation'] for x in r),recommendation='D2',estimated_conditional_release_bytes=None,has_links=any(within(x['path'],p) for x in ln),unique_content='混合根唯一内容未完整剔除',current_or_other_project_dependency='见B_SCOPE_DEPENDENCY_NOTES.md',alternative_source='B_scope_facts.json; 最终封存尚未制作',protected_exceptions='全部K1/K2/K3、最终四宿主回调/发行及作者素材',retirement_prerequisites='封存恢复验证并先保全例外，不能整根按上界删除',confidence='conditional',metric_limitation='仅条件候选体积，不是预计净释放；不与109子根相加',deletion_authorized=False))
a.csvout('RETIREMENT_CANDIDATES.csv',ret)
# Root and volume inventory with explicit counted/external/link views.
disk=[];byvol={d:dict(logical=0,allocation=0,path_logical=0) for d in 'CDEFS'}
for key,v in primaryroots.items():
    d=v['root'][0];byvol[d]['logical']+=v['unique_first_logical'];byvol[d]['allocation']+=v['unique_first_allocation'];byvol[d]['path_logical']+=v['path_logical']
for r in e['roots']:byvol['E']['logical']+=r['unique_logical_bytes'];byvol['E']['allocation']+=r['known_allocation_bytes'];byvol['E']['path_logical']+=r['path_logical_bytes']
byvol['D']['logical']+=private['unique_first_logical'];byvol['D']['allocation']+=private['unique_first_allocation'];byvol['D']['path_logical']+=private['path_logical']
for d,v in vols.items():
    b=byvol[d];disk.append(dict(kind='volume',volume=d+':',label=v['label'],filesystem=v['filesystem'],volume_serial=v['serial'],total_bytes=v['total'],used_bytes=v['total']-v['free'],free_bytes=v['free'],path=d+':\\',actual_target=d+':\\',scope='volume',counted_project_allocation_bytes=b['allocation'],counted_project_unique_logical_bytes=b['logical'],path_logical_bytes=b['path_logical'],project_share_of_capacity=b['allocation']/v['total'],status='online metadata readable',basis='Win32 volume APIs; allocation default streams only; C/F confirmed primary payload zero does not prove all private/system locations searched'))
allroots=[(k,v) for k,v in s['roots'].items()]+[('D-shared-library',shared),('D-private-community',private)]
for k,v in allroots:
    disk.append(dict(kind='root',volume=v['root'][:2],label='',filesystem='',volume_serial=vols[v['root'][0]]['serial'],total_bytes='',used_bytes='',free_bytes='',path=v['root'],actual_target=v['root'],scope=v['scope'],counted_project_allocation_bytes=v['unique_first_allocation'] if v['scope'] in ('project','project-private') else '',counted_project_unique_logical_bytes=v['unique_first_logical'] if v['scope'] in ('project','project-private') else '',path_logical_bytes=v['path_logical'],project_share_of_capacity='',status='missing' if v.get('missing') else 'measured',basis='METADATA_SUMMARY.json or supplementary/METADATA_SUMMARY.json; external totals reported separately'))
for r in e['roots']:disk.append(dict(kind='root',volume='E:',label='',filesystem='',volume_serial=vols['E']['serial'],total_bytes='',used_bytes='',free_bytes='',path=r['root'],actual_target=r['root'],scope='project',counted_project_allocation_bytes=r['known_allocation_bytes'],counted_project_unique_logical_bytes=r['unique_logical_bytes'],path_logical_bytes=r['path_logical_bytes'],project_share_of_capacity='',status=r['status'],basis='E_CURRENT_STATS.json; no payload/content health certification'))
for p,target in [('F:\\WebGAL_Attachment_E_Rescue_20261017','S:\\WebGAL_Attachment_E_Rescue_20261017'),('S:\\WebGAL_Attachment_E_Rescue_20261017','S:\\WebGAL_Attachment_Public_Beta_Video_Complete_20261114\\04_既有S资料'),('S:\\插件公测正式','S:\\WebGAL_Attachment_Public_Beta_Video_Complete_20261114\\01_Premiere工程\\插件公测正式')]:
    disk.append(dict(kind='alias',volume=p[:2],label='',filesystem='',volume_serial='',total_bytes='',used_bytes='',free_bytes='',path=p,actual_target=target,scope='link-only-not-added',counted_project_allocation_bytes=0,counted_project_unique_logical_bytes=0,path_logical_bytes='',project_share_of_capacity='',status='junction verified',basis='evidence_facts.json; target counted independently'))
a.csvout('DISK_INVENTORY.csv',disk)
mods=cr('NODE_MODULES.csv');modbytes=sum(int(x['logical']) for x in mods)
ex=cr('EXTENSION_STATS.csv');zips=sum(int(x['files']) for x in ex if x['extension']=='.zip' and x['root'] in primaryroots)
workgroups=[r for r in projectrows if r['root']=='D-project' and r['group'].startswith('_work\\')]
versions=[dict(path=r['path'],files=r['files'],logical_bytes=r['path_logical'],first_owner_allocation_bytes=r['unique_first_allocation'],identity_scope='工程任务/构建集合，不等于一份独立可恢复软件版本') for r in workgroups if any(x in r['group'].upper() for x in ('MYGO','CUBISM','HAND','MIGRATION','PLUGIN','TERRE','HOTFIX'))]
a.csvout('HISTORICAL_VERSION_GROUPS.csv',versions)
summary=dict(task_id='WGATT-STORAGE-AUDIT-20261201',status='AUDIT_COMPLETE_WITH_EXPLICIT_LIMITATIONS',completed_at=a.now(),authoritative_original_state_unchanged=True,original_state_revision='CURRENT-20261201164940-PROJECT-PROGRESS-SYNC',read_only_objects=True,output_directory=str(O),project=dict(files=project_files,path_logical_bytes=total_paths,unique_logical_bytes=total_log,default_stream_allocation_bytes=total_alloc,hardlink_path_overcount_bytes=total_paths-total_log,by_volume=byvol),external_shared=dict(default_stream_allocation_bytes=external_alloc,library=shared,hosts=[v for v in s['roots'].values() if v['scope']=='shared-external']),schemes=dict(A=dict(conditional_measured_release_bytes=A,remaining_existing_stream_allocation_bytes=total_alloc-A,by_volume={'S':A,'D':0,'E':0}),B=dict(A_plus_mixed_software_candidate_upper_extra_bytes=Bextra,gross_release_ceiling_before_protected_exceptions_and_final_archive=A+Bextra,net_release_bytes=None,remaining_formula=f'{total_alloc-A-Bextra} + protected_exception_bytes + new_final_archive_allocation_bytes',candidate_roots=b_roots,warning='not a promised or executable release amount; mixed-root exceptions not fully quantified'),C=dict(B_plus_optional_independent_duplicate_allocation_bytes=Cextra,gross_release_ceiling_before_B_exceptions=A+Bextra+Cextra,net_release_bytes=None,remaining_formula=f'{total_alloc-A-Bextra-Cextra} + B_protected_exception_bytes + new_final_archive_allocation_bytes',directory_only_exceptions=66)),versions=dict(public_product_lines=4,work_task_groups_with_files=len(workgroups),software_related_work_groups=len(versions),zip_paths_in_primary_D_S=zips,node_modules_roots_with_regular_files=len(mods),node_modules_path_logical_bytes=modbytes),scan=dict(main_seconds=s['seconds'],supplementary_seconds=supp['seconds'],metadata_errors=s['errors'],reparse_skipped=s['reparse'],hardlink_groups=s['hardlink_groups'],default_stream_allocation_unknown_objects=0,payload_all_project_hashing=False,content_health_certification=False),boundaries=dict(deletes=0,moves=0,compressions=0,builds=0,installs=0,server_starts=0,source_or_host_writes=0,git_writes=0,uploads=0,state_document_writes=0),limitations=['Allocation is native default-stream allocation, not whole-volume disk overhead or guaranteed free-space change. ADS not rescanned globally; historical 111 ADS evidence retained.','B mixed roots contain protected dependencies/unique content, so only gross candidate ceiling is measured; final archive size is unknown and no exact net residual is claimed.','E files metadata readable, contents/health and current equality to S not certified. Shared E model/voice/tool roots only bounded metadata, not charged wholly to project.','Historical C project root not located; only named candidates and old media endpoints checked. C Live2D cache ownership unknown.','Existing reference/library manifests reused; no atomic filesystem snapshot, live unrelated writes possible.','Cross-scan D shared/private file objects not globally re-deduplicated against main roots; external shared excluded, private 25 files no duplicate identities observed within own scan.'])
summary['schemes']['B']['gross_ceiling_by_volume_before_P_F']={d:B_byvol[d]+(A if d=='S' else 0) for d in 'DES'}
summary['schemes']['C']['gross_ceiling_by_volume_before_P_F']={d:B_byvol[d]+(A+Cextra if d=='S' else 0) for d in 'DES'}
summary['limitations'][-1]='私有社区25个文件全部单链接（PRIVATE_IDENTITY_BOUNDARY.json），证明与主扫描无同卷硬链接别名；共享库和宿主已单列，不混入项目独占总量。'
a.writejson('AUDIT_SUMMARY.json',summary)
cor=j('VOLUME_IDENTITY_CORRECTION.json');cor['reason']='首次批量扫描的卷API参数缺冒号；已用正确参数核实五卷序列，并按每个重复FileID组的实际盘符检查。跨卷碰撞为0，无需代表文件重测；全部唯一计数/分配/桶归属重新核算并通过不变量。D/S的Native/stat/handle有界样本另见METHOD_REVIEW。未重扫整树。';a.writejson('VOLUME_IDENTITY_CORRECTION.json',cor)
rank=sorted([r for r in projectrows if r['unique_first_allocation']]+[dict(path=x['root'],path_logical=x['path_logical_bytes'],unique_first_allocation=x['known_allocation_bytes']) for x in e['roots']],key=lambda r:-r['unique_first_allocation'])[:10]
def tab(headers,rs):return '| '+' | '.join(headers)+' |\n|'+'|'.join('---' for _ in headers)+'|\n'+'\n'.join('| '+' | '.join(str(x).replace('|','/') for x in r)+' |' for r in rs)+'\n'
disk_table=tab(['盘符/卷标','总容量','已用','剩余','项目分配量','项目/卷容量'],[[d+': / '+v['label'],gb(v['total']),gb(v['total']-v['free']),gb(v['free']),gb(byvol[d]['allocation']),f"{byvol[d]['allocation']/v['total']:.2%}"] for d,v in vols.items()])
rank_table=tab(['实体目录/资产组','路径逻辑量','分配首次归属量'],[[r['path'],gb(r['path_logical']),gb(r['unique_first_allocation'])] for r in rank])
scheme_table=tab(['指标','A 保守精简','B 最终版本封存','C 再精简外围'],[
['当前分配口径',gb(total_alloc),gb(total_alloc),gb(total_alloc)],
['可核算释放/候选',gb(A)+'（D1条件量）',gb(A)+' + '+gb(Bextra)+'混合软件候选上界', 'B + '+gb(Cextra)+'独立副本条件量'],
['净释放量',gb(A)+'，仍需当次授权/现场核验','尚不能给可信单值；须扣除保护项和新增封包','尚不能给可信单值；另需用户选定原件保全方案'],
['存量剩余',gb(total_alloc-A),f'下界{gb(total_alloc-A-Bextra)} + 保护例外P + 新封存F',f'下界{gb(total_alloc-A-Bextra-Cextra)} + P + F'],
['各盘方向','S '+gb(A), 'D上界'+gb(B_byvol['D'])+'；S含A上界'+gb(A+B_byvol['S'])+'；E 0', 'D上界同B；S含A上界'+gb(A+B_byvol['S']+Cextra)+'；E 0'],
['前置条件','缓存可重建/中间包无新依赖，保留轻量记录','自包含最终源码/四宿主最终回调/两补丁合流及恢复验证','B完成，确认98原件角色；保全66个目录结构差异'],
['失去能力','旧中间包独立恢复与现成Premiere预览','被取代工作区的逐代可启动/精确复现实物','98原件那一套独立历史载体'],
['主要风险','后续新增引用、运行占用和数据漂移','遗漏唯一源码/共享依赖/用户材料；F未知','只复核元数据+历史SHA，未今日重hash；原件来源角色需决定']])
readme=f'''# WebGAL Attachment 存储审计与历史资产退役评估

任务 `WGATT-STORAGE-AUDIT-20261201`，审计完成（附明确覆盖及计量限制）。记录时点：{a.now()}，北京时间。仅写本目录；这是一份证据快照，未改项目当前态，也未自动进入封装或清理。

## 结论

已知项目实体共 **{gb(total_alloc)}（{gib(total_alloc)}）默认数据流分配量**；文件ID去重后的逻辑量 **{gb(total_log)}**，逐路径逻辑量 **{gb(total_paths)}**，共 {project_files:,} 条普通文件路径。硬链接路径超计 {gb(total_paths-total_log)}，已经扣除。这个结果支持“数百GB”的实际规模，但不是全卷物理开销，也不是可以直接释放的空间。

项目主要在D、S，E尚保留约{gb(ealloc)}的相关旧媒体。C/F已确认入口没有额外实体纳入；F为S的兼容联接。另有 **{gb(external_alloc)}共享资料/真实宿主分配量**单列，不算本项目独占，不列本轮可退役。共享库本轮259,953文件/{gb(shared['unique_first_allocation'])}，与旧README259,913项不同；以当前元数据为准，旧清单的来源价值继续复用。

现可核算的A方案约 **{gb(A)}**，全部在S。用户偏好的B方向正确地把历代完整环境改为最终可恢复状态，但本次不能诚信给出一个精确净收益：另列的{gb(Bextra)}软件混合根仍含共享依赖、最终包和唯一材料，必须扣除保护项；新增最终封存F也尚不存在。C额外可评估一套98五根独立副本约 **{gb(Cextra)}**，由用户决定原件角色，不列为已批准释放。

## 已调查存储卷与统计边界

全部已连接的已知相关盘符C/D/E/F/S均可读，文件系统均为NTFS。卷容量/空闲来自原生Win32 API；CIM设备查询受环境限制，未把未知物理设备型号编造为实测。

{disk_table}
数字按GB=10^9B展示，GiB=2^30B；精确字节见CSV/JSON。卷空闲可能受其他程序同步写入影响，不用其差额反推本任务占用或释放量。

实体范围：D项目根、S主根与S Cold、E四个精确媒体根、项目私有社区结果精确根（仅元数据）。真实纯净测试宿主/原宿主和D共享库单列。退役旧D测试宿主当前不存在；F救援入口与两旧S入口均为联接，不跟随重复遍历。E模型、GSOV、其他共享工具只检查已知根和相关依赖，未把整库计入。

## 最大十项空间来源

{rank_table}
上述目录桶互不重叠；分配量按文件对象首次归属。特别是S `02_直接使用素材/原S来源` 的路径逻辑量{gb(54774760979)}是通往04已有媒体的**文件硬链接**，不是又一套实物。删除一个仍有其他链接的入口不释放数据流。

详细目录、各盘、文件族及文件/压缩包排行分别见 `DIRECTORY_STATS.csv`、`EXTENSION_STATS.csv`、`LARGEST_FILES.csv`。依赖排行见 `NODE_MODULES.csv`：{len(mods):,}个实际含普通文件的node_modules路径根、{gb(modbytes)}路径逻辑量，包含很小的嵌套包根，不能解释为同等数量的完整独立环境，也不能当净可删量。已有构建/fixture/封包组的排行保留在工程目录桶及B范围中，本轮不重新构建来证明可再生成。

## 软件、资料、研究和用户创作分别保留

可确认的公开产品线是4条（MyGO 3.2.1、3.0.0、3.1.1、3.2.0），不是可互相覆盖的一条升级链。D `_work`下有文件的任务组{len(workgroups)}个，其中软件相关分组{len(versions)}个；D/S主实体的ZIP路径{zips}条。这些是目录/包计数，**不等于已认证独立完整版本数**；不启动全部历史软件来凑精确版本数。

- A软件工程：最终源码、两处安装修复、四宿主最终回调/发行及当前重建依赖K1；被取代的完整工程可列D2。轻量来源/失败/测试决策保留K3。
- B独立研究：透视R1–R4及共享载体、手部/网格/内部遮挡、拟三维、紧身衣研究分别保留。R5联合方案失败没有取代R4，可降为结论/参数/关键结果K3，不能倒删上游。未合入研究不强行合入最终产品。
- C领域资料：官方来源模型、社区改模、动作表情、3737入口参考资料、十一人896行目录、透明立绘、Profile/锚点和用户PSD/PNG有独立价值K2；可再生成渲染不等于原始资料可删。
- D视频音频：视频已隐藏属于本轮用户指示，不默认重启旧宣传制作。预览缓存D1、旧中间封包D1；最终母版尚未统一身份，Premiere/Auto-Save、唯一录屏/透明MOV、配音、字幕和用户工程D3/U，不能按整目录年代废弃。
- E知识：任务、技术报告、用户反馈及必要来源记录优先保留K3；不再要求附带全部历史运行环境。私有社区只输出体积与分类，未读取或披露原始聊天/分析卡。
- F共享/未确认：共享库、真实宿主、C缓存和E共享模型工具不自动归项目独占或退役。

分类明细 `ASSET_INVENTORY.csv` 是1031个主目录桶加精确外部根的非重叠体积视图；`classification_facts.json`与`RETIREMENT_CANDIDATES.csv`是可能父子重叠的建议视图，不能相加。null表示未能独立定量，不能当作0。

## 三档方案

{scheme_table}
**B的{gb(A+Bextra)}、C的{gb(A+Bextra+Cextra)}只是扣除保护项及新增封存之前的总候选上界，不是预计净释放。** B目前只能严谨回答：现存资料的算术下界约{gb(total_alloc-A-Bextra)}，还须加回未退役的保护例外P和新增最终封存F；因此不能把这个下界写成“封存后一定只剩这么多”。P/F无需本轮制作封装才能承认未知。方案间按根并集及已观察硬链接校正，A/B/C没有把同一旧包或父子根重复相加。

`D1_CURRENT_STATS.json`已逐唯一对象查询链接数和分配量，8个精确候选根无扫描外硬链接/重解析/读取错误。退役前仍须核新增引用、用户授权和实际占用。B非重叠父根{len(b_roots)}个及109个子根建议见 `B_scope_facts.json`，父根与子根是两种互斥计量视图。C的18,955对文件当前路径/size/mtime均匹配、98侧全为单链接且与历史SHA清单元数据不变；存在66个仅98侧有的目录结构，不能称整树相同。

## 最终封装前必须保护

最新统一候选 `_work/LOCAL_SOURCE_CANDIDATE_20261019` 与 `_work/INSTALL_VERIFIED_PATCHES_20261019` 分别保留。四个基版/修复文件当前哈希吻合各自来源，确认INSTALL-POSTCHECK-STATE01与INSTALL-COMPANION-MISSING01尚未回写候选；ISOLATION.3是私有隔离载荷，不是已发布最终包。

候选4处node_modules联接仍依赖MYGO321/CUBISM3旧工作区；安装装配另读LOCAL.13 cold/install骨架和锁定MyGO3.2.1原宿主ZIP。更早14GB迁移根又承接共享依赖链，不能因为日期旧直接整根删除。四宿主最终INSTALL/SOURCE/回调输入、独立研究、作者分层PSD/PNG/模型与最终视频候选都保护。精确路径、九问回答和版本输入见 `FINAL_ARCHIVE_DEPENDENCIES.md`、`B_SCOPE_DEPENDENCY_NOTES.md`。

## 复用了什么、还缺什么

复用了10/18跨盘迁移、11/3–4 Cold、11/16五根和11/26去重的manifest、来源映射、历史SHA/ADS与清理回执。历史147.10GB/34.77GB/159.46GB不能相加当当前占用。10/02归档旧34GB统计也已被当前约3.47GB分配量替代。E抢救2,252项只是早期阶段，最终记录21,676项全SHA通过及3项未复制；本轮又发现这些未复制媒体目前在E有元数据，故不能按旧记录称丢失。

新增扫描是全局当前元数据缺口，未重哈希模型/视频全库。主扫描约337秒，E各根不到1秒，D共享/私有补扫约12秒；D1单对象链接查询另约81秒。目录ID/分配偏移、D/S小文件、现存硬链接及最大MOV已独立交叉核验，18项汇总不变量通过。首次卷API参数的小错误已修正并复核，跨卷ID碰撞为0，未为此重扫整树。方法及原始限制见 `METHOD_REVIEW.md`、`VOLUME_IDENTITY_CORRECTION.json`、`REUSED_EVIDENCE.md`。

未完成的认证边界：没有全局内容去重；没有证明E媒体可读完好；未定位历史C项目根；C Live2D缓存归属未知；E共享大库不计独占；全库ADS/目录/MFT/卷元数据不计入分配数；没有原子快照；B全部保护例外和F未知。远程发行仅复用当日进度报告的已有核验，不把GitHub可获得性当本地唯一备份，更未据此纳入退役量。

## 交付与只读执行

本目录包含所要求的README、DISK_INVENTORY、ASSET_INVENTORY、RETIREMENT_CANDIDATES、FINAL_ARCHIVE_DEPENDENCIES、REUSED_EVIDENCE、AUDIT_SUMMARY，以及小型统计/方法证据。没有Review ZIP或源码副本。所有主动写入均在本目录；未删除、迁移、重命名、压缩、合流、封装、安装、构建、启动应用/服务、关闭用户程序、修改链接/属性/权限、恢复离线文件或上传。原有CURRENT/机器状态/原则不写入，遵守本任务更窄的输出范围。

下一步建议仅为制定最终封存输入与保护例外清单，完成标准是把两补丁、4宿主最终输入、共享依赖和独立研究分开形成可审阅封装方案；推荐GPT-6.1 Sol high（持久身份及跨层恢复），基于本轮证据主动30–60分钟暂估，无需GUI/安装，联网及实际封装另按新指令。**本轮不自动启动，也不执行任何退役方案。**
'''
text('README.md',readme)
print(json.dumps(dict(total_unique_logical=total_log,total_allocation=total_alloc,total_path_logical=total_paths,external_allocation=external_alloc,A=A,B_extra_upper=Bextra,B_gross_ceiling=A+Bextra,C_extra=Cextra,B_existing_floor=total_alloc-A-Bextra,C_existing_floor=total_alloc-A-Bextra-Cextra,assets=len(assets),candidates=len(ret),workgroups=len(workgroups),software_groups=len(versions),zip_paths=zips),ensure_ascii=False))
