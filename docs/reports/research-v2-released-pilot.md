# research-v2 缩减范围实验

Codex/assistant 于 2026-11-30 接续执行。用户已批准现有冻结 val 和 verified train 的发布范围，两份输入继续用于本轮。参数更新只使用 train。模型选择、排名导出和本轮效果分析使用 val，语义结果反映选模数据上的表现。 [正式发布](research-v2-formal-release-20261130.md) · [配对配置与输入摘要](../../artifacts/c-v2/released-pilot-20261201-v1/cohort.json)

## 运行范围

- N0、N1、N2、N3 各跑种子 42、43、44，固定 10 epoch，另保留 epoch 0；本机以 PyTorch CPU 执行。N0 先按标准 val 检索选择。同种子的其它方法按绑定与方向宏平均诊断、标准 val R@1、MRR 和较早 epoch 排序，R@1 门槛为同种子 N0 减 1 个百分点。
- 标准 val 为 1000 张图、5000 条原始查询。冻结语义 val 为 21 个源图，其中 19 个为主分析，BV09 和 BV11 是辅助绑定组。冻结训练为 51 个源图，训练池包含 27 个同义变体、2 组绑定编辑及其对应组件。方向组件为 0，缺少可比较的 N2 去关系监督实验。
- 冻结 val 的独立本地解析预测覆盖 21 组，14 组复用已生成的原预测，7 组重新生成。按源图宏平均，实体跨度/规范签名 F1 为 55.4%（21 组），属性绑定 F1 为 0%（20 组），有向关系 F1 为 2.4%（21 组）。这是独立解析器的评测结果，供各检索制品共用。 [独立解析回执](../../artifacts/c-v2/released-pilot-20261201-v1/parser-frozen-val/receipt.json) · [逐样本支持度](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/epoch0-baseline/semantic-evaluation/per-sample.jsonl)

## 初始化基线

N0 seed42 在 0 次优化器更新时，标准 val R@1 为 54.82%，MRR 为 0.667706。冻结语义 val 的属性绑定为 5/6，方向为 3/3；错误追加低于原句为 7/8，等长真假追加的正确项优先为 7/8，这两个 7/8 错在不同样本。九个同义对中有 5 对两句均命中 Top-5；完整排名的平均绝对差为 4.56。绑定主分析 3/4，两个辅助组均正确。下列看图记录及分数来自初始化制品，供后续训练后比较。 [初始化制品回执](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/epoch0-baseline/provenance.json) · [语义指标](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/epoch0-baseline/semantic-evaluation/metrics.json)

### 源图核对与初始化表现

下表中，名次为图库内固定源图的位置；“原句／同义”表示同一模型对两种写法的响应。图像事实由助手逐图核对，冻结标注和原审核记录留在原协议。 [源图接触表 1](../../artifacts/c-v2/released-pilot-20261201-v1/val-case-visual-evidence/view-1.jpg) · [源图接触表 2](../../artifacts/c-v2/released-pilot-20261201-v1/val-case-visual-evidence/view-2.jpg) · [源图接触表 3](../../artifacts/c-v2/released-pilot-20261201-v1/val-case-visual-evidence/view-3.jpg)

| 组 | 图像证据 | 初始化表现 |
| --- | --- | --- |
| V02 | 涂鸦滑板场，滑板手在台阶上方做动作。 | 原句／同义 1／1，日间高于等长的夜间版本。 |
| V03 | 穿浅蓝衣服的小孩坐在金属框椅上。 | 原句／同义 10／2，去掉存在句开头后进入 Top-5。 |
| V07 | 夜间土赛道上，多只穿编号衣的赛狗正在奔跑。 | 原句／同义 82／65，两种写法均未命中 Top-10。 |
| V08 | 粉色郁金香田中可见一人，背景有草地和树。 | 原句第 1；等长的单人与双人追加中，单人得分较高。 |
| V12 | 一只浅色狗在户外树篱边的窄路上跑。 | 原句／同义 3／5，户外追加高于室内。 |
| V13 | 岩壁上的攀登者贴着岩面，背景为山谷。 | 原句／同义 7／16；用 “ascends” 后跌出 Top-10。 |
| V15 | 跳台上空可见一位骑车者。 | 错误双人追加低于原句，但得分高于等长的正确单人追加；只看前一个比较会漏掉误判。 |
| V16 | 红衣人物正在向后弯腰。 | 原句／同义 6／4，补齐系动词的写法进入 Top-5。 |
| V23 | 白色卷毛狗从蓝绿色帐篷口出来，颜色分别落在狗与帐篷上。 | 正确绑定胜过换色错误；原句／同义 1／1。 |
| V25 | 两人在山上草地跃起，背景可见山谷和河流。 | 原句第 1；错误的室内追加高于原句，等长的户外追加仍高于室内追加。 |
| SV00 | 深色狗在前景，棕色狗落在后方，沙地上两只狗朝相同方向跑。 | “棕色狗追黑狗”高于反转，原句第 1。 |
| DV01 | 绿项圈叼球的狗在后方，另一只狗跑在前面。 | 原句胜过前后互换，原句第 4。 |
| DV02 | 小黑白狗在左后方，棕色狗在右前方，两只朝右奔跑。 | 原句胜过追逐角色互换，原句第 3。 |
| RV04 | 人物戴浅蓝帽、穿白夹克。 | 颜色互换的错误句得分更高，正确原句的源图名次为 229。 |
| RV06 | 网球场上人物穿白上衣、黑裙。 | 正确配色得分高于互换，原句第 1。 |

### 独立解析的错误来源

- V05 的黑狗在图中清晰可见。解析器将 black 挂在 dog 上，但字段使用 dog_color，金标字段为 color，严格绑定签名不匹配。V23 的白狗和蓝帐篷同样可见；该组还出现实体边界与 “is coming out of” 的谓词边界差异。
- SV00 原句区分棕狗与黑狗，解析器却把 brown、black 都挂在 “brown dog” 上，并遗漏 “is chasing” 关系。DV01 也缺少前后关系，DV02 的解析为空。这些是实际归属或关系缺失。
- V07 两种查询的源图都排在 Top-10 之外，独立解析器也没有抽取 “around” 关系。两个结果来自独立管线，现有对照无法把检索失败归因于解析输出。 [独立预测](../../artifacts/c-v2/released-pilot-20261201-v1/parser-frozen-val/predictions.json) · [冻结人工标注](../../data/semantic/frozen-val-v1/samples.jsonl)

## 配对训练的 N0 参照

三个 N0 均完成 10 epoch、20 次优化器更新，每次保留 11 份 val 选择记录。

| 种子 | 选中 epoch | 标准 val R@1 | 完整 MRR |
| --- | ---: | ---: | ---: |
| 42 | 10 | 55.00% | 0.669320 |
| 43 | 10 | 55.04% | 0.669530 |
| 44 | 7 | 54.96% | 0.668775 |

三个种子的平均 R@1 为 55.00%，样本标准差 0.04 个百分点。seed42 与其初始化模型相比，R@1 上升 0.18 个百分点，按 1000 个源图成簇的配对 bootstrap 95% 区间为 0.00 至 0.36 个百分点。该区间衡量这一个固定比较的 val 源图不确定性。 [所选制品和标准 val 排名](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/summary.json)

回归验收 207 项，206 通过，1 项因 Windows 符号链接权限跳过。语义专项 36 项全部通过。 [完整回归](../../artifacts/c-v2/released-pilot-20261201-v1/all-regression.log) · [语义专项](../../artifacts/c-v2/released-pilot-20261201-v1/semantic-regression.log)

## 12 组配对训练与导出结论

2026-12-01 验收完成 N0–N3 × 42/43/44 的 12 组训练和选中制品导出。每组均 10 epoch、20 次优化器更新，合计 132 次 val 候选核验（含初始化），并按同种子复验实际 corpus 摘要与逐微批曝光。12 份排名各包含 5000 条查询的完整 1000 图排序。 [逐种子结果总表](../../artifacts/c-v2/released-pilot-20261201-v1/val-results-report/report.md) · [候选、梯度与配对摘要](../../artifacts/c-v2/released-pilot-20261201-v1/run-provenance-audit/audit.json) · [模型与排名](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/summary.json)

| 方法 | 平均标准 val R@1 | 平均完整 MRR |
| --- | ---: | ---: |
| N0 | 55.00% | 0.669208 |
| N1 | 55.00% | 0.669201 |
| N2 | 54.99% | 0.669134 |
| N3 | 54.99% | 0.669139 |

12 个选中权重在预设语义指标上均为绑定主分析 3/4、辅助 2/2、方向 3/3、错误追加 7/8、等长真假追加 7/8、同义共同 Top-5 5/9。本轮未观察到预设语义指标改善。绑定的训练覆盖仅两个源图；方向没有训练组件且初始化在当前三个方向样本上已为 3/3。 [标准 val 源图配对区间](../../artifacts/c-v2/released-pilot-20261201-v1/paired-val-analysis/summary.json) · [语义配对和种子统计](../../artifacts/c-v2/released-pilot-20261201-v1/best-checkpoint-evaluation/compare-semantic/comparison.json)

对 21 张真实 val 图完成逐例分析。相对同种子 N0，出现 11 次一位的源图名次变化（1 次改善，10 次退化），未改变语义判别或 Top-1/5/10 命中。V07 在 seed43 的 N1 原句由第 78 名升至 77，seed42 的 N2 从 79 降至 80，两次仍在 Top-10 外。V12 的浅色狗同义句在 seed42 的 N2 由第 4 降到第 5。RV04 的蓝帽白夹克正确句在若干配对中退后一位，颜色互换错误始终得分更高。 [21 组同种子案例](../../artifacts/c-v2/released-pilot-20261201-v1/val-case-analysis/cases.md) · [11 条排名变化](../../artifacts/c-v2/released-pilot-20261201-v1/val-case-analysis/paired-changes.jsonl)

N3 的 seed43 和 seed44 中途停止，其中 seed44 在末轮排名校验出现一次 Python 类型异常。保留中断目录，按原配置在新目录从初始化重跑两组。seed43 复用 8 份、seed44 复用 10 份经过摘要核对的逐字节相同 checkpoint 验证，补算其余 3 轮和 1 轮。结果总表中这两组的总耗时为重跑进程用时，包含复用与重算。 [seed43 恢复回执](../../artifacts/c-v2/released-pilot-20261201-v1/recovery-20261201/N3-seed43/recovery.json) · [seed44 恢复回执](../../artifacts/c-v2/released-pilot-20261201-v1/recovery-20261201/N3-seed44/recovery.json)

## 本机离线演示验收

使用固定的种子 42 选中权重，本机执行 N2→E0→N3→N2；切回后 N2 的 Top-5 图像 ID、分数和制品身份完全恢复。检索过程中禁止外部套接字连接，Streamlit 实测显示三个模型共 15 张真实图，导出 JSON 只保留图像 ID 等便携字段。 [验收回执](../../artifacts/c-v2/released-pilot-20261201-v1/demo-val/verification.json) · [运行配置](../../artifacts/c-v2/released-pilot-20261201-v1/demo-val/config.json) · [查询导出](../../artifacts/c-v2/released-pilot-20261201-v1/demo-val/portable-query.json)

CPU 单次进程按 E0、N2、N3 顺序测量，每模型先预热四条查询，再测 20 次，图库 1000 图、Top-10。服务端到端热查询 E0 p50/p95 为 26.63/28.79 ms，N2 为 51.93/57.18 ms，N3 为 51.82/55.57 ms。首调用和编码、排序分阶段耗时分别记录。Streamlit 现有图像宽度参数触发了弃用提示，页面和图片验收通过。 [完整性能明细](../../artifacts/c-v2/released-pilot-20261201-v1/demo-val/performance.json)

## 正式 test 准备

配置与已发布输入固定后，按预设种子及 SHA-256 排序选择了 100 个 test 源图，每场景一个。已知历史接触为原 100 条 test 诊断草稿，选样时排除其 100 个场景组。新任务仅用于分配、标注和人工复核。正式 test 尚未冻结，未计算任何新 test 分数。 [选择回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-tasks-draft-v1/selection.json) · [原图任务页](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-tasks-draft-v1/review-board/board.html)

本地 Qwen 在固定的 100 组中产生 304 条候选，其中 95 条同义、100 对真假追加、9 条绑定编辑。Codex/assistant 又逐图筛选并补充 5 条方向编辑，保持选中原句、来源、任务分配及原草稿版本。第二版共 309 条候选，全部保留草稿状态。初标 A/B/C/D 各 25 组，配对为 A↔B、C↔D。尚缺真实初标和独立复核记录，评测门槛已实测拒绝该工作稿。 [候选包入口](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-review-package-v2/index.html) · [离线 ZIP](../../dist/fgir-research-v2-formal-test-review-v2.zip) · [草稿覆盖审计](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-review-package-v2/receipt.json) · [解压校验](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-review-package-v2-verification.json) · [门槛验证](../../artifacts/c-v2/released-pilot-20261201-v1/test-candidate-unreviewed-gate.log)
