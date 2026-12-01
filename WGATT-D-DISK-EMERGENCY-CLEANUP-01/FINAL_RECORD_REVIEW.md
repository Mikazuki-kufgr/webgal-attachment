# 清理最终记录结构审阅

最终补写：2026-12-01；本审阅只读8个RESULT小文件、PLAN小入口与FINAL_PROTECTION_CHECK摘要，并复用先前脚本/压缩结构审阅。未通读700k清单、未扫描源目录、未执行删除或重新核验项目。机器结论见FINAL_RECORD_REVIEW_RESULT.json。

## 最终结论

**记录结构通过；已知低风险候选收口，但60/70GB目标均未达到。** 主RESULT最终状态为SAFE_CANDIDATES_EXHAUSTED_BELOW_TARGET，20:50:23记录D空闲40538419200B（40.54GB），activeBatches为空。不能将这一结果写作“磁盘目标完成”或仍在IN_PROGRESS。

8批均BATCH_COMPLETE，合计删除722541文件、38949692377逻辑B，与同步RESULT一致。B02保留297条PROTECTION_CHANGED失败，其余7批失败0；每批PLAN.files均等于removed_files+len(failures)。BATCH_COMPLETE是候选遍历完成，不是所有保护条目均删除。

## 精确路径与压缩追溯

8份FILES.jsonl.gz、对应完整PLAN gzip均存在，小PLAN保留根顺序与精确root路径。文件记录的index+relative可重建原路径；先前已对01..05各抽首条确认结构。全部8批PLAN/RESULT的manifest_sha256字段一致，明确指向解压后的JSONL字节。full_preexecution_details和full_details_uncompressed_sha256保存完整dirs/skips依据，不因小入口去长表而丢失。

archive_logs脚本的压缩后解压SHA校验及元数据限定范围已在先前审阅；本轮仅核存在性与字段关联，没有伪称再逐份解压重hash。8批均非STOPPED_TARGET_REACHED，无部分消费清单歧义；若将来部分消费，需只取已消费前缀扣失败。

## 范围保护与最后核验

复用之前对精确selection、D项目允许后代、保护依赖闭包、用户素材/authoring/workspace及轻记录过滤、重解析祖先拒绝、逐文件身份和mtime复核的静态审阅；没有rmtree。最终RESULT已区分no_reparse_links_removed与hardlink_policy，不能将删除硬链接路径描述成完全未触碰任何链接。

FINAL_PROTECTION_CHECK最终PASS，5801检查、0失败（20:48:59），覆盖保护根/依赖目标/链接、六个最终ZIP身份、纪念包、原宿主ZIP及四个小源SHA；不是全项目内容健康或完整构建认证。CURRENT_MODULE_VALID由主窗口报告，本轮不重复执行。

B07的空目录清理延后，保留空壳；B08未延后，实际移除423个空目录。媒体/用户内容继续保留，不需要为清空空壳继续扩大删除。

## 空间与审计旧数字边界

实际最终D空闲40538419200B；基准空闲6515814400B，观察净增34022604800B。各批free变化合计36727644160B，与删除逻辑38949692377B是不同口径。其他并发写入及文件系统分配/硬链接使它们不能互换，也不能把计划allocation_upper_bytes当已释放或把逻辑删量加到基准宣称达到60GB。

旧18点审计总量只作清理前快照；已由POST_AUDIT_CHANGE_REGISTER标记受影响前缀/oldTotalsAreCurrent=false。本次未做清理后全项目重扫，不能给出新的全项目精确占用。安全候选不足时保持保护边界并报告目标未达，不能为了数字自动扩大到研究、媒体、共享或其他宿主。
