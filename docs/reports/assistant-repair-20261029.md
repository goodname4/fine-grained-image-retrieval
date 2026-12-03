# research-v2 修复与补充验收

日期：2026-10-29。执行者：Codex / assistant，本会话。此前确认的两处工具漏洞和T085判断已修复；补充了真实方向候选、助手看图意见和对应简单原句的解析。正式研究阶段仍未完成。原始目录、旧审核意见、冻结目录和ZIP均未覆盖；没有提交、推送、调用外部AI推理、启动其他会话或执行正式test。

## 已修复与实测

| 问题 | 修复及证据 |
| --- | --- |
| 逐组拒绝数恒为2 | 改为实际`items`列表长度；回归比较逐sample及总和。原val错误合计60订正79，原train200订正292。订正仅写入新erratum文件，原生成器源码/原始输出/JSON均保留 |
| 追加控制对跨图误配 | 按sample_id＋control_pair_id检查恰好一真一假；缺ID、缺项、重复、不适用分别记录。结构完整对与独立审核可用对分开计数，助手数据不会凭配对结构成为已独立审核数据。跨源图、跨pair ID、重复、not_applicable及非法草稿ID反例通过 |
| T085身份不确定 | 实际重新查看原图后，将原句性别/颜色映射和绑定负例暂缓为uncertain；新review保留旧review，决策保留previous_decision，源组整体退出筛选，未只删除负例仍保留不确定正例 |
| 生成器无效编辑 | 不再交换同一对象的颜色排列或不同属性类别；拒绝同义的无区别不定指主客交换、无生施事、非支持的对称/处所谓词。支持保留进行时及限定的事件地点；不把衣着归属短语当事件地点搬走 |
| 解析与文本质量 | 拒绝孤立颜色、功能词、动作充实体；属性不再任意归到附近前一个实体；共享名词不任意匹配第一个对象；谓词须处于主客之间，属性词不充谓词；追加文本补句间标点。仍不声称规则能保证完整或正确解析 |

最终验收环境：`.venv-abcd-acceptance`，Python 3.14.2。全套 **200项，199通过，1项Windows符号链接权限跳过，51.736秒**；生成专项26项、审核接收专项10项通过。此前系统Python运行199项时跳过32项可选依赖测试，保留日志但不作为完整环境验收依据。`git diff --check`通过（仅既有换行规范提示）。

验证脚本逐文件核对历史摘要、新版JSONL结构和图片字节、审核页图片摘要、组件与同一次编辑的对应关系、train/val不交叉，以及新解析预测与生成输出的一致性。正式train预检仍接受0/排除85；val冻结正确拒绝assistant，未留下冻结输出。合成反例只用于工具回归，没有当成真实语义成绩。

## 当前数据及边界

| 工作包 | 完整源组 | 助手筛选源组/变体/组件 | 说明 |
| --- | --- | --- | --- |
| `pilot-val-assistant-reviewed-v3` | 30 | 23 / 44 / 1 | 保留既有助手审核版，绑定1、方向0 |
| `train-assistant-reviewed-v3` | 100 | 85 / 137 / 2 | 新退回T085；绑定2、方向0，原句uncertain现15组 |
| `val-direction-assistant-reviewed-v1` | 3 | 2 / 2 / 2 | 2个方向对照，另1组身份/品种不确定 |
| `train-direction-assistant-reviewed-v1` | 6 | 3 / 3 / 3 | 3个方向对照，另1组品种不确定、2组交换后仍等价 |

以上四份是不同来源的工作包，未合并成正式训练或评测集合。方向补充按原始query-ID顺序、每split第一条合适原句、每split至多6张新图的文本规则选择；没有读test图文或模型分数。实际只有3张val符合选择条件，保留完整筛选排除理由。它们不自动替换原30组任务，不把补充2组当作补齐了原试点金标。

实际查看9张补充原图，保留5个方向对照；已记录每组图像依据、图片和接触表摘要。保留对照的两位动物/人鸟身份可区分；“一只狗追另一只狗”的两条互换只重新命名不定指角色，不构成方向条件。所有新增判断均标assistant，无真实human或独立二审声明。5条保留的简单原句已补实体、原文属性和显式事件地点关系，完整性判断仅属于assistant；组件覆盖整个原句，不能据此宣称细粒度监督带来收益。

同时将**原始本地模型输出**用修复后的规则重新处理，实际没有重跑模型：

| 新候选目录 | 源组/变体/拒绝条目 | samples SHA-256 |
| --- | --- | --- |
| `pilot-val-candidates-v5` | 30 / 92 / 89 | `3dcdec2db4b8a745af0258adb7b463ee4a5373e85d7e56e68699b6cf82b234ea` |
| `train-candidates-v4` | 100 / 299 / 348 | `4732c5509ab72a23ffbc59ac7dc17e9a45018e4e38764caa3ca0127752aef472` |

新的拒绝总数包含新规则拒绝，与历史79/292的统计订正不是同一项。每份目录保留逐组拒绝、原始模型输出、原模型权重/提示词摘要、新后处理源码快照及历史推理源码摘要；raw-outputs逐记录与历史文件一致。`backend.mode`明确为`recorded-output-replay-no-inference`。过程中生成的中间候选v3/v4（val）、v2/v3（train）亦保留，以上表为最终重放交付。

预测另存`pilot-val-parsing-predictions-v4/predictions.json`、`train-parsing-predictions-v3/predictions.json`，均来自本次未审核重放候选，不取助手修订解析或金标。**重放候选没有重新逐图全审，不能按sample ID把旧审核状态直接移植到变化后的候选。** 既有审核版仍绑定其原候选输入摘要。

## 实际路径、交接与重建

所有下列数据目录位于`data/semantic/`，不随普通Git提交传输：上面六个候选/审核目录、两份新解析预测，以及`val-direction-supplement-v1/`、`train-direction-supplement-v1/`的原始规则候选。每份审核目录均含完整/筛选JSONL、决策、排除原文、摘要；SHA清单在各自`review-summary.json`中。

- 新全量决策：`docs/reports/assistant-review-20261029/decisions-v3.jsonl`；补充9组：同目录`direction-decisions-v1.jsonl`。旧decisions-v2完整保留。
- T085新审核页：`artifacts/semantic-train-assistant-reviewed-v3/board.html`；补充页：`artifacts/semantic-val-direction-assistant-reviewed-v1/board.html`和`artifacts/semantic-train-direction-assistant-reviewed-v1/board.html`。
- 统计订正/原文件摘要/9图复核表/测试日志：`artifacts/assistant-repair-20261029-v1/`；补充候选实际生成时的规则和脚本源码快照在其`supplement-generation-source/`，摘要与原候选provenance一致。该快照保留了后来又被加强的旧规则，不能用现在的脚本字节冒充当时字节。
- 结构、来源、train门槛和val冻结实测：`artifacts/assistant-repair-verification-20261029-v1/verification.json`；精简追溯副本：本报告旁`assistant-repair-20261029.json`。
- 新资源包：`dist/fgir-assistant-reviewed-20261029-v3.zip`，摘要见同名`.zip.sha256`及`artifacts/assistant-repair-20261029-v1/package.json`；包内`assistant-review-manifest.json`逐文件绑定SHA。包附源数据元数据、139张实际图片、审核页、原候选和源码，原v2 ZIP不覆盖；不包含CLIP权重或正式N模型。历史test元数据随原源包保留用于验证源清单，未选择或运行正式test。

本轮实际执行的脚本：`python scripts/repair-assistant-review-20261029.py`、`python scripts/replay-semantic-generation-20261029.py`、`python scripts/prepare-direction-supplement-20261029.py`（发布val后遇一次Windows目录重命名拒绝，单独`--split train`重试成功）、`python scripts/review-direction-supplement-20261029.py`、`python scripts/verify-assistant-repair-20261029.py`。这些是实际运行过的脚本入口，没有虚构新注册CLI。补充候选旧版可用包内实际源码快照重建；现在规则更严格，可能主动拒绝旧等价候选，不能要求当前生成脚本复现旧缺陷。

换机优先传上述ZIP并核对摘要/成员清单；缺包时须取得原真实源包、原始本地模型输出及审核版输入，再在新的输出位置重建。脚本拒绝覆盖已有版本。验收可运行`python scripts/verify-assistant-repair-20261029.py --output artifacts/repair-check-new`；完整回归用已准备可选依赖的环境执行`python -m unittest discover -s tests -v`。不以synthetic或重命名助手身份填补缺失数据。

## 尚未完成

1. 原130组完整解析仍未逐条补齐和核验；新规则清理和5条补充简单解析不代表全部完成。基础原句现在22组uncertain，补充还有2组身份不确定；保留拒绝与排除，不能强造真值。
2. 现有方向对照仅val2/train3、绑定对照val1/train2，数量和组件跨度不足以证明可做有说服力的关系消融；仍需补充覆盖、质量和真实核验。
3. 仍无独立human val金标及符合既定协议的train发布/人工抽检，`train-verified-v1/samples.jsonl`和`frozen-val-v1/protocol.json`未产生。助手可以完成候选与意见，不能冒签真人或独立复核。
4. C的15组正式训练、D正式分数及N2/N3真实切换、A正式test与12例真实效果分析仍依赖上述数据和配置冻结；本轮未以开发两步权重冒充这些交付。
