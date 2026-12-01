# 原生元数据统计方法独立复核

记录于2026-12-01；依据 audit_native.py、NATIVE_PROBE.json、SCAN_ROOTS.json 及 METHOD_SAMPLES.json。这里只审方法和有界已有文件样本，不等待全树统计完成，不认证最终汇总数字。

## 结论

原版本卷参数少冒号，导致所有卷返回失败/serial=00000000；以 `(serial, FileID)` 去重会把D与S上恰巧相同的FileID误合并。**在所有扫描对象都是当前已登记D/S卷、旧重复组完整保留每个路径的前提下，只对旧重复FileID组重新按真实卷与FileID拆分，足以纠正这项错误，无须重扫全树。** 原单路径对象没有误合并，大小和分配仍来自正确目录记录。

但“拆组”必须完成下面所有派生修正，而不只是重新输出 HARDLINK_GROUPS.json：

1. 取得每个旧重复组的全部路径；逐路径 `os.stat` 与 handle `GetFileInformationByHandle` / `FileStandardInfo` 读回卷序号、FileID、EOF、AllocationSize、链接数。按真实卷身份+FileID重分组，不把卷参数失败的00000000当有效身份。核回读取失败必须列coverage gap并保守不输出精确释放量。
2. 更新 `unique_objects`、`unique_logical`、`known_allocation`、`unknown_allocation_objects`、真实 `hardlink_groups` 及 `hardlink_path_overcount`。原组各路径文件大小可能不同，不能继续用旧组首文件大小乘额外路径数；逐真实子组重算。
3. 对 DIRECTORY_STATS 和 summary.roots 的 `unique_first_logical`、`unique_first_allocation`，先扣掉旧组原首路径的旧贡献，再按各真实子组的新首路径加回。桶的 `allocation_unknown` 也须同样扣/加。压缩/稀疏未知应使用原记录的旧属性作为扣除依据；若当前handle已得有效分配值，可记录补测口径而不静默混淆。
4. 旧组 `groups` 是集合、顺序不可靠，不可用 `groups[0]` 推断原首桶；用旧 `paths[0]` 按 SCAN_ROOTS 的精确root匹配和同一 `group(rel)` 函数恢复旧首桶。目录/根若重叠应按旧枚举label记录，不能只用首个前缀猜归属。
5. `LARGEST_FILES.identity` 原为错误卷身份字符串，应替换或明确标旧身份不可用。其每路径logical/allocation本来不受跨卷误合并影响。卷起始快照修正为新核回数据时必须写为“补测时点”，不要伪装成扫描开始时空间。
6. 路径文件数、路径逻辑字节、extension统计、NODE_MODULES路径统计、路径大文件排行、目录数、reparse/error/offline计数不依赖去重身份，不需要因为这个bug重复扫描；后处理若发现扫描期间真实文件变化，另记漂移，不能把扫描时路径逻辑量与后来内容无说明混合。

每桶 `unique_first_*` 表示扫描顺序中的首次归属，**不是这个桶被删后可释放空间**。跨桶硬链接只能归一次；保留桶仍有链接时删除另一桶不释放该对象分配量。源代码没有统计全部卷内未扫描路径的硬链接，因此即使扫描内唯一，也未必是整卷最后一个链接；释放量仍须用handle链接数或外部引用边界限制。

建议最终标注：默认数据流分配大小，排除ADS、目录/MFT等元数据；非原子快照。compressed/sparse没有有效补测时仍unknown；它们的逻辑大小不冒充物理占用。卷序列号不是全球唯一标识，本机D/S已实测不同，可用真实盘符/卷GUID加强键值。

## API结构和偏移核对

class 37 是 FILE_ID_BOTH_DIR_INFORMATION。Win64本机ctypes结构实算与代码常量一致：

| 字段 | offsetof |
|---|---:|
| NextEntryOffset | 0 |
| FileIndex | 4 |
| CreationTime | 8 |
| LastAccessTime | 16 |
| LastWriteTime | 24 |
| ChangeTime | 32 |
| EndOfFile | 40 |
| AllocationSize | 48 |
| FileAttributes | 56 |
| FileNameLength | 60 |
| EaSize | 64 |
| ShortNameLength | 68 |
| ShortName[12] | 70 |
| FileId | 96 |
| FileName | 104 |

因此 `<qqII` 从40读EOF/分配/属性/名称长度，`<Q` 从96读64位ID，104开始按UTF-16LE和字节名称长度切片均正确。FILE_STANDARD_INFO 的本机结构大小24，Allocation0、EOF8、NumberOfLinks16、DeletePending20、Directory21，读回使用 GetFileInformationByHandleEx 类1。

可作为健壮性增强的边界：迭代应断言 `off+104+nlen<=io.Information`、nlen偶数、next offset向前且在返回buffer范围内；现有代码没有这些断言。但没有证据表明本次有效NTFS返回触发错读，不需要因此重扫。文件ID取64位适用于当前NTFS扫描；不能把此方法无说明推广到需要128位身份的其他文件系统。

## 已执行的只读交叉核验

`method_samples.py` 只查询已有文件和必要父目录元数据，没有读取媒体载荷、造fixture或全树重扫。原始数值与精确路径保存在 METHOD_SAMPLES.json。

- D盘 PROJECT_CONTEXT.md：2634B，分配4096，Nt/`os.stat`/handle的EOF与FileID一致。
- S盘11/26入口小文件：1215B，分配4096，三方EOF/ID一致。
- Premiere母版所在目录的最大直接MOV：519324397B，分配519327744，三方EOF/ID及Nt/handle分配一致。这是该直接目录最大，不宣称全项目最大MOV。
- 已有透明讲解MOV硬链接对：各路径3176301763B，分配3176304640，Nt/`os.stat`/handle一致；同S卷、同ID281474977205013、handle链接数2。
- D卷serial 52631E7B，S卷serial 6635E093，均NTFS且volume_ok。5个样本的size_pass/allocation_pass/id_pass全部True。

这证明本机的批量结构偏移、两卷身份和典型大/小文件与硬链接读法一致；它不等于每个扫描目录逐文件独立复核。最大MOV若需全项目排行第一样本，应从最终LARGEST_FILES选择再做一次handle检查，仍不必重扫。

## 扫描完成后最终复核（2026-12-01 18:15:36 +08:00）

读取最终 correct_identity.py、VOLUME_IDENTITY_CORRECTION.json、METADATA_SUMMARY.json、DIRECTORY_STATS.csv、HARDLINK_GROUPS.json 与 LARGEST_FILES.csv，并以独立脚本重算不变量。结果见 METHOD_FINAL_INVARIANTS.json：18项检查全部通过，1031桶、5517真实同卷硬链接组、15522组内路径。

- 各桶files/path_logical/unique_first_logical/unique_first_allocation/allocation_unknown之和与全局汇总一致，各根五项计数也逐项相符。
- 唯一对象数=路径文件数−各组额外路径数；逻辑超计量=各真实组logical×额外路径数=路径逻辑量−唯一逻辑量，均一致。
- 所有桶非负且唯一逻辑不大于路径逻辑；所有组为单盘符，实际D/S卷serial正确；组身份无重复、组内路径未被重复分配给其他组。
- 原扫描错误卷serial没有产生实际跨卷FileID碰撞，cross_volume_extra_objects=0，修正前后全局字节/对象量相同。因此本轮不存在须重分配的跨卷首桶贡献，前段所列跨卷拆组实现边界没有影响本次最终数字。

最终全扫描范围内最大MOV（从前500大文件表按扩展名筛选，而非把更大的GSOV ZIP当MOV）是：

`S:\WebGAL_Attachment_Public_Beta_Video_Complete_20261114\04_既有S资料\公测视频工作区转存-20261018\WV\out\第一部分爱音讲解-透明背景.mov`

扫描记录、Nt目录、os.stat和handle EOF均为8752370813B；扫描/Nt/handle分配均8752373760B。Nt与stat FileID均281474977205615，修正身份6635E093:281474977205615；handle链接数2。仅查询该已有文件及必要父目录，无解码或全树重扫。

**校正文案限制：** correct_identity.py只有在旧组跨盘时调用info()补测代表；本次跨盘组为0，故不能声称“5517组逐路径/代表均重新以handle核验”。实际完成的是组盘符拆分检查、真实卷serial替换、已有桶/汇总重算，以及本文记录的有界独立handle抽样。VOLUME_IDENTITY_CORRECTION.reason中的泛化说明应按此理解或调整，不扩大为逐文件重认证。
