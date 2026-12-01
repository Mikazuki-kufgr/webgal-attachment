# 资产身份与退役语义核查

记录性质：2026-12-01 审计证据快照，不是当前态。只写本审计目录；没有运行软件、构建、安装、移动或删除资产。大小、分配量和释放量由主审计统一关联，不能将本文父子目录相加。机器事实见 `classification_facts.json`（64 条精确路径，元数据存在性检查全部存在）。

## 软件版本和工作区数量应怎样回答

有证据的公开产品线是 **4 条**：MyGO 3.2.1 冻结 .7、MyGO 3.0.0 .3、MyGO 3.1.1 .4、MyGO 3.2.0 .1/final3。每线独立 INSTALL/SOURCE；不是四次可互相覆盖的升级。另有 LOCAL.13、新旧模型研究、HAND-FORMAL/HAND-EFFECTS、统一候选 .1 和隔离 .3 等本地工程身份。它们是阶段/集成/载荷身份，不应随意当作相同口径的“公开版本数”。

仅 `_work/MYGO321_MIGRATION_20260919` 直接子目录就有 `build-auto-figure-switch-20260929` 至 `-v8`、`hand-integration-20260927-build1` 至 `build19`、多个 candidate/distribution/usage-guidance 构建。这说明目录数量明显多于软件产品线数，但命名不证明每个目录内容完整、独立或可退役。因此主报告可并列报告“4条公开产品线”与主元数据清单中的工程/交付根数量，不把所有 build/fixture 算独立产品。

最新工程保护根是：

- `D:\AI\CodexJobs\WebGAL_Attachment\_work\LOCAL_SOURCE_CANDIDATE_20261019`：最新选择性合流，可构建但非自包含正式 SOURCE。
- `D:\AI\CodexJobs\WebGAL_Attachment\_work\INSTALL_VERIFIED_PATCHES_20261019`：两处安装修复未覆盖回原候选。
- 四条发行线的最终 INSTALL/SOURCE、源码修正与最终回调输入；不能因旧整根有冗余就全根删除。
- 候选复用的实际依赖连接目标、薄 Terre 输入所欠的完整上游/配套。依赖调查优先级高于目录年代。

`TASK_STATE.sourceAuthority` 顶层仍指 3.2.0 迁移源码，这只属于其旧作用域；同一文件 `sourceConsolidation20261019` 明确新统一候选。不能只读顶层旧字段而漏掉新成果。

## 已有依据的 D1 目录

第一组是已被早先精确清单认定为“非保留中间封包”的冷存子批：

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\HAND`

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\MYGO300`

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\MYGO311`

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\MYGO320`

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\CUBISM3_DELIVERY`

`S:\WebGAL_Attachment_Cold_20261103\work\C3_SUPERSEDED_PACKAGES_20261103\CUBISM3_DIAGNOSTIC_WEB`

依据是11/03 C3复核、分批最终迁移结果及当前存在性，不是旧文件夹名字。先前清单已经排除最终包、回调基线和直接当前引用根。新保留策略允许放弃这些中间版精确恢复，故不必等待将来的统一封装才知道其历史身份。**但目录级 D1 建议仍需主审计查无新的跨目录依赖及唯一内容；它不是本轮删除授权，也不保证删除一个路径就释放同等逻辑空间。** 保留轻量清单、SHA及最终回执可避免失去取舍依据。

第二组是可再生成 Premiere 预览缓存：

`S:\WebGAL_Attachment_Public_Beta_Video_Complete_20261114\01_Premiere工程\插件公测正式\Adobe Premiere Pro Audio Previews`

`S:\WebGAL_Attachment_Public_Beta_Video_Complete_20261114\01_Premiere工程\插件公测正式\Adobe Premiere Pro Video Previews`

两根分别存在 `插件公测正式版.PRV`、`长录屏缩短裁剪.PRV` 子根。退役前要求无活动渲染、内容确实只有预览输出、源媒体有保留。`Adobe Premiere Pro Auto-Save` 是用户项目备份，另标 D3，不能当缓存。

## D2 的软件历史与保护例外

CUBISM3_LOCAL_UPGRADE、WEBVIDEO_COMPAT_LOCAL、WEBVIDEO_CREATOR_START_REPAIR、HAND_FORMAL_CREATOR、HAND_ATTACHMENT_INTEGRATION 以及已归档隔离安装工作区，整体建议 D2。合流报告证明部分代码进入候选，但没有证明整目录再无唯一源、依赖、用户 adaptation、回退输入或安装装配。

最终封装应先接入两修复、闭合依赖、验证恢复，再把这些历史完整运行环境降为 K3 记录。`node_modules`、staging、dist、fixture 不因名称自动 D1：当前候选复用其中的连接目标；部分 fixture 承担 last-good 和恢复基线。最终发行包的远程现存事实可降低本地冗余保留成本，但本分支未重新联网验证，不把未知远程资源当可靠备份。

## 领域数据是 K2，不随原产品路线退役

- 官方来源库联合 3514 套静态依赖完整，3523 套有模型本体和贴图可研究，15 套2019af缺口；这些不是全产品适配通过数。Bestdori、Makoo补档和OurNotes来源应保留各自来源边界。
- 3737入口图册=3523 C2+214 C3参考入口，非3737个人物。119类别与原生idle派生图册有独立检索价值；2026-10-10用户反馈“没什么问题”。保留当前自包含HTML、元数据及生成/来源证据。旧ZIP和previous渲染可单列候选，不能让派生缓存的可重建性否定原模型价值。
- 十一人语义896行（664动作+232表情）仍ACTIVE，质量复核未完成、用户视觉接受为0。目录、源映射、工具、审阅记录及目前复核依赖的30fps视频/时间轴保护；不能把同源字节、同投影和近重复候选全当可删。
- 98套透明PNG是独立创作素材；捕虫网单独道具，不计服装。
- 社区改模/拼好模原件、用户PSD/PNG和出处分开保护。没有读取/输出私人社区聊天或分析卡。

## 透视 R1–R5、手部、遮挡、接缝

R5没有全面取代R4。R5 A局部速度RMS改善，但全域平滑失败，B三次有界尝试也未联合通过。R4仍是基线，R3共享载体与前序语义采样可能是依赖；R1–R4连同 `_work/ATTACHMENT_3D_PLANE_RESEARCH_20261013` 作为K2研究保护。R5建议K3保存实现、系数、合同、失败结论和少量代表证据；大体积帧/环境能否删需另分，而非全根直接D1。

HAND-FORMAL/EFFECTS 的正式路径已部分合流，不代表手部原型、刀/胸前样本、多人物适配或内部遮挡的唯一实验逻辑全已合流。手部/内部遮挡研究按K2保留唯一代码与样本；渲染缓存再单列。内部遮挡已转其他研究安排，当前本机未找到“完整Creator—保存—Runtime—导出已验收”的证据，不能按已完成产品取代研究。

紧身衣是独立K2研究。可编辑源 `祥子_OmniMan_精修入口.psd`、`authoring.json`、8材质/5网格生成工具、resources及last-good保护。旧颈腕双采样被用户否定，不能拿历史GPU PASS证明已接受。被接受的是透明祥子/披风视频素材，非全身接缝和完整Runtime产品。生成atlas/预览可重建不代表源PSD可删。

## 视频、配音、用户工程和双套原件

用户最新审计任务书说明公测视频已隐藏，不再默认未来维护全部宣传工程。但最终成片、独立可复用素材、用户唯一编辑工程仍应先识别。12/1报告明确后期最终本地母版路径/长度/新SHA没有统一记录，故当前多个MOV（包括 `_261019.mov`）暂留U，不能凭日期选最后版、把10/16助手v1当最终。

Premiere整根是D3：保留编辑能力的存储成本由用户决定；在决定之前，PR/Auto-Save及必需媒体不可按失败候选清掉。79条正式配音、字幕、已选素材可K2；全量历史候选、原录屏、透明MOV、中间片段等根据独立复用价值和项目引用再分D3/K3。

98内部五根与03/04/05分类副本在11/16已查37,910路径全集合和size/mtime无差异，历史逐文件SHA复用；它们有故意保留的手动剪切原件链身份。这里列D3，而非从“暂存”名称推出可删。若未来决定只留一侧，需新鲜增量核查、选保留侧、保存出处映射并按唯一文件身份算释放空间。GSOV主包还曾被活动推理入口引用，归属/共享依赖未闭合时标U。

## 证据复用和限制

复用：12/1项目进度报告；当前态专项字段；11/03 C3复核与冷存角色；11/16五根归拢报告；全库idle报告与用户接受追加；R5联合失败报告；源合流README；接缝内部工作流与PSD说明；正式音频CURRENT_AUDIO。

本轮新增检查只包括上述有界目录直接子项及精确路径存在性，没有全树统计、全量哈希、软件启动、解码或模型测试。大小/硬链接释放量由主审计统一核定。旧报告用于身份和取舍依据，不当作新一轮完整性认证。私人社区资料仅分类，不读取正文。
