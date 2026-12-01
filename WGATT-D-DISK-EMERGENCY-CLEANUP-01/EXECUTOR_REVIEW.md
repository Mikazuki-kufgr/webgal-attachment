# 清理执行器安全复核

记录：2026-12-01；只读检查 cleanup.py，未执行prepare/execute、未删除或修改源。结论：**基础边界正确；实际execute前建议修正两处执行期校验/停止条件。** 已即时通知主执行器。

## 已确认的安全措施

- `R=脚本所在任务记录目录`，`P=R.parents[2]`正确还原项目根。允许集只有D项目内指定旧软件根的严格子项，不能直接拿整个允许父根清空。
- prepare从精确selection去重父子候选，guard验证D盘/项目containment、逐祖先lstat拒重解析点；枚举不跟reparse。通过清单index关联roots，chosen与roots顺序一致，无明显index错位。
- 依赖保护使用当前protectedRootsAndFiles+allDependencyTargets、P1最终归档、P23纪念包。媒体/模型/用户目录、指定轻量记录被跳过。真实宿主不在ALLOWED，S/E不在范围。
- execute校验manifest SHA，逐文件复核FileID、大小、mtime及非reparse，使用unlink精确文件删除；没有rmtree、glob删除或递归删除辅助命令。
- 目录清理由最深路径开始，rmdir只能成功移除空目录，保护根/链接跳过，非空目录保持。

## 执行前需收紧

1. **prepare后子祖先可能发生变化。** execute只在开始guard一次各根，逐文件lstat只验证末组件，不能证明中间目录仍未换为Junction。应在每次删除前验证当前祖先链或使用有正确失效规则的安全父链检查；rmdir同样检查。构造p后还应断言rel非绝对、不含`..`且p位于原root，避免只依赖生成清单曾正确。正常稳定目录没有证明已发生此问题，但破坏性执行不应漏掉此门槛。
2. **70GB停止检查太稀疏。** 当前每5000个成功文件才查空闲，大ZIP或大DLL可使达到目标后继续删除显著内容。建议每个大文件后/累计预计释放128或256MiB后/合理时间间隔检查，达到70GB立即停止当前清单，并保留余项。只在批次前和每5000文件检查不能严格满足“达到就停”。

## 估值与素材边界提醒

单文件根分支没有加入`seen`，导致plan全局allocation_upper_bytes可能漏算单个ZIP，虽然roots里计入、删除选择不受影响，应修计量。硬链接首归属估值仍只能是上界，实际释放用卷空闲差分并说明其他活动影响。

material是防护网，不是来源证明：未识别命名的adaptation JSON/用户小脚本、源代码等仍依赖selection本身准确和显式保护闭包。不要把P3混合目录直接当无需剔除的整根批准。P23 JSON中的hold/decision须由主执行器选择精确清单时遵守；cleanup.prepare本身只读取path，不理解decision。

以上为本次代码版本审阅；主窗口修正后可做小范围静态核对，无需新增全盘扫描或真实删文件试验。
