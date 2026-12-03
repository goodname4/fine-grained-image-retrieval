# research-v2 A/B/C/D 联合验收

日期：2026-10-29。执行者：Codex / assistant（本地联合验收，不是人工金标审核人）。结论：**A工具、C可导训练和D制品接口通过本轮代码回归；B生成器发现未覆盖的异常输入缺陷，退回补修。真实数据、正式N实验、正式评测及最终服务验收尚未完成。**

## 拉取范围与验收边界

开始时工作区干净，原HEAD为`22efaf5`。执行`git fetch origin`后，先快进到`origin/main`的`342ba1e`，再快进到包含C/D工作的`origin/feat/d-retrieval-app`的`526374e`。C的`c377cec`和D的`ddc0faa`、`2f9e483`均在当前祖先链中，没有丢弃本地修改或创建合并提交。当前本地main比origin/main领先4个已有提交；未提交、推送本轮验收修改，也未开启其他会话。

本轮实际执行代码回归、CLI检查、真实源工作包图片字节校验、未审门槛检查、正式实验预检及额外异常输入探测。没有代替真人标注、运行正式训练、访问正式test或重跑真实模型演示。Git中的C/D真实开发日志作为历史证据审阅；未取得对应原文件的检查不称为本轮真实制品复验。

## 本轮实测

另建`.venv-abcd-acceptance`，复用本机torch/NumPy，仅在该隔离环境安装transformers及依赖，没有升级系统环境。Python3.14.2、torch2.11.0+cpu、transformers4.57.6、NumPy2.4.1、Pillow12.3.0；测试设置离线，使用本地tiny-CLIP的项目明确保留synthetic性质。

| 检查 | 结果 |
| --- | --- |
| 全套unittest | 173项，172通过，1项Windows符号链接权限跳过，0失败/错误；51.213秒 |
| A语义专项 / B生成专项 | 36 / 10项通过（已包含在全套中） |
| C LoRA/损失 / D制品导出专项 | 21 / 9项通过（已包含在全套中），本次没有因缺依赖跳过 |
| 新版CLI | A/B的8个及C/D的5个，共13个`--help`正常退出 |
| 本机真实源工作包 | 30张val图片字节核对通过；分工8/8/7/7；8条assistant原句预审、22条draft、0条human初标 |
| 未审门槛 | eval、train、freeze均拒绝，冻结拒绝后没有留下输出目录 |
| 正式实验`--check-only` | BLOCKED；本机缺基础CLIP、train图片缓存、核验train样本、独立冻结val；D回调已可解析 |
| 新增异常探测 | B解析器的3种空关系字段均抛出IndexError；现有全套测试未覆盖，不能因全套绿灯忽略 |

实测命令（输出目录须选新版本）：

```powershell
.\.venv-abcd-acceptance\Scripts\python.exe artifacts/abcd-v2-acceptance-20261029-v1/audit.py
```

该审计脚本包含与`python -m unittest discover -s tests -v`相同的全套发现规则、13个CLI、实际数据门槛和缺文件检查。此次证据目录为`artifacts/abcd-v2-acceptance-20261029-v1/`：`audit.py`、`all-tests.log`、`acceptance.json`、`commands.json`、`artifact-inventory.json`、`local-review-state.json`、`malformed-generation-probes.json`及逐命令日志；目录被Git忽略，换机须复制或另选目录重跑。精简证据另存本报告旁的`abcd-v2-acceptance-20261029.json`。

## 各角色结论与未完成项

| 角色 / 任务 | 已有交付及本轮判断 | 仍未完成 / 解除条件 |
| --- | --- | --- |
| A-V2-01/02/03 | 源图绑定、配对排名差、金标/评分一致性回归通过，保持DONE | 工具通过不能代替数据和研究结果 |
| B-V2-01 | 生成/拒绝记录/审核导出代码和10项测试通过；历史报告称产出30组、99变体、10units | **退回READY补修**：空关系字段使整批中断；另需接收真实候选文件和生成来源，复核字节摘要；生成时源码只记`22efaf5-dirty`，尚需可追溯源码摘要/快照证据 |
| H-V2-01 | 分工及原助手预审保留，未发现真人完成证据 | WAITING_HUMAN：约30组真实初标、另一位真人独立复核、争议裁决与各现象覆盖/排除审计 |
| B-V2-02 | 通用生成器可复用，train独立抽样/导出尚未交付 | READY：从train独立构建、真实图像核验、自动核验时的真人抽检，交付`data/semantic/train-verified-v1/samples.jsonl`及不可变版本/摘要；val候选不可复用为train |
| C-V2-01 | 可导LoRA、训练CLI、冻结和重载专项通过；Git留存真实16张train图两步日志与审计，保持历史DONE | 本机未取得C原best/last及开发ZIP，不能声称已逐字节重载原制品；开发两步不是正式N0成绩 |
| C-V2-02 | 损失、多正例、共同文本曝光、N0—N3/去关系配置、配对编排和D回调接口通过专项 | BLOCKED：需B核验train、A独立val与真实本地资源；之后完成N0/N1/N2/N3/N2-no-relation × 42/43/44共15组正式实验及全部选模/失败/成本记录 |
| D-V2-01 | receipt/run-v2、严格重载/错配拒绝及旧v1回归通过；Git有D调用C接口另行重建的真实开发证据，保持历史DONE | 本机缺实际导出和索引；C原ZIP未核对，D重建不能冒充C原包；需按资源交接清单接收并核验 |
| D-V2-02 | 逐项语义分数、完整排名导出及验证回调的synthetic联调通过 | BLOCKED：需A frozen-val与C正式checkpoint，逐method/seed导出真实分数/排名，实际运行A evaluate/compare；B解析预测未提供时parsing仍缺测 |
| D-V2-03 | 注册表、缓存隔离、synthetic N2→E0→N3→N2通过；历史真实验收只有E0/N0-development | BLOCKED：需真实正式N2/N3权重，完成真实切换恢复、Top-K图片、离线及完整p50/p95；本机未接收资源包，不能承诺`start-v2.cmd`立即可用 |
| A-V2-04 | 校验/冻结工具及拒绝门槛正常 | BLOCKED：H真人金标和覆盖/排除审计到位，另存并冻结`data/semantic/frozen-val-v1/protocol.json`及绑定成员 |
| A-V2-05 | 评测/比较/源图bootstrap工具可用 | BLOCKED：真实val评测；配置与选择规则冻结后构建独立test并真人互审冻结；完成正式检索/语义评测、多种子统计及至少12个真实改善/失败/退化案例 |

N2-no-relation仍是method=N2，当前A语义比较按method/seed分组，须单独报告该消融，或以后有据扩展experiment_id分组；不能混入同一比较触发重复键。解析预测缺测不能抄金标补齐。

## 本轮发现：B空关系字段中断整批（P2）

位置：`src/fgir/semantic_generation.py:191`、`:197`、`:213`。`parse_lines`直接读取`subject.split()[0]`或`phrase.split()[0]`，在确认字段非空之前就下标取值。可直接复现：

```powershell
python -c "from fgir.semantic_generation import parse_lines; parse_lines('RELATION: | chases | dog', 'A cat chases a dog.')"
```

`RELATION: cat | chases |`和`RELATION: cat | chases || dog`同样报错。`generate_semantics`没有捕获这一异常，因此单条畸形LM输出可中断整个工作包。应先验证主语/宾语/中间字段，将不合法行记入逐项拒绝，并增加三个分支及整批不中断的回归。该问题没有证明历史99个变体无效，但足以撤回生成器“异常输出可逐项拒绝”的完整验收。本轮仅验收，未展开B开发修复。

## 本机缺文件与交接顺序

本机现有辅助源工作文件SHA-256为`33d44c2bd2c8e142e768bd6544fa0d664a83b1bd4b9ddd7b6dd59cedfbc49beb`。B候选并未随Git来到本机：历史报告的30组/99变体仅作已报告交付，不套用成本机当前统计。优先接收以下忽略文件，不能用synthetic替代真实资源：

| 提供方 | 缺失文件 / 核对依据 |
| --- | --- |
| B | `data/semantic/pilot-val-candidates-v1/`整目录及`artifacts/semantic-pilot-val-candidates-v1/board.html`；历史samples SHA-256=`5058e091f5f55a44d4ba0c960c818d9b6237f4b48f9e8f82b380a62b7a36b0be` |
| C | `artifacts/c-v2/c-v2-development-handoff-v1.zip`；历史SHA-256=`5506d1a382dd1de9eaa6fc6cb3d8520e519f0fb22d2f2d230aba95306301cf79`；包含原best/last与审计，不是正式权重 |
| D | `dist/fgir-d-v2-ready-windows.zip`（580,962,124字节）；历史SHA-256=`e96da9303bb0768d2f3fb4c3d84b3c4d047cba2539a194c3339d4cec50501f06`，或按[交接](../handoff-d-v2.md)复制基础模型、raw val索引、开发导出及来源；本机也缺raw train图片缓存 |

先补B异常处理与候选交接，同时推进独立train生成/核验和H真人val互审；两类核验数据到位后A冻结val、C/D跑正式验证选模与15组实验，再由D补正式导出、A评测分析、D做最终真实模型切换/性能。正式test继续等配置/数据冻结和独立真人门槛，不提前运行。
