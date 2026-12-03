# research-v2 完整范围发布待交接

2026-11-30 · Codex / assistant。完整候选达到 val 30 个源图、train 59 个源图。两份工作稿通过草稿结构、同次编辑、源图字节及划分校验。源图和已知场景组无跨划分重叠。 [候选数据和摘要](../../artifacts/research-v2-full-release-20261130-v1/handoff/receipt.json)

沿用上一版已复核记录。SV00 的正式候选沿用原团队复核过的整句方向组件，较短的替代件另外保留。T009 沿用已复核的同义句，把室内外缺证的两条追加成对暂缓，保留原句和待定记录。 [沿用与暂缓证据](../../artifacts/research-v2-full-release-20261130-v1/handoff/carried-review-and-held-items.jsonl)

val 继续沿用在前一批设定的颜色词、归属词和查询排序规则，在后续 14 个新场景中保留 4 个颜色归属清晰且换色后依然合理成句的候选。RV03 为白上衣和深蓝短裤，RV04 为白夹克和浅蓝帽，RV06 为网球场上的白上衣与黑裙，RV12 为深蓝上衣和红头盔。四组各有原句、结构化解析、整句换色及同次编辑组件，均标草稿。 [14 个筛查场景](../../artifacts/research-v2-full-release-20261130-v1/handoff/additional-val-screen.jsonl)

| 数据 | 完整候选 | 正式用途校验已通过 | 待补记录 |
| --- | ---: | ---: | --- |
| val | 30 | 14 | 12 个新源图需真人初标和另一位真人独立复核；V06、V18、V19、V21 只需处理列出的解析或新文本 |
| train | 59 | 51 | T008、T016、T050 的追加修订；T054 的绑定句和组件；T073 的标签裁决；ST02、ST03、ST04 的短组件 |

待办页只包含上表的 24 组。SV00 的旧版以及当前通过校验的记录可沿用。12 张新 val 图需要真实双人记录；其余各项复核针对被指出的修改或争议。可回传对应样本 ID、分项决定与可见依据，已有意见和排除留痕可追溯。 [val 待办看图页](../../artifacts/research-v2-full-release-20261130-v1/val-pending-review/board.html) · [train 待办看图页](../../artifacts/research-v2-full-release-20261130-v1/train-pending-review/board.html) · [val 逐项清单](../../artifacts/research-v2-full-release-20261130-v1/handoff/val.pending-tasks.jsonl) · [train 逐项清单](../../artifacts/research-v2-full-release-20261130-v1/handoff/train.pending-tasks.jsonl)

完整 val 与 train 的正式用途校验均返回退出码 2，分别首先卡在 V06 的解析待定和 T008 的追加修订。实际正式范围的两份文件待具备上述复核与处置后生成。未创建正式路径，也未启动训练或触碰正式 test。 [val 门槛日志](../../artifacts/research-v2-full-release-20261130-v1/handoff/val-eval-gate.log) · [train 门槛日志](../../artifacts/research-v2-full-release-20261130-v1/handoff/train-gate.log)

隔离环境完整回归 206 项通过，1 项因 Windows 符号链接权限跳过。 [回归日志](../../artifacts/research-v2-full-release-20261130-v1/all-tests.log)

## 12 个新 val 源图的 A/B 确认

刘明昊（A）和赵佳中（B）在会话中确认已检查 12 组分配工作稿。Codex 按其确认转录两阶段记录，保留助手预填历史和原始回执。12 组中 5 组保留、2 组辅助、5 组暂缓。合并后 21 组通过 val 正式用途校验，其中主分析 19 组、辅助 2 组。原有 V06、V18、V19、V21 四组未在本次 A/B 确认范围。 [A/B 回执](../../artifacts/human-val-ab-intake-20261130-v1/intake.json) · [合并工作稿](../../artifacts/human-val-ab-intake-20261130-v1/val.merged.work.jsonl) · [val 覆盖审计](../../artifacts/human-val-ab-intake-20261130-v1/val-coverage/coverage.json)

训练集合保持原状态，8 组待处置。若沿用 5 组暂缓决定，现有 val 集在余下四组定案后最多留下 25 个源图，含 2 组辅助；正式范围需与这些排除及覆盖结果一致。

## 完整候选分发

已生成本地分发包，含 val 30、train 59 的完整 JSONL、全部 89 张源图、离线看图页、逐组状态和文件摘要。独立解压验证通过 110 个成员、89 张图片摘要和 8 个入口链接。压缩包为 11,703,249 字节，状态标明完整候选。 [分发 ZIP](../../dist/fgir-research-v2-full-candidate-20261130-v1.zip) · [SHA-256](../../dist/fgir-research-v2-full-candidate-20261130-v1.zip.sha256) · [分发校验回执](../../artifacts/research-v2-full-release-20261130-v1/distribution-receipt.json)
