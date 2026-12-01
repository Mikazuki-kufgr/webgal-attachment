# 最终封存版本依赖调查

调查日：2026-12-01。根目录为 `D:\AI\CodexJobs\WebGAL_Attachment`；下列项目内路径均相对此根。本文是只读审计快照，不是新的当前态或封装执行书。没有合并、构建、安装或启动候选。本轮仅对两个修复文件的基版与修复版共四个文件重新计算 SHA-256，并检查候选源码树内重解析入口；未复扫全部历史源码或全部包。

**结论：最终可恢复对象目前仍是“统一源码候选＋独立安装修复集＋旧安装骨架及后端＋链接依赖”，不存在已证明自包含、正式封包完成的最终新版。** 旧基线、研究产物和候选的身份不能混同。`TASK_STATE.json` 的 `sourceAuthority` 仍指向一个宿主迁移子任务；判断本次统一候选应使用 `sourceConsolidation20261019`（以实际字段名和对应内容为准）、`installIntegration20261019` 及文件事实，而不能用一个泛名 canonical 字段覆盖全部发布线。

## 1. 当前最新有效源码实际在哪些目录？

| 精确目录 | 身份及当前核验 | 建议 |
|---|---|---|
| `_work/LOCAL_SOURCE_CANDIDATE_20261019` | `LOCAL-CONSOLIDATION-20261019.1`，存在；包含 engine、plugin、薄 Terre 协议输入、WebVideo 配套源码及三入口输出。不是完整宿主/安装发行包 | K1，封装前保护整个候选 |
| `_work/INSTALL_VERIFIED_PATCHES_20261019` | 两文件增量修复，存在；不是另一份完整源码 | K1，保护整个小目录 |
| `_work/CUBISM3_LOCAL_UPGRADE_20261003/delivery-local13-install1/cold/install` | 下一轮装配仍需的既有完整安装骨架、未重建 Terre backend、Node/launch/manifests 输入；存在 | K1/D2，成功统一封装及恢复验证前保护 |
| `90_ARCHIVE/work-history/20261019-install-integration` | `ISOLATION.3` 私有测试载荷、装配脚本、真实组件证明和验证证据；存在 | 先K1/D2；封装完成后可把大fixture降为K3，仅保留必要证明/记录 |

证据：候选 `README.md:3–15`；`90_ARCHIVE/work-history/20261019-source-consolidation/REPORT.md:3–15`；安装报告 `REPORT.md:3–16`；装配脚本 `90_ARCHIVE/work-history/20261019-install-integration/assemble.py:3–17,36,43–49`。报告中的历史测试结果只被复用，没有在本次重跑。

## 2. 哪些成果已进入统一候选？

仅限 MyGO 3.2.1 / Terre 4.6.4：LOCAL.13 新旧模型普通制作流程、正式 Cubism2 手部状态/混合/变换、启动共装、GUIFIX.3 导出配套源码。作者选用原版口型，增强口型不进入最终选择。手部没有因此扩为 model3 支持。

来源清单 `SELECTION.json` 的 `rows` 包含现代底座607、plugin204、手部28、启动共装5、配套299、原版口型2、三方择取3条记录；这些是**选择记录数**，不是本轮重新认证的唯一文件数。`SOURCE_ORIGINS_FINAL.json.files` 是交付后文件来源真值，不能仅凭某文件曾出现在初始选择列表断言它最终被采用。历史报告记录最终源码1134文件。

三方合流文件为工作台 `AttachmentCreatorWorkbench.ts`、`meshInspection.ts` 及其测试；既有LOCAL.13新模型公开API与Cubism2手部检查分别保留。原R4/R5、紧身衣工具、PP-061新增需求、SDK/模型/用户数据明确排除。证据：合流报告 `REPORT.md:9–15`，`SELECTION.json.excluded`（约6932行起）、`mergeResults`、候选README。

## 3. 哪些有效成果仍只在独立历史工作区？

两项安装修复尚未覆盖基候选：

| 文件 | 基候选当前SHA-256 | 修复当前SHA-256 |
|---|---|---|
| `source/plugin/runtime/creator-launch.mjs` | `9A24E22A81D7622D901700C1B8F395FD3A81EBE04766F77E0640EB7751C2F898` | `930CDCD06C468BBDCA09F8BC46E6C386C77637079FB2B15CBA8DE1755421AAE4` |
| `source/plugin/runtime/install-lifecycle.mjs` | `2A662B15681C433105644A6A2D65BB15B539246F3700DEF199E76F055AFB771F` | `DE1AA2829575F6322B11579B53B4C66258E1EA88356DA3A325FA39AE8F199574` |

四个新鲜哈希全部匹配 `SOURCE_PATCHES.json.patches` 的 baseSha256 / overrideSha256。因此可确证这两处尚未在候选中合入，而不是仅沿用10月报告。`creator-launch` 的测试内嵌版另为 `8E9D43C765250DB6CB0EEC83D04B4885E6F68B85120661837506C179ABCA9EB1`，区别来自测试 releaseRevision；不能用它替代正式源码占位符版本。

`INSTALL-POSTCHECK-STATE01` 修复安装state提交前错误读取旧/不存在state；`INSTALL-COMPANION-MISSING01` 修复缺失受管文件与缺失map条目相等导致漏报。证据：安装报告 `REPORT.md:13–16`；修复README `:3–11`；`ASSEMBLY_IDENTITY.json.overrides/testRevision/formalInstallOrSourceZipCreated`。

透视、独立内部插层与紧身衣原型也未进入统一候选，见第9问。手部正式功能已合流，不意味着用户七状态参数、Profile、PNG和剧情都已进入产品源码；这些创作数据须由素材审计另行保护。

## 4. 外部目录、链接、SDK与固定版本依赖

### 四处当前实测目录联接

| 候选内入口 | 当前实际目标 |
|---|---|
| `source/engine/node_modules` | `_work/MYGO321_MIGRATION_20260919/target-webgal-mygo/node_modules` |
| `source/engine/packages/webgal/node_modules` | `_work/MYGO321_MIGRATION_20260919/target-webgal-mygo/packages/webgal/node_modules` |
| `source/engine/packages/parser/node_modules` | `_work/MYGO321_MIGRATION_20260919/target-webgal-mygo/packages/parser/node_modules` |
| `source/target-webgal-mygo-terre/node_modules` | `_work/CUBISM3_LOCAL_UPGRADE_20261003/target-webgal-mygo-terre/node_modules` |

四目标当前均存在、目标根自身不是重解析点。候选source下非跟随遍历仅发现这四处目录重解析入口。本次未逐项审计node_modules内部链接及所有包完整性；整个历史树可删的结论仍不成立。

引擎根 `package.json`：4.6.4，Node声明≥18，Yarn1.22.22；`yarn.lock`存在，必须与源码一起保留。**实际脚本用 `import.meta.dirname`，测试输入生成目标为 `node24`，不能仅凭≥18声明就保证旧Node可复现。** 下次封装应显式选定并记录实际Node及包解析结果。`build.mjs:2–6` 从候选包位置解析Vite，`build_test_inputs.mjs:5` 使用esbuild及node24目标；不必为审计运行它们。

WebVideo配套源码 `version.json` 为product1.1.4 / installer1.1.4.0 / internal0.8.8 / kernel0.6.48；`BUILDING.md`开头仍写1.1.3，是历史正文漂移，不应当成锁定真值。`prepare-build.ps1:5–8,23–26` 固定旧bootstrap的两个允许SHA及Microsoft.Web.WebView2 **1.0.4191.47**；`build.ps1:4,13` 依赖Windows系统 `.NET/Framework64/v4.0.30319/csc.exe` 和package里的managed SDK DLL。候选 `source/webvideo-companion/package` 当前已有SDK DLL、loader和配套可执行文件，属于恢复输入，不能全部按可重建缓存删除。该package也不是完整WebVideo最终产品承诺。SDK编译依赖与机器安装的WebView2 runtime版本是不同概念。

Live2D SDK没有进入三入口输出：页面仍请求 `lib/live2d.min.js` / `lib/live2dcubismcore.min.js`（引擎index.html:513–515、creator.html:92）。完整运行需要宿主提供SDK和资源。关键恢复输入 `upstream-downloads/mygo3.2.1/community-integrated-package/original/WebGAL_Terre_MyGO_v3.2.1.zip` 当前存在；安装脚本从它按adapter选择389项宿主文件，不是完整GUI宿主提取。本轮未重算整个ZIP哈希，也未把远程再下载当成已验证备份。

源码合流历史 `integration` 下的旧/新模型、手部附件和SDK可供精确验收样本恢复；它们是测试输入，不是可公开源码内容。不能因为产品排除模型就把用户样本按重复依赖删除。

## 5. 哪些旧工作区暂不能整根删除？

以下是**保护下限**，不是授权删除其兄弟目录：

| 精确保护范围 | 原因 |
|---|---|
| 上述候选及修复目录全部 | 最新合流源码与尚未合入修复 |
| 上述四个node_modules实际目标 | 当前构建链接依赖；可在以后安装固定依赖、封装与复现通过后整体退役 |
| `_work/CUBISM3_LOCAL_UPGRADE_20261003/delivery-local13-install1/cold/install` | 实际装配复用旧backend/安装骨架，不由薄Terre输入重新产生 |
| `upstream-downloads/mygo3.2.1/community-integrated-package/original/WebGAL_Terre_MyGO_v3.2.1.zip` | 锁定宿主恢复来源 |
| `90_ARCHIVE/work-history/20261019-source-consolidation` | 来源/差异/测试及样本证据；可在新封存足够自包含后拆分退役大fixture，先保留 |
| `90_ARCHIVE/work-history/20261019-install-integration` | 最新测试装配/补丁和目标证明；不能直接把包含旧绝对路径的脚本当新运行入口 |
| 第9问独立成果目录 | 未合流的研究/用户创作；不能因旧软件版本整根退役而附带丢失 |

尤其不能把 `_work/MYGO321_MIGRATION_20260919`、`_work/CUBISM3_LOCAL_UPGRADE_20261003` 整根直接归为D1。可在以后抽取必要依赖/骨架并验证最终包后，把多数历史环境变为D2。

## 6. 哪些历史包是唯一源码或必要恢复依据？

本轮没有发现“必须解压某个历史Review ZIP才能拿到最新两处修复”的情况：修复集和基候选都已展开存在，安装归档也有修复副本。**不能由此证明任意其他历史包都无唯一内容**：未做所有ZIP/全部历史树的逐文件唯一性比对。

已确认必要恢复依据是锁定原宿主ZIP、LOCAL.13 INSTALL.1展开骨架和ISOLATION.3装配记录。候选薄Terre目录只有协议/测试所需输入，不是全Terre源码；最终“SOURCE”不能仅打包这份薄输入并声称能重建后端。旧公测、MYGO3.0.0/3.1.1/3.2.0并列发行线不被本次MyGO3.2.1合流自动替代；应按各线最新有效包及源码单独保留，空间表由总审计汇总。

## 7. 未来统一封装可消除什么重复？

把两处修复应用到**新副本**、收齐安装骨架/后端及其来源、固定依赖、保留必要宿主输入并生成一致manifest后，方可形成一套自包含封存源码和一套可恢复产品。完成冷解压、安装维护恢复及所要求的真实链路验证后，多个旧staging/cold/fixture、Review ZIP和每代node_modules可按D2退役；历史研究可降为参数/源码/关键结果，不要求每版完整运行环境。

当前不得直接复用ISOLATION.3的目标专属共装profile：它绑定隔离宿主绝对路径及文件哈希，`portableCompanionProofGenerated=false`。正式releaseRevision仍须替换占位符，重新生成product/build/adapter/release manifests。本轮不执行这些步骤，也不把历史技术通过写成作者视觉接受。

## 8. 是否依赖历史联接或外部硬盘？

**依赖历史工作区联接：是，四处已实测。** 四目标当前均在D项目根内，未发现候选source入口直接指向S/F/E；因此不能宣称最终候选源码直接依赖外部盘。也不能宣称全恢复完全不依赖其他盘：bootstrap原安装器位置、共享SDK来源/二级依赖及全部研究的外部素材尚未做完整闭包证明，须结合总审计链接映射。ISOLATION.3中的历史绝对路径和既有manifest是记录时点事实，不保证归档后的脚本可原位直接运行。

## 9. 哪些研究不应强行合流、值得独立保存？

| 精确目录 | 状态/价值 | 建议保护与精简方向 |
|---|---|---|
| `_work/ATTACHMENT_3D_PLANE_RESEARCH_20261013/runtime-candidate` | 独立SDK/3D平面/共享载体消费者，含semantic-refit、motion-r2/r3/r4/r5等真实核心 | K2：先保护整个研究源码/模型参数/来源；后续按manifest精简媒体和旧运行环境 |
| `_work/PERSPECTIVE_SEMANTIC_R1_20261015` | 用户否定固定佩戴几何，留反证价值 | K3：保留任务、物理审计、失败参数和关键对照；无必要默认永久留全环境 |
| `_work/PERSPECTIVE_MOTION_R2_20261015` | 共同运动改善但G2仍失败 | K3/K2：留源码引用、冻结参数、失败合同及关键结果 |
| `_work/PERSPECTIVE_MOTION_R3_20261015` | 有界艺术代理，鼻/耳/组合失败保留 | K2，保存共享载体/冻结五核心及反例；不冒称严格3D |
| `_work/PERSPECTIVE_MOTION_R4_20261015` | 当前研究推荐基线；用户部分正面反馈，+21远沿残差/速度未解 | K2，保留实际核心 `runtime-candidate/motion-r4-20261015` 及R4参数/验收/关键视频 |
| `_work/PERSPECTIVE_MOTION_R5_20261016` | A局部改善却全局回归，B数值联合失败，未选用 | K3，留A核心/数值B及失败记录；不强行并入最终产品 |
| `deliveries/Component-Layer-Feasibility-20260920` | Cubism2内部网格插层与真实局部遮挡独立可行性证据；当时Creator转头实验超时，未正式集成 | K2/K3，保存技术报告、probe源码/配置及关键帧，避免误称胸饰通用mask功能完成 |
| `_work/HAND_FORMAL_CREATOR_20261013` | 正式手部代码已合流，但用户调参与实际持刀演示证据独立 | 对用户附件/参数/Profile/PNG按K2保护；其余旧构建在核实合流和封存后D2 |
| `_work/BODYSUIT_SEAM_RESEARCH_20261018` | 独立连续衣料面、GPU/肩臂/颈腕/全身研究，未入产品 | K2：先保护研究源码、参数、参考及用户美术；派生预览可后续按来源重建 |
| `_work/BODYSUIT_SEAM_RESEARCH_20261018/祥子_OmniMan_改模工作区` | 可编辑PSD、生成器、私有resources及动态预览；整体不是软件缓存 | K2，尤其 `祥子_OmniMan_精修入口.psd`、workspace.json、tools、resources、用户修订；不能整体D1 |

R4报告明确普通PNG消费者用projectionLinear M，通用产品消费者尚未消费M（`REPORT.md:15–17`）；R5报告结论“没有合格替换版，R4仍为基线”。合流选择明确排除R4/R5和bodysuit。内部插层报告 `验证报告.md:7–11,24–27` 将SDK实验和正式保存/导出分开。紧身衣工作区 `工作区说明.md:3,25–37` 将可编辑PSD与builds生成结果分开，并明确未集成正式插件；底层mask兼容、全部接口美术与作者视觉不能从局部技术通过推定。

## 覆盖限制与下一轮建议

没有对所有历史包做唯一源码证明，没有重建候选、验证包解析、逐项认证SDK版本或做全node_modules硬链接审计；因此这里的K1/K2是保护依据，D2是附带明确前提的后续候选，不是删除清单。大小、唯一物理文件和可释放量以总审计统一统计为准，避免把本报告中的链接入口重复计算。

下一轮可执行任务应为：先在新目录装配一套自包含源码/恢复输入清单并固定版本，再决定正式封装与恢复验证范围。推荐GPT-6.1 Sol high（涉及持久安装身份、backend来源和共装证明），暂估主动60–120分钟，构建/复制与真实宿主GUI/用户视觉等待另计；本轮不自动开始，联网/下载/安装按新任务明确范围处理。
