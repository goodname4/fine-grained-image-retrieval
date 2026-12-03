# research-v2 接续任务板

2026-12-02 原路线补全 WAITING_HUMAN（Codex/assistant，本会话；A/B/C接口）。`artifacts/nlp-completion-20261202-v2/` 已交付 56 组文本盲标、30 组 train 方向候选（10 组动作角色互换）、20 组 test 方向候选（6 组动作角色互换）。原预测已绑定 56 个原句；候选通过场景、图片摘要、原文锚点与 CLIP 分词校验。提供方为 A/B/C/D 真人初标人及不同真人复核人，缺失输入为 `artifacts/nlp-completion-human-returns-20261202-v1/` 下的 `parser/*.json`、`direction-train/*.jsonl`、`direction-test/*.jsonl`；通过回收校验与争议裁决后，才可另行冻结解析金标、训练数据和测试样本。C-V2-02 的真方向消融仍 BLOCKED。见[交接步骤](handoff-nlp-completion-20261202.md)与[筛选回执](../artifacts/nlp-completion-20261202-v2/receipt.json)。

2026-12-02 NLP5组提交说明对齐原研究目标 DONE（Codex/assistant，本会话）。`dist/fgir-NLP5-course-submission-20261202-v6.zip` 的提交说明先列 N0–N3 受控 LoRA 实验与适用范围，网页标明 EmbeddingGemma 2 是公开模型演示及其英文评测范围。独立解压通过报告链接、静态图片回放及断开外网后的中英文实时查询复验。SHA-256 为 `93454515d80cd887854a1094aa6c8056782078d00853ad6807133483b0e27740`。见[验收回执](../artifacts/course-gemma-20261202-v6/package-acceptance.json)。

2026-12-02 NLP5组课程提交包升级 DONE（Codex/assistant，本会话）。EmbeddingGemma 2 在冻结的标准检索验证集上 R@1 82.20%，测试集 R@1 81.80%；以同一验证图库实测 CPU 查询 R@1 82.26%。新包为 `dist/fgir-NLP5-EmbeddingGemma2-20261202-v5.zip`，SHA-256 为 `b9eb24959f630b415befb5b9b5501f8d5c787e60405865bb7bd9d7b40215358e`。独立解压目录通过 Windows 一键安装、Edge 离线回放、实时查询与阻断外网后的 Streamlit 查询。安装验收使用已有 Python 3.14 和大文件缓存，另实测缺失的固定版本模型配置下载及全部图库解压。见[提交说明](course-submission-gemma-20261202.md)与[验收回执](../artifacts/course-gemma-20261202-v1/package-acceptance.json)。

更新：2026-11-15（同步远端11月4日C及11月5日D进度）。供成员和接手 agent 直接执行。根目录 [AGENTS.md](../AGENTS.md)负责引导；本页是剩余任务状态的统一入口。详细设计见[实施清单](implementation-plan.md)、[实验设计](experiments.md)、[架构](architecture.md)和[语义协议](semantic-data.md)。后续完成者须更新本页，不能只在聊天中说完成。

2026-11-04 C/Codex 接续：C-V2-02 的输入核验与 C 原始开发制品→D 导出联调已完成，正式实验仍 BLOCKED。已同步 `main` 的 `ffbc9b0`（C/D 均已合并）；收到的人工操作包为 train 106 / val 33 组 assistant 工作稿，0组真人金标，139张来源图片、166项文件摘要及582个本地链接通过。C原始开发包逐字节核对、经D导出5000×1000完整排名及CPU离线查询通过；全套173项172过1环境跳过。最新预检仅缺B verified-train与A frozen-val，D回调已解除缺失。证据与负责人清单见[本次报告](reports/c-v2-followup-20261104.md)；下文原30组输入与分配为历史试点，不覆盖新包。

2026-11-04交接入口：[C完整输入/输出与负责人清单](handoff-c-v2.md)、[全员人工操作手册](human-operation-manual-v2.md)。包括真实初标/统一基线/复核顺序、各角色人数任务、B核验train及automatic人工抽检要求、A冻结协议全部成员、C/D逐候选协作、另传包大小/摘要与正式test门槛。说明已就绪不表示人工文件或正式权重已交付。

2026-11-15同步核对：主分支已快进至`35757bf`；D分支`9cf8e81`（11月5日）仅补充交接说明，代码无需再次合并。保留本机10月29—30日修复、解析与操作包证据；C原始包核验及原权重经D导出的证据来自C端，不能据此声称本机已收到原包。当前主线13项（A三项分别计）完成6项、未完成7项；另5项S辅助任务完成，不按任务数量替代整体研究完成度。

全员真人执行入口已整理为[人工操作手册](human-operation-manual-v2.md)与`dist/fgir-human-operation-20261030-v1.zip`：完整解压打开`index.html`，按A/B/C/D任务册完成初标→agent合并→交叉复核→第三人裁决。含实际139图/436变体/52组件、31组中文重点问题和提交/研究决策模板；此包不要求成员运行程序。交付核对见[报告](reports/human-operation-package-20261030.md)。H-V2-01等真人任务仍为WAITING_HUMAN。

D代码与开发联调版本已可交接；2026-10-29补齐[新版D交接清单](handoff-d-v2.md)，列明B/A/C缺失输入、接收条件、分支及大型资源包另传方式。此更新不解除正式实验或人工复核门槛。

2026-11-30 Codex/assistant 完成统一初标的逐项辅助复核，证据在 `artifacts/assistant-full-review-20261130-v1/` 的 `index.html`、`decisions.jsonl` 和 `summary.json`。覆盖 val 33、train 106 组，以及 421 条现存变体、44 个现存组件和已移除的 15 条变体、8 个组件。建议保留的 4 个方向组件均与整句相同，监督粒度比较前需处理。H-V2-01 仍等待独立真人复核。

2026-11-30 H-V2-01 接收刘明昊（A）本人确认的 B 初标任务独立复核，val 9 组、train 27 组。Codex 根据本会话确认批量录入，保留初标、复核分歧、待修和助手底稿来源；两份导出经结构、图像字节及合并校验，零文件合并冲突。证据在 `artifacts/human-independent-intake-20261130-a-v1/intake.json` 及两份 `samples.work.jsonl`。A 自己初标的 36 组由 B 复核，另 67 组仍等 C/D 对应复核人的正式导出，A 的补充意见另存。H-V2-01 仍为 WAITING_HUMAN。

2026-11-30 H-V2-01 分工调整：刘明昊（A）确认由本人承接 C/D 初标的 67 组，按其已提交的独立看图确认追加录入 val 15、train 52 组。累计录入 val 24/33、train 79/106，A 本人初标的 36 组仍待另一位真人复核。89 组有分歧或待修，其中 51 组与初标视觉或自然性标签有分歧，保留第三人处理入口。两个版本合并冲突为 0，图片摘要和初标历史通过校验。最新证据在 `artifacts/human-independent-intake-20261130-a-v2/intake.json`、`follow-up.jsonl` 和两份 `samples.work.jsonl`。

2026-11-30 Codex/assistant 审核 A 的复审：103 组转录、89 组待处理及源图与回执摘要均复算通过。val 仅 4 组通过逐组评测校验，绑定和方向均无通过组；train 预检接受 18 组，其中 3 个关联方向组件均与整句对照相同。V01 与 V17 另有助手看图抽查意见待真人确认。H-V2-01 仍为 WAITING_HUMAN，A-V2-04 和 B-V2-02 仍为 BLOCKED。见[本轮审核](reports/a-independent-review-audit-20261130.md)。

2026-11-30 收到 B 对本轮复审审核的通过意见。A 初标的 36 组独立复核仍待 B 确认逐项看图的范围和判断。见[B 的会话确认](reports/b-review-signoff-20261130.md)。

2026-11-30 B 在当前会话确认已独立逐项核验 A 初标的 36 组，并采用助手底稿的逐项判断。Codex/assistant 完成录入与合并，全部 val 33、train 106 组已有独立复核记录，合并冲突为 0。117 组有分歧或待修，其中 60 组有视觉或自然性标签分歧。另有 V01、V17 两条助手抽查意见待确认。H-V2-01 进入第三人裁决、修订与覆盖确认，保持 WAITING_HUMAN。见[B 确认与合并](reports/b-review-signoff-20261130.md)。

2026-11-30 匿名第三方确认已独立看过 60 组标签分歧及 2 组助手抽查，并采纳助手参考意见。Codex/assistant 已逐组登记，共关联 117 个标签分歧项；另有 57 组待修超出本次范围。正式裁决仍待可核验身份和逐项处置，H-V2-01 保持 WAITING_HUMAN。见[匿名复核记录](reports/third-person-anonymous-review-20261130.md)。

2026-11-30 Codex/assistant 补齐其余 57 组待修意见（val 10、train 47），逐图核对 140 条待修记录，列出修订、排除和暂缓建议。该报告记录助手判断，供后续真人确认。见[57 组待修意见](../artifacts/assistant-followup-opinion-20261130-v1/57组待修意见.md)。

2026-11-30 匿名第三方采纳 57 组待修建议为最终意见。Codex/assistant 已登记全部 140 条待修事项对应的逐组意见及来源摘要。H-V2-01 仍待将裁决和修订落实到工作稿及确认覆盖。见[匿名最终意见记录](reports/third-person-anonymous-review-20261130.md#57-组待修的匿名最终意见)。

2026-11-30 Codex/assistant 已将 58 组、109 项明确修改整理为新工作稿，保留旧标注和来源回执。val 3/33 组通过逐组评测校验，绑定覆盖 0；train 预检接纳 17/106 组，真正短于整句的有效组件为 0。正式 val 冻结实测拒绝，train 正式发布仍受阻。H-V2-01 保持 WAITING_HUMAN。见[发布预检](reports/research-v2-release-preflight-20261130.md)。

2026-11-30 Codex/assistant 用现有错误编辑跨度从 SV00、ST02、ST03、ST04 构造 4 对更短的方向组件。完整错误句保持相同，草稿结构、同次编辑和图片字节通过校验。新组件待复核，当前正式覆盖计数未增加。见[组件候选](../artifacts/semantic-component-proposals-20261130-v1/components.jsonl)。

2026-11-30 Codex/assistant 补齐定稿候选包。val 26 个源图，候选覆盖绑定 6、方向 4、同义 13、完整真假追加 10；train 59 个源图，候选包含 7 个短于整句的同次编辑组件。扩充了 5 个绑定源图和 3 个方向源图，保留筛选证据与优先级。两份草稿的结构、源图和划分校验通过，正式录入与覆盖确认仍待完成。见[定稿候选包](reports/research-v2-final-candidate-20261130.md)。

2026-11-30 Codex/assistant 归档仅裁剪时引入的额外助手标记，沿用逐字段一致的真人复核记录。已复核子集 val 14、train 50 全部通过对应正式用途校验；快速发布待确认缩减试点范围，较完整候选仍有 val 12 个源图和 train 9 组待定，另有已保留旧版的 SV00 短组件待定。见[发布剩余清单](reports/research-v2-release-checklist-20261130.md)。

2026-11-30 按用户要求补完整发布范围。Codex/assistant 添入 4 个 val 绑定候选，沿用 SV00 已复核版本，T009 保留已审同义句并暂缓缺证追加。工作稿 val 30、train 59，现有证据通过正式用途校验 val 14、train 51。剩余 val 16、train 8 单独交接；完整两份文件的正式用途校验仍拒绝，H-V2-01 保持 WAITING_HUMAN。见[完整范围发布待交接](reports/research-v2-full-release-20261130.md)。

2026-11-30 已生成完整候选本地分发包 `dist/fgir-research-v2-full-candidate-20261130-v1.zip`，含全部 89 组源图、数据、离线页面和校验记录。独立解压、文件摘要及链接校验通过。正式 val 和 train 门槛维持现有状态。见[分发验证](reports/research-v2-full-release-20261130.md#完整候选分发)。

2026-11-30 匿名提交人确认采纳剩余 24 组的助手复核意见，已登记为匿名真人意见，含保留 15、辅助使用 3、暂缓 6。保留正式初标及独立复核状态。见[匿名真人意见记录](reports/third-person-anonymous-review-20261130.md#24-组剩余项的匿名真人意见)。

2026-11-30 同一匿名提交人对 12 个新 val 源图逐项确认原句、错误句与处置建议，记录保留 5、辅助使用 2、暂缓 5。见[12 组逐项确认](reports/third-person-anonymous-review-20261130.md#12-个新-val-源图的逐项意见)。

2026-11-30 按指示将这 12 组分配给 A 初标、B 独立复核。Codex/assistant 预填图文结论并复看，记录仍标 assistant；A/B 真人状态均待完成。草稿和源图字节校验通过，正式 eval 因缺独立复核而拒绝。见[A/B 审核工作稿](../artifacts/val-a-b-review-workfile-20261130-v1/review-board/board.html)。

2026-11-30 刘明昊（A）、赵佳中（B）确认已经检查上述 12 组。Codex 已录入真实初标与独立复核记录，5 组保留、2 组辅助、5 组暂缓。新版 val 21 组通过正式用途校验（主分析 19、辅助 2），另外还有 4 个已有组待修订或裁决。见[A/B 确认与合并](reports/research-v2-full-release-20261130.md#12-个新-val-源图的-ab-确认)。

2026-11-30 按指示将剩余正式发布收尾交给刘明昊（A）统筹。Codex/assistant 已交付仅含 4 个 val 和 8 个 train 待定组的看图页、逐项意见及可参与裁决的角色；val 实际发布范围待 A 定案。H-V2-01 保持 WAITING_HUMAN。见[A 收尾交接](reports/research-v2-a-closeout-20261130.md)。

2026-11-30 用户确认直接发布现有通过校验的集合并停止补样。Codex/assistant 完成正式发布：val 21（主分析 19、辅助 2），train 51（局部绑定 2，方向 0）。协议及样本从正式路径重载，摘要与图片字节校验通过；下游程序输入预检 READY，尚无训练成绩。见[正式发布](reports/research-v2-formal-release-20261130.md)。

2026-11-30 Codex/assistant（本会话）开始按固定预算执行缩减范围试点：N0—N3 × 42/43/44，各 10 epoch，沿用冻结 train/val 和同种子 N0 检索门槛。已完成冻结 val 的 21 条独立解析预测，并按固定规则准备 100 个不与已知历史 test 草稿场景重叠的标注任务。证据见[缩减范围实验](reports/research-v2-released-pilot.md)。

2026-12-01 Codex/assistant 按 A→B 分工复看正式 test 的 25 张图、77 条候选和 2 个组件，逐组记录图像证据。037 的滑板描述建议暂缓，033、089 的追加标签需调换后重新核对。已核对项目负责人意见与候选包；本机候选包仍是草稿，A 的逐项初标导出待收件。A-V2-05 保持 WAITING_HUMAN。见[助手审核](reports/research-v2-test-b-assistant-audit-20261201.md)。

2026-12-01 B 确认项目负责人定稿意见归属 A，并确认已亲自逐项核验 A→B 分工的 25 张图、77 条候选和 2 个组件，采纳助手逐组意见。Codex 已将 B 的真人独立看图证据写入新版正式 test 工作稿。037、045、057、077 留有 A/B 分歧或处置差异；合并冲突为 0。结构化解析和原生初标字段仍待确认，A-V2-05 保持 WAITING_HUMAN。见[B 复核入库](reports/research-v2-test-b-independent-intake-20261201.md)。

2026-12-01 A-V2-05 分歧裁决入库完成。C 确认 A 初标、B 独立复核，并由 C 本人审查和裁决 23 组的 31 个分歧字段。Codex/assistant 已转录到新工作稿，源图字节和草稿结构均通过校验。正式用途审计为 0/100，A-V2-05 仍为 WAITING_HUMAN。见[C 人工裁决与入库](reports/research-v2-test-c-adjudication-20261201.md)。

2026-12-01 A-V2-05 正式 test 冻结预检完成。Codex/assistant 汇总 100 组结案清单，整理 56 组、114 条视觉候选和 16 份解析修订草稿，核验 4 份固定配置和 12 个 val 选中 checkpoint。冻结入口拒绝尚无原生正式审核记录的工作包，仍为 WAITING_HUMAN。见[正式 test 冻结预检](reports/research-v2-test-freeze-preflight-20261201.md)。

2026-12-01 A-V2-05 正式 test 完成。C 确认审核完毕后，Codex/assistant 完成正式入库、冻结、12 个运行与统计核验。见[正式 test 结果](reports/research-v2-formal-test-20261201.md)。

## 验收基线与任务状态

[2026-10-30独立准备完成](reports/human-review-ready-20261030.md)：按用户“先把你能做的做完”完成全部139组助手文本解析草稿（422实体/343属性/283关系），31组歧义问题列给真人；原436变体真值与52组件编辑保留。统一val33/train106人工审核页含实名初标、独立复核、争议与排除留痕。另实际用本地Qwen补9组预测，独立模型解析覆盖33/106，不复制助手草稿。模型、5998train缓存、1000val索引与315条建议保留文本分词预检通过；207项206通过1环境跳过。当前缺口是人工判断/复核/覆盖决策，以及由此阻塞的正式训练评测，不再把130组文本解析草稿列作未做。执行者Codex/assistant，无human冒签。入口：`start-human-review.cmd`。

[2026-10-29修复与补充验收](reports/assistant-repair-20261029.md)：拒绝数、源内追加控制对审计和T085退回已修复；200项199通过、1项环境跳过。最新基础助手筛选val23组/44变体/1绑定组件、train85组/137变体/2绑定组件。另按固定文本规则新增9张图，逐图助手复核后方向补充val2组/train3组；两组身份不确定、两组不构成方向对照均保留排除。原130组未重新伪称独立复核；原始模型输出重放至val-candidates-v5/train-candidates-v4，保留原证据和全部试做版本。正式数据/实验门槛仍未解除。执行者Codex/assistant，本会话。

[2026-10-29历史复验（问题现已另存修复）](reports/assistant-reacceptance-20261029.md)：188项187通过、1项环境跳过；130组图文对应、43组件追溯、182个现存筛选变体及审核包297成员摘要通过。新增3项待处理：B逐组拒绝数恒为2（val60≠79、train200≠292）、A追加控制对按集合计数导致漏检、T085背影角色身份无法独立认证其换色负例。原数据未回写；T085应在新版本暂缓，当前文件4绑定对照不等于4组已通过语义验收。正式研究阶段仍未通过。执行者Codex/assistant，无独立human声明。

[2026-10-29全量assistant看图复核](reports/assistant-review-20261029.md)：用户要求assistant执行审核；已实际查看130张源图、逐项检查427变体和43组件。新版本全部标assistant并保存原review；筛选保留val23组/44变体/1绑定组件、train86组/138变体/3绑定组件，方向错误编辑均未通过。0组human金标，不伪造真人身份或独立复核；正式门槛及方向/解析覆盖缺口保留。

[2026-10-29缺口补全](reports/research-v2-completion-20261029.md)：B异常处理与源码快照已补，val新版30组/99变体、独立train候选100组/328变体已实际生成并逐图核对；审核合并/覆盖审计、train导出与独立解析预测接口已交付。全套188项187通过、1项环境跳过，18个CLI实测。本机CLIP、raw缓存、真实两步开发checkpoint、5000×1000开发排名及可离线运行的新资源包已补齐。最新正式预检仅缺真实核验train和独立frozen-val；真人工作入口见[审核交接](handoff-human-v2.md)。

2026-10-29补全执行者：Codex/assistant（当前会话）；完成情况以以上补全报告和下表为准。真实人工初标/复核/抽检仍由真人完成。

[2026-10-29联合验收](reports/abcd-v2-acceptance-20261029.md)：本地已快进整合B/C/D至`526374e`，全套173项172通过、1项符号链接权限跳过，13个新版CLI入口通过。A工具及C/D接口回归通过；B生成器空关系字段触发IndexError，B-V2-01退回READY补修。真实候选/模型/索引大型文件未随Git到达本机，历史C/D开发验收与本轮代码复验分开记录；正式train、val金标、N实验和test门槛均未解除。执行者为Codex/assistant，不是人工审核人。详见报告及同名JSON精简证据。

[本轮复验](reports/a-v2-reacceptance.md)：A-V2-01/02/03均通过，36项语义测试通过；全套133项中132通过、1项环境跳过。A工具可接手使用，P0数据阶段及N实验未完成。

真实输入是 `data/semantic/pilot-val-assisted-v1/samples.work.jsonl`：30张val图，A/B/C/D分配8/8/7/7，8组仅助手原句预审，全部缺少实体/变体/组件，0组独立人工金标。审核页在 `artifacts/semantic-pilot-val-assisted-v1/board.html`。这些是本机忽略文件，其他机器按[新版A交接](handoff-a-v2.md)及[源数据交接](handoff-a.md)准备；不要重新下载或覆盖本机已有数据。

上述是保留的源工作包统计；当前本机审核输入为`data/semantic/pilot-val-candidates-v2/`及`data/semantic/train-candidates-v1/`。基础CLIP与C/D开发资源已另存重建版本，可运行`start-local-v2.cmd`。历史B-v1、C原ZIP和D旧ZIP在本机仍未逐字节接收核对（C端原ZIP已于11月4日核对并联调）；新产物不冒充历史同一制品。实际路径、摘要和另传资源包见[补全报告](reports/research-v2-completion-20261029.md)。

状态：READY＝可立即开展；IN_PROGRESS＝已开始且尚未验收；BLOCKED＝依赖产物缺失；WAITING_HUMAN＝需真人执行；DONE＝有验收证据。BLOCKED任务中的独立准备工作仍可先做，依赖解除后更新状态。

| ID | 提供方 / 执行方式 | 当前状态 | 后继接收方 | 依赖与当前缺口 |
| --- | --- | --- | --- | --- |
| S-V2-05 | Codex / assistant，本会话 | DONE | 用户、A/B/C/D真人 | [全员操作手册](human-operation-manual-v2.md)、`artifacts/human-operation-20261030-v1/index.html`与19MB分发ZIP已交付。保留现有分配，4本任务册覆盖全部139组的初标/复核，附实际图片/候选/组件、31组中文问题及空白模板。独立解压/166成员摘要/139图/582链接/任务完整性校验通过，36语义回归通过；未改标签或源包，0组新增human记录，见[报告](reports/human-operation-package-20261030.md) |
| S-V2-04 | Codex / assistant，本会话 | DONE | 用户、A/B/C/D | 原130组及补充9组的逐条文本解析草稿、原文锚定、引用迁移/旧解析保留已交付；`val-human-ready-v1`33组、`train-human-ready-v1`106组。人工页面v2、完整独立预测33/106、来源/分词/资源/实验开跑门槛和交接包均实测；207项206过1跳过。31组语义歧义及24组原句uncertain留给真人，不用词覆盖率冒充语义正确。见[接手报告](reports/human-review-ready-20261030.md) |
| S-V2-02 | Codex / assistant，本会话 | DONE | A、B、全组 | T085原句和绑定负例均退回uncertain并保留previous_review；新`train-assistant-reviewed-v3/`筛选85组/137变体/2组件，val-v3不变。新decisions-v3、审核页及资源包v3保留全部历史，摘要/图片/同次编辑/门槛复验见[修复报告](reports/assistant-repair-20261029.md) |
| S-V2-03 | Codex / assistant，本会话 | DONE | A、B | 固定原始query-ID顺序、明确单数有生主客追逐/跟随布局、每split至多6张新源图，不读test或模型分数；实际val3/train6，逐图记录后筛选方向val2/train3，uncertain2/exclude2。全部是补充assistant数据，非human或原试点替换。新页面、选取/排除依据及源码快照随资源包v3交付，见[修复](reports/assistant-repair-20261029.md) |
| S-V2-01 | Codex / assistant，本会话 | DONE | A、B、全组 | 2026-10-29已实际看完30张val+100张train，复核427变体/43组件；带图片字节、逐项理由、原review及排除原文另存`pilot-val-assistant-reviewed-v3`与`train-assistant-reviewed-v2`。共保留182变体/4绑定组件、0方向组件；36语义测试通过。见[报告](reports/assistant-review-20261029.md)。这是单assistant辅助审核，不是human金标或独立复核 |
| A-V2-01/02/03 | A / agent | DONE | 全组 | [三项修复](reports/a-v2-fixes.md)及本轮复验 |
| B-V2-01 | B / agent；Codex/assistant补修 | DONE | A、全体标注人 | 拒绝数逐条统计已修；原val60→79、train200→292另存统计订正，不覆盖历史generation。新增同所有者/跨属性类别/不适用施事/不区分身份/无效实体/错谓词/任意归属防护及进行时支持；最终原始输出重放另存`pilot-val-candidates-v5`（30组92变体89拒绝）与`train-candidates-v4`（100组299变体348拒绝），源码/原始输出/解析预测均绑定摘要。26项生成专项、全套200项199过1跳过，见[修复](reports/assistant-repair-20261029.md)。仅候选交付通过，解析完整性、图像真假及正式核验不在此项伪称完成 |
| H-V2-01 | A组织，A/B/C/D真人 | DONE | A | 2026-11-30：用户批准按现有通过校验范围发布。21 组 val 和 51 组 train 有可追溯的真人审核记录；本次范围的排除、辅助和历史待定项留档。见[正式发布](reports/research-v2-formal-release-20261130.md)。 |
| B-V2-02 | B / agent＋真实核验 | DONE | C、A | 2026-11-30：按批准的缩减范围发布 `data/semantic/train-verified-v1/samples.jsonl` 及 release、审计、排除；51 组通过，排除当前候选集合的 8 组。局部绑定 2、方向 0，摘要和源图重验通过。见[正式发布](reports/research-v2-formal-release-20261130.md)。 |
| C-V2-01 | C / agent | DONE | D、C后续任务 | 2026-10-28 C/Codex（会话01a143a6-a329-7fb1-8a09-4856feba4274）：text_lora/text_training_data/text_training与CLI已交付；真实16张train图两次更新、16384参数、冻结原参数和图片输出不变、CPU重载误差<1e-5；实际best/last在artifacts/c-v2/n0-smoke-seed42-v2（best 2d72425d…），73KB/份，开发包c-v2-development-handoff-v1.zip；21项专项/全套164项163过1环境跳过。[报告](reports/c-v2-training.md)、[制品契约](text-lora-contract.md)。仅开发试跑，不是正式N0成绩 |
| C-V2-02 | C / agent | BLOCKED | A、D | 2026-12-01 Codex/assistant 完成 N0–N3 × 42/43/44，审计 132 次 val 候选及同种子曝光。原计划关系消融因已发布 train 方向组件 0 保持阻塞。见[缩减范围实验](reports/research-v2-released-pilot.md)。 |
| D-V2-01 | D / agent，C提供checkpoint接口 | DONE | C、A | 历史真实开发验收保留；2026-10-29本机新重建`artifacts/c-v2/n0-smoke-seed42-local-20261029-v1/`，真实两步/冻结审计/CPU重载通过；`artifacts/d-v2-local-rebuild-20261029-v1/n0-development/`已有receipt和5000×1000完整开发run-v2。它不是C原ZIP或D历史重建，本机尚未接收C原包；2026-11-04 C端已核对原包并用原checkpoint经D接口导出5000×1000开发排名（[报告](reports/c-v2-followup-20261104.md)），项目级原制品联调已通过。见[补全报告](reports/research-v2-completion-20261029.md) |
| D-V2-02 | D / agent，C提供真实权重 | DONE | A | 2026-12-01 已验收 12 份 val 和 12 份正式 test 完整排名、checkpoint 回执和语义分数。val 提供独立解析预测，test 解析预测缺测。见[缩减范围 val 实验](reports/research-v2-released-pilot.md)和[正式 test](reports/research-v2-formal-test-20261201.md)。 |
| D-V2-03 | D / agent | DONE | 全组 | 2026-12-01 Codex/assistant 用选中 seed42 权重通过 N2→E0→N3→N2 恢复、阻断网络查询、15 张真实结果图、便携导出及 CPU 分阶段性能验收。见[缩减范围实验](reports/research-v2-released-pilot.md)。 |
| A-V2-04 | A / agent＋人工数据门槛 | DONE | C、D | 2026-11-30：按批准的缩减范围冻结 `data/semantic/frozen-val-v1/protocol.json`。21 个真实独立复核源图，主分析 19、辅助 2；图库 1000，排除当前工作稿中的 9 组；协议及各绑定文件重载通过。见[正式发布](reports/research-v2-formal-release-20261130.md)。 |
| A-V2-05 | A / agent＋真实看图归因 | DONE | 全组 | 2026-12-01 正式 test 收尾完成。C 确认后冻结 56 个源图和 114 条候选，完成 12 个 val 选中 checkpoint 的完整标准检索和语义评测、源图配对 bootstrap、三个种子统计及 12 例 assistant 看图分析。正式语义 test 覆盖缩减及历史接触均已披露，解析预测缺测。见[正式 test 结果](reports/research-v2-formal-test-20261201.md)。 |

READY只表示能开始，不表示可跳过后续真人或真实模型验收。C-V2-02先由D导出N0/试点checkpoint的val结果用于选择，再导出全部正式候选的结果；不要求先完成所有N实验才能做D-V2-02，避免循环等待。

## B-V2-01：语言解析与候选生成

- 先读：语义协议、实施清单P0、新版A交接第3节、`src/fgir/semantic_data.py`及`examples/semantic-evaluation/gold.jsonl`（仅结构示例）。
- 立即做：实现计划中的 `src/fgir/semantic_generation.py`及独立CLI，原文锚定实体/属性归属/有向关系；生成同义、单条件错误和真假追加候选，构建与同一最小编辑相连的units。优先先打通少量val记录，再覆盖现有30组；保留source/sample ID和分配字段。
- 约束：检查本地生成权重可用性，记录实际权重、prompt、seed和源码摘要。缺权重时先完成适配接口、结构测试和审核导出，明确缺失模型及下一步，不能伪造摘要或用外部API代跑。agent生成/辅助判断保留真实来源，不认证human gold。
- 交付：新版本 `data/semantic/pilot-val-candidates-v1/`（若已存在则升版），包含完整 `samples.work.jsonl`、生成配置/来源记录、逐项拒绝与适用性说明；新离线审核页；版本化代码、测试及 `docs/reports/b-v2-generation.md`。
- 验收：草稿结构与图片字节校验通过；原文span可恢复、每个foil仅对应关联的同一次编辑；同义信息保持、对象绑定与真假仍交给人审；不能因为原caption没提到就判负。不存在的编辑保留排除原因，不强造变体。至少测试非法span、错引用、来源/划分错配和来源摘要缺失。
- 解锁：H-V2-01完整语义复核、B-V2-02训练候选。

## H-V2-01：全体真人初标与独立复核

此项不能由agent声明替人完成。A组织进度；B提供语言候选；各成员按记录字段筛选，既有分工不重新随机分配。

| 初标人 | 初标组数 | 独立复核人 |
| --- | --- | --- |
| A | 8 | B |
| B | 8 | A |
| C | 7 | D |
| D | 7 | C |

1. 按 `assigned_to`筛初标任务，按 `independent_reviewer`筛复核任务。实际审核应逐图核对原句、实体、属性归属、关系、同义信息、错误条件及真假追加，不能只批量改status。
2. 保存真实初标/复核身份、图像依据、图片摘要、复核意见与争议；争议由第三人裁决并留痕。助手预审来源保留，不能把assistant字段改成human声称做过复核。
3. 导出完整JSONL到新版本目录，记录输入摘要、修改的sample ID及剩余未审项；页面保存只在内存，必须导出。agent可合并与结构校验，有冲突时保留双方内容和冲突清单，不能静默覆盖。
4. 无法支持的现象不强造金标：草稿可保留uncertain/not_applicable，冻结输入须剔除不适用变体并在独立排除清单中保留原因。不能把not_applicable直接塞入正式eval输入绕过当前校验器。

完成证据：约30个源图组的真实初标及独立复核、争议处理、各现象覆盖/排除数量。若有组无法成为有效正例，由A记录原因并按公开规则补充val组、重新分配复核，不能挑易例凑数。交给A-V2-04。

## B-V2-02：独立train语义数据

- 立即可准备：确定train采样/导出接口及来源记录；复用B-V2-01生成器，从 `data/prepared/flickr8k-v1/train/pairs.jsonl`独立构建，绝不复制val任务进入train。
- 交付：版本化 `data/semantic/train-verified-v1/`，包括工作候选、核验后samples、拒绝/未审清单、各现象质量统计与独立人工抽检、实际生成配置和摘要。与C/D约定 `semantic_dataset_sha256`指向哪个不可变文件及其绑定成员，写进报告；不凭空定一个摘要。
- 验收：对正式训练samples运行 `validate-semantics --purpose train --data-root data`；人工或有真实图像依据的自动核验，自动核验有真实人工抽检。draft/uncertain/争议项排除；N1/N2编辑一致，所有N全句正例池一致，N2/N3同义曝光一致。
- 注意：当前 `prepare-semantic-pilot`只抽val，`freeze-semantics`只冻结eval协议。B须实现/记录train版本导出，不能拿这两个入口伪造train冻结。候选未核验时保留BLOCKED并交代真人需要做的抽检。

## C-V2-01：可导LoRA与N0最小闭环

- 先读：架构第3/4节、实施清单P1/P3；检查当前本地基础CLIP、tokenizer、设备及环境。现有 `encoding.py`推理路径会detach，不能直接用作训练前向。
- 立即做：新增计划中的 `text_lora.py`、`text_training_data.py`、`text_training.py`；白名单注入文本q_proj/v_proj，独立可导Tensor路径，保留旧MLP。建立隔离的可选依赖和实测版本记录。
- 交付：实际注册并试跑的 `train-text-lora`入口、N0配置、真实train小batch至少两步的日志、参数/梯度/冻结审计、best/last checkpoint与安全重载测试；`docs/reports/c-v2-training.md`记录环境、真实命令和输出摘要。模型协议与D-V2-01对接。
- 验收：LoRA进入优化器且至少两步后更新；图像塔、原文本权重、投影不变，图片向量不变；重载前后分数在记录容差内一致；有限数值/未知结构/缺参数校验；原始模型文件不覆盖。
- 独立边界：可先用真实train原句验证梯度和N0小batch；缺少共同语义正例池时仅称开发试跑，不当作正式可比较N0成绩。记录截断、丢样本、显存与NaN；不能拿旧MLP耗时充作LoRA耗时。

## C-V2-02：受控损失、N0—N3及消融

- 可先做：`semantic_losses.py`、多正例mask、空监督处理、配置模板及编排器；检查梯度方向、掩码和同义塌缩风险。计划中的 `run_semantic_experiments.py`与 `configs/training/n0.json`至`n3.json`仅在可运行后提供实测命令。
- 开跑门槛：C-V2-01通过，B-V2-02交付核验train，A-V2-04提供val金标，D-V2-01/02能验证/导出真实checkpoint和val分数。模型、tokenizer、LoRA结构、训练预算和val选择规则先冻结。
- 交付：配对种子目标42/43/44的N0—N3、N2去掉关系监督的消融；所有val尝试与选择记录、失败、best/last、训练数据/配置/源码摘要及环境成本。若实际只跑部分，明确缺哪些方法/种子，任务保持未完成。
- 验收：N1/N2共用编辑，仅监督粒度不同；N2/N3文本曝光相同，仅一致性项不同；微批次梯度累积不谎称扩大负例池；无test参与选择。checkpoint及逐项分数交给D/A。

## D-V2-01：模型制品、receipt和run-v2

- 先读：实施清单P3、架构第5/6节、旧 `runs.py`/`evaluation.py`/`adapters.py`和[排名契约](ranking-contract.md)。
- 立即做：与C的 `fgir-text-lora-v1`接口对齐；实现receipt、文本特征与图像索引绑定、`fgir-run-v2`版本分发和严格加载；先用明确synthetic的夹具测试，不依赖全部N训练完成。
- 交付：契约/导出加载代码、正反例夹具与测试，`docs/reports/d-v2-integration.md`写出字段、实际命令、路径、摘要及待C提供的文件；新协议文档与旧v1兼容说明。
- 验收：缺失/错配基础模型、tokenizer、LoRA、结构、索引、receipt被拒绝；合法不同N checkpoint共享E0原始图像索引；不同种子允许不同LoRA摘要；旧E0/E1/E2回归通过。最后用C-V2-01真实checkpoint完成重载和导出闭环才标DONE。

## D-V2-02：给A的真实分数与完整排名

- 可先做：新增计划中的 `text_export.py`和导出入口；真实模型计算原句/变体匹配分数；原句和同义句检索，错误编辑不当整库qrels。
- 交付：每个实际method/seed一个 `fgir-semantic-scores-v1`文件（字段见[新版A交接第5节](handoff-a-v2.md)）；对应标准检索run-v2、receipt、模型/协议摘要、实际命令、环境与日志。逐样本scores覆盖original及全部variant ID；完整图库排名或显式空返回，统一深度；解析预测由B提供，不用金标拷贝冒充预测。
- 验收：用实际冻结val协议运行A的evaluate/compare；排名、模型与receipt身份能追到真实制品；缺失解析/排名明确为缺测，不能填0。多方法比较保持相同协议、基础权重、tokenizer、配对种子和能力覆盖。
- 阶段顺序：先交N0/试点val结果给C选择，随后按C-V2-02的实际训练逐个补齐N1/N2/N3。正式test导出等A-V2-05的test门槛解除。手工synthetic接口测试不能标成真实交付。

## D-V2-03：服务、界面与性能

- 立即做：`service.py`按raw_clip/feature_mlp/text_lora分发；注册表驱动 `app.py`显示实际可用模型；缓存键绑定base/LoRA摘要，独立文本模型实例，不能向E0共享encoder注入LoRA。
- 交付：真实可用配置、缺制品诊断、身份完整且不泄漏个人绝对图片路径的JSON导出，更新演示文档和D报告。
- 验收：C/D制品齐备后实测N2→E0→N3→N2输出恢复、真实Top-K图、准备权重后断网查询；预热后p50/p95，冷启动/编码/排序/端到端与GPU同步、设备/K/图库/样本数齐全。不存在的N模型不展示为可成功入口；未完成真实切换验收前不能标DONE。

## A-V2-04：冻结真实val金标

- 输入：B-V2-01候选与H-V2-01真实复核结果。核查完整30组或有据补充的源图覆盖、各现象有效数、排除原因、争议及人工身份；结构校验不会替你判断标注是否充分。
- 执行：将已审完整集合保存为新版本，运行 `validate-semantics --purpose eval --data-root data`；按新版A交接第4节冻结到全新的val目录，记录协议及各成员SHA-256、test接触说明、覆盖审计。
- 交付：真实val协议、samples、审核/排除报告及摘要给C/D；train与val/test各自管理。P0只有数据及人工门槛一并达到才标通过。

## A-V2-05：真实评测、正式test与至少12例分析

- 先做：收到D-V2-02分数后运行val evaluate/compare，核查null及覆盖、排名差共同有效项和源图宏平均，给C保留可追溯反馈。
- 正式test门槛：C的配置、checkpoint选择规则冻结；A/B按既定规则构建独立test语义组，A组织真人初标/不同人复核并另行冻结；披露既有test接触。30组val不得换标签冒充test。正式100—200源图规模若缩减，明确实际范围和限制。
- 交付：固定标准检索与语义诊断结果、逐样本/源图指标、配对源图bootstrap与多种子统计；至少12个真实图像案例，覆盖绑定/方向/同义/错误追加和改善/失败/退化。无某种结果时如实报告缺口，不杜撰案例。
- 验收：原因字段来自真实看图归因，保留审核来源；外部任务与整库R@K单列，synthetic不进入真实效果报告。更新A进度、结果章节及任务板。

## 可以直接给接手agent的指令

- B：`执行新版B：先读AGENTS.md和docs/research-v2-tasks.md，落实B-V2-01并准备B-V2-02；完成代码、可运行候选导出、测试和交接，真实人工复核保持待办。`
- C：`执行新版C：按任务板从C-V2-01实现可导LoRA和真实N0小batch，接着完成C-V2-02可独立部分；依赖缺失要列出具体文件并继续可做工作。`
- D：`执行新版D：按任务板开展D-V2-01和D-V2-03，准备D-V2-02导出；保留旧v1/E流程，真实权重到位后完成制品、排名与切换验收。`
- A：`继续新版A：核实H-V2-01和B/C/D交付，依次执行A-V2-04、A-V2-05；不得把未审草稿或合成结果当真实金标和成绩。`

初版仅建立交接入口与任务卡；后续实现与本机补全已记录在上表和报告。没有向其他会话发送消息或替真人签署审核。之后每项更新请记录：状态、执行者、实际交付路径/摘要、测试结果、仍缺输入及下游解除条件。
