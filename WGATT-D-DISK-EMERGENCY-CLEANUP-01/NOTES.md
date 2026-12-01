# 优先级1：MyGO 3.0.0 / 3.1.1 / 3.2.0只读清理审查

本文件是紧急清理授权下的子审查证据。最终操作由主窗口统一执行，本子审查删除0、解压0、运行历史软件0、大包重哈希0。机器清单 `PRIORITY1_PLAN.json` 已列74个互不重叠的精确子目录，**没有三宿主父根整体删除项**。

新用户指令允许永久退役旧软件fixtures/build/staging/source-staging/中间包及无共享用途的依赖，最低保留现有每宿主最终INSTALL/SOURCE两ZIP与轻量记录。昨日方案B要求先保留展开SOURCE/INSTALL/最终回调环境的条件不再强加于本次；因此packaging内最终展开副本与delivery内cold-extracted均已进入本次候选，无需先重新封包。

## 最终ZIP保护

已读取三份DELIVERY.json，当前六ZIP均存在，精确长度与该回执一致；已记录当前fileID/mtime和历史SHA，没有将旧SHA说成今日重验。

| 宿主 | 最终目录（各保留INSTALL/SOURCE两ZIP） | INSTALL字节 | SOURCE字节 |
|---|---|---:|---:|
|3.0.0|`_work/MYGO300_FROZEN_BETA_MIGRATION_20261011/delivery/MYGO300-FROZEN-BETA.3`|86,083,483|49,580,117|
|3.1.1|`_work/MYGO311_FROZEN_BETA_MIGRATION_20261008/delivery/final4`|86,027,328|49,758,102|
|3.2.0|`_work/MYGO320_FROZEN_BETA_MIGRATION_20261011/delivery/final3`|86,641,225|101,587,861|

完整文件名、SHA和回执路径均在JSON。根级任务书、报告、脚本、FEATURE_MATRIX、delivery直接记录、publication与evidence轻量记录均未列入删除。最终两包的历史冷解压内容核验覆盖及forbiddenModelOrSDKPayloads=0复用DELIVERY记录，不重读压缩包。

## 候选性质与保护例外

候选是直接枚举到的packaging各精确子目录、build下生成目录、build-output/backend、311 fixture-build下生成目录、最终delivery的cold-extracted、runtime-fixture各运行副本内的`assets`生成引擎目录。保留build直接JSON来源记录，没有使用删除通配符，没有父子双算。

runtime-fixture生成脚本证明game来自冻结私有手部验收游戏，lib是SDK，assets来自该任务build/engine；本轮只选择assets。**game/lib、fixture完整宿主、hosts、fixture-source、inputs均没有自动纳入删除**，因为它们混有模型/素材、外部来源或尚未逐项确认的私有材料；这一保护源于本次“模型素材/用户独有内容”边界，非昨日必须保留全部软件展开环境的要求。fixture_assemble.py中的“用户资料保留”有合成canary，但不能据此认定整个fixture内所有用户路径都是合成文件。

plugin/shared/terre/installer与15/16专项及evidence目录暂未选入，保留轻量记录、独立修正代码和未充分确认的共享用途；本轮优先已明确的大型生成副本，不为多删少量文件扩大成源码/资料全清。

## 必须保护的实际共享目标

复用当日审计LINKS.json并重新查询根链接元数据，300的两个入口仍指向311实际依赖：

- `MYGO300.../node_modules` → `MYGO311.../node_modules`
- `MYGO300.../terre/node_modules` → `MYGO311.../terre/node_modules`

继续查询确认311这两处**本身仍是Junction**：根node_modules指向旧PUBLIC-BETA的`08_host-rebuild-smoke/sources/webgal-mygo/node_modules`，terre/node_modules指向MYGO321的`target-webgal-mygo-terre/node_modules`。JSON已追加realpath最终解析目标保护，不能只保护中间别名。320根node_modules是普通目录，历史记录的547个包目录复用发生在内部，不能误称根目录也是Junction；本子审查暂不选择它。只删除联接入口通常没有相应大数据释放量；本方案不把这些共享目标体积计入74项。已知入链审查来自当前项目统一链接清单，不宣称覆盖未记录的其他磁盘快捷方式或外部软件动态路径。

执行前主窗口须复核精确路径仍位于三任务根、保护ZIP大小/身份未变、无活动占用、无新混入的用户唯一材料；遍历遇reparse不跟随，遇模型/用户创作/独立研究等未预期内容应跳过该项并记录。预计释放量使用现有当前统计关联或主窗口执行计数，不能把11/03已冷存的历史体积再次当作D现存空间。本子审查没有新全树扫描。

## 最新授权补充：其余普通软件源码组

主窗口转达用户允许放弃旧宿主独立开发/构建/验证能力后，新增 `PRIORITY1_REMAINDER_PLAN.json`，19个精确ROOTS为三个任务各自的hosts/plugin/shared/terre/installer/distribution-template，以及320/node_modules。这些替代本文件前文“本轮暂未选入”的普通软件部分；素材、独立研究、轻量记录和共享依赖目标保护仍保留。

只读取六包中三份最终SOURCE的ZIP中央目录，没有解压、读取成员payload或重哈希。三包均含对应源组：300 hosts共1070、plugin205、shared111、terre504、installer15、distribution-template1733文件；311分别1085/201/111/515/15/1733；320分别1259/202/111/618/15/1733。与300/311 source-policy及320 installer-stage-source.py的封源组一致，足以支撑普通历史软件源码组退役，不需要保留每根可独立启动的开发环境。

这是组级封源覆盖依据，未声称当前每个临时文件与ZIP逐字节一致；执行器仍须应用全局图片/模型/音视频/game/scene/Profile/attachments及轻量报告保全、已知shareddeps闭包。遇无法迅速确认的独有功能/研究代码跳过。build-tools整根不选，因为SOURCE只封入5–9个指定工具文件，其余一次性修复脚本是否独有不能迅速确认。300/311根node_modules仍为别名不选；320普通node_modules作为旧依赖缓存可选，但不跟其中包链接、不删除共享目标。不为60GB目标把素材混入软件退役。

## 限定fixture标准资源副本线索

`PRIORITY1_FIXTURE_RESOURCE_SOURCE_MAP.json` 仅从三个历史fixture复制manifest读取路径与来源，并对212个限定templates资源对做当前source/copy size元数据检查，不扫描树、不读payload。206项尺寸与历史记录同时相符，可供主窗口必要的定向字节比对：300默认WebGAL_Template 42项、311源构建模板117项、320源构建基线47项。311另4项尺寸变化、2项来源或副本缺失已标skip，不能按整组“仍相同”处理。来源真实宿主/fixture-source/host-baselines全部只读保护；来源size相符不是字节相同，READY仅是下一步局部对比候选。

没有把311/320源构建baseline冒称官方Windows发行。300用户提供宿主的Derivative_Engine/MyGO3.0.0含10,402个图片/模型类历史条目，虽然真实源根仍存在，但无法迅速证明其为纯官方且不含社区/用户素材，整组跳过。runtime-fixture/game由冻结私有手部验收游戏复制，亦不纳入“纯官方模板副本”例外。该限定研究不授权整库模型、authoring、用户game或视频素材退役。
