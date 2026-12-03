# A：数据与评测工作记录

2026-12-01：完成正式 test 的 100 张图、309 条候选和 9 个组件的助手看图参考。原句 69 条建议保留、29 条待核、2 条与图冲突。记录为助手意见。 [逐组参考](reports/research-v2-test-assistant-reference.md)

2026-12-01：完成缩减范围的 12 组配对 val 评测、按源图 bootstrap、三种子统计及 21 个源图案例。正式 test 的 100 组独立任务和 309 条候选等待真人初标与复核。 [配对结果与正式 test 包](reports/research-v2-released-pilot.md)

2026-11-30：Codex/assistant 启动获准范围的缩减 val 试点。完成冻结 21 组的独立解析、逐图检查和 15 个初始化案例，开始接收训练制品。另按固定规则准备 100 个独立 test 源图任务，等待真实初标与复核。 [本轮评测记录](reports/research-v2-released-pilot.md)

2026-11-30：已按用户确认的缩减范围冻结正式 val 协议，21 组独立复核源图（主分析 19、辅助 2），图库 1000；协议摘要、源图字节和划分重验通过。A-V2-04 完成。 [正式发布](reports/research-v2-formal-release-20261130.md)

2026-11-30：正式发布收尾交接给刘明昊（A）统筹。4 个 val 修订与 8 个 train 修订或裁决已单列，附助手意见、可协作角色和 25/30 源图范围说明。现有通过校验的记录直接沿用。 [A 收尾交接](reports/research-v2-a-closeout-20261130.md)

2026-11-30：另存发布预检工作稿，val 的 16 组已落实明确候选改动。V01、V17 依据独立意见暂缓。新版 3/33 组通过逐组评测校验，方向 1 组、绑定 0 组，完整冻结实测拒绝。A-V2-04 保持 BLOCKED。 [发布预检](reports/research-v2-release-preflight-20261130.md)

2026-11-30：B 确认已独立核验 A 初标的 36 组，Codex/assistant 按其确认录入并合并。val 33/33、train 106/106 均已有独立复核记录；117 组有分歧或待修。val 5 组通过逐组评测校验，方向 1 组、绑定 0 组。H-V2-01 等待裁决、修订和覆盖确认，A-V2-04 仍为 BLOCKED。 [B 确认与合并](reports/b-review-signoff-20261130.md)

2026-11-30：Codex/assistant 完成 A 的复审审核。103 组转录可追溯至初标基线和助手底稿，36 组 A 初标仍待 B 独立复核。89 组有分歧或待修；val 只有 4 组通过逐组评测校验，绑定与方向覆盖均为 0。语义专项 36 项通过，完整回归 206 项通过、1 项环境跳过。A-V2-04 仍为 BLOCKED。 [审核报告](reports/a-independent-review-audit-20261130.md)

2026-10-30全员操作整理：新增[人工操作手册](human-operation-manual-v2.md)与`dist/fgir-human-operation-20261030-v1.zip`（18,999,859字节）。A/B/C/D分别初标36/36/34/33组，复核36/36/33/34组；每人任务册附实际图文/变体/组件，先初标交agent合并，再在统一基线交叉复核。139图、166清单成员、582链接、任务覆盖与独立解压核对通过，36语义回归通过。没有生成human标签或解除数据门槛，详见[交付报告](reports/human-operation-package-20261030.md)。

2026-10-30：[独立准备完成与真人接手](reports/human-review-ready-20261030.md)。139组文本解析草稿和完整独立模型预测已交付，val33/train106统一审核入口为start-human-review.cmd；207项206通过1跳过。现在等待真人判断、独立复核和覆盖签核；正式训练/评测仍须人工数据到位后由agent继续。旧报告中的“原130组解析未补”已被本次草稿交付替代，不表示human金标已完成。
2026-10-29最新修复见[修复与补充验收](reports/assistant-repair-20261029.md)：工具两项漏洞和T085退回已处理；基础助手筛选现为val23组44变体、train85组137变体，另有方向补充val2/train3。新候选及预测是原始模型输出的规则重放，不是重跑模型或人工金标；原130组完整解析与正式核验/实验仍未完成。
## 最新复验（2026-10-29）

全套188项187通过、1项环境跳过，助手工作包/图文绑定/组件修订/297成员包摘要通过；正式数据阶段不通过。发现B逐组拒绝数统计错误、A追加控制对覆盖审计漏检及T085角色绑定证据不足；本轮仅验收，未改算法或真实标签。处理项已记任务板，详细反例与证据见[最新复验](reports/assistant-reacceptance-20261029.md)。

## 全量assistant视觉复核（2026-10-29）

按用户要求实际检查130张源图、427变体和43组件，全部新记录标assistant、保留原review和逐图证据，未冒充human或独立复核。筛选后val23组/44变体/1绑定组件，train86组/138变体/3绑定组件，方向负例未通过。36项语义回归通过，正式人审/训练门槛仍拒绝assistant。具体问题、原文排除、局部解析修复和实际文件见[复核报告](reports/assistant-review-20261029.md)。

## 缺口补全（2026-10-29）

B生成缺陷已修复，真实新版val30组/99变体及独立train100组/328变体已生成；本地CLIP、图片缓存、真实两步开发LoRA及5000×1000开发排名已恢复。新审核合并/冲突阻断、覆盖审计和独立train发布CLI可用，全套188项187通过、1项环境跳过。A覆盖审计实际仍为0组独立真人金标、30组待审，A-V2-04/05保持BLOCKED。当前真人入口见[审核交接](handoff-human-v2.md)，实际产物/摘要/测试见[补全报告](reports/research-v2-completion-20261029.md)。

## ABCD联合验收（2026-10-29）

已从远端快进整合新版B/C/D至`526374e`；隔离环境全套173项172通过、1项Windows符号链接权限跳过，A语义36项及C/D专项均通过，13个新版CLI可用。B生成器新增空关系字段探测发现3处IndexError分支，B-V2-01退回READY补修。结论和新证据见[联合验收](reports/abcd-v2-acceptance-20261029.md)及[任务板](research-v2-tasks.md)。本轮只验收，没有代替其他角色开发或真人复核。

本机真实辅助源工作包仍为30组、8条assistant预审、0条human初标；draft图片字节校验通过，train/eval/freeze门槛均拒绝未审输入。B已报告候选包及C/D开发真实证据存在，但候选、原checkpoint/ZIP、基础CLIP、索引与开发导出未随Git来到本机，不能声称本轮完成真实制品重载。A-V2-04/05仍BLOCKED：等待真人val互审、核验train及正式C/D分数，之后冻结、正式评测/test与至少12例分析。

## research-v2当前进度（2026-10-27）

再次验收：36项语义测试通过，全套133项中132通过、1项环境跳过；真实工作包重建一致且未审门槛正常，见[本轮报告](reports/a-v2-reacceptance.md)。已建立[接续任务板](research-v2-tasks.md)和根目录[AGENTS.md](../AGENTS.md)，B/C/D、全体真人及A后续任务均有可执行交接。任务状态以后统一在任务板更新。

修复复验：源图inventory绑定、同义排名差配对及金标冻结/评分口径3项问题**均已修复并通过复验**。全套133项中132通过、1项因Windows符号链接权限跳过。真实语义金标仍为0，数据阶段尚未验收。详见[修复复验记录](reports/a-v2-fixes.md)与[修复前验收历史](reports/a-v2-acceptance-review.md)。

已落实语义协议/数据与复核校验、确定性val任务包、离线语义审核页、冻结入口、语义配对/解析/同义检索评测、源图bootstrap及配对多种子比较。七个CLI与接口见[新版交接](handoff-a-v2.md)，证据与限制见[新版实施报告](reports/a-semantic-evaluation.md)。

- 真实val源图30组，A/B/C/D分配8/8/7/7；源图、原句与场景组均绑定原交接包。
- A的8组仅完成助手原句看图预审：4 supported、4 uncertain；其余22组draft。实体/关系/变体均待B及人工标注，0组独立人工金标。
- 本地工作文件为`data/semantic/pilot-val-assisted-v1/samples.work.jsonl`，审核页为`artifacts/semantic-pilot-val-assisted-v1/board.html`，可从版本化配置重建。
- 语义测试36项全部通过；完整套件133项中132通过、1项因Windows符号链接权限跳过，当前日志为`artifacts/a-v2-fix-tests.log`。已实测浏览器筛选、切换与30条导出往返一致；本轮重建原始和助手预审工作文件的摘要均与现有文件一致。
- 尚需真实语言候选/人工初标互审、C/D实际模型分数和排名、N系列run-v2制品验证。正式冻结、test与12个真实错误案例尚未完成，不按工具数量宣布A全部完成。

## 以下为旧路线历史记录

工作分支：`codex/a-data-evaluation`。按25点规划推进，区分已实际完成的交接和仍需其他成员产出的任务，不按代码量宣称完成比例。

| 任务 | 已实际完成 | 仍需完成 |
| --- | --- | --- |
| 数据整理（5点） | 来源/用途核对、真实下载、官方导入、8000图解码、21对重复候选辅助看图、两张训练图有据排除、7998图交接包、真实统计与一键重建 | 后续新发现的近重复需记录并统一更新版本 |
| 细粒度测试（7点） | 100条真实源图初稿，四人各25条；A的25条AI辅助初标；B的25条辅助预审；离线工作台、合并冲突检查、复核门槛 | B/C/D初标；B复核A，A在B初标后复核B，C/D互审；共同池补审与正式冻结 |
| 正式评测（6点） | val/test各1000图5000查询协议；排名契约；总体/分类/逐查询指标；摘要/图库/深度检查；E0/E1/E2比较；按源图bootstrap；多种子汇总 | B/C提供真实排名和配置后，由A统一执行正式测试 |
| 错误分析（4点） | 改善/退化/Top-1状态；类别分层选例及覆盖报告；离线图片复核与原因导出 | 真排名到位后实际分析至少12例，四类及成功/失败均覆盖 |
| 文档与复核（3点） | 数据与评测章节、实际数据证据、交接手册、标注指南、排名契约、可运行示例和回归测试 | 独立复核记录及真实结果章节待补齐 |

## 当前可交接产物

- `data/prepared/flickr8k-v1/`：train5998图/29990对，val/test各1000图/5000查询。path相对data-root，交接文件和图片均有摘要。
- `data/annotations/fine-v1/annotations.work.jsonl`：25条annotated、75条draft、0条reviewed。A当前25图池不代表全库相关性。
- `artifacts/annotation-board-current/board.html`：可离线打开，支持成员筛选、预审意见、逐图标签、复核门槛、导入/导出。已在浏览器实测，导出的100条与工作文件一致。
- `configs/data/`及`configs/annotations/a-source-checks.json`：可重建的版本化元数据。图片和完整生成数据不入Git。
- `examples/evaluation/`：明确标为synthetic，仅验收接口。真实E0/E1/E2尚无。
- `data/annotations/pool-request-v1/`：已冻结当前查询文本与图库，供B/C先产出真实Top-K；共同池合并不把新增图片当作已审，详见标注指南。

## 开始使用

```bash
python -m pip install -e ".[data]"
python -m fgir prepare-a-data
python -m fgir verify-handoff --bundle data/prepared/flickr8k-v1 --data-root data
```

本机已有文件时可用`prepare-a-data --skip-download`，校验复用且不覆盖人工工作文件。B/C现在可直接开展编码、缓存和训练，无需等待细粒度独立复核。D可先用synthetic协议接指标与表格，再换真实结果。

详见[交接手册](handoff-a.md)、[数据与评测章节](reports/a-data-and-evaluation.md)、[标注指南](annotation-guide.md)、[排名契约](ranking-contract.md)。
