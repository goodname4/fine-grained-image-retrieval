# 正式 test B 独立看图复核入库

2026-12-01。B 确认项目负责人已定稿的逐组意见归属 A，并确认本人已逐项核对 A→B 分工下的 25 组原图、77 条候选和 2 个组件，采纳助手给出的逐组判断。Codex 按会话确认转录 B 的真人独立看图复核，逐项保留 A 原判、B 判定、原始查询 ID、源图摘要及意见来源。 [A 的确认意见](research-v2-test-owner-opinion.md) · [B 复核回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-independent-intake-20261201-v1/intake.json) · [25 组逐项记录](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-independent-intake-20261201-v1/visual-reviews.jsonl)

## A、B 的分歧与共同待修项

| 组号 | A 的意见 | B 的意见 |
| --- | --- | --- |
| 037 | 原句和同义句可保留。 | 滑板无法由画面确认，两句暂缓；同图的另一视觉描述写的是轮滑。 |
| 045 | 原句和同义句可保留。 | 国旗贴片在球衣正面上缘、靠近肩部；两句的具体位置均待核。 |
| 057 | 一人、两人的追加均被画面反驳。 | 左岸目标难以辨认，两条均记证据不足。 |
| 077 | 绑定编辑及组件需改写或替换。 | 年龄词和长度词互换不构成自然的绑定反例，排除当前编辑及组件。 |

033、089 的追加真假颠倒为双方一致判断。待原句相关细节核实后，再按两人／一人和室内／室外重建真假对照。017 的整句换色可保留，组件拟延伸到帽子名词并重新核对跨度。 [画面依据与逐组记录](research-v2-test-b-assistant-audit-20261201.md)

## 工作稿及当前门槛

新工作稿共 100 组，其中 25 组附有逐项可追溯的 B 复核证据，余下 75 组与底稿逐条一致。合并冲突为 0，源图字节及草稿结构校验通过。逐项记录 SHA-256 为 `8d58d5c755823831d5d52f1a4806226df682c37dee76f194662188e19d6bc63d`，新工作稿 SHA-256 为 `c107d95a7780fe871a703825d053f25e9497613f65ccec1c3d47ad994046862a`。 [新版工作稿](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-independent-intake-20261201-v1/merged/samples.work.jsonl) · [合并回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-independent-intake-20261201-v1/merged/merge.json)

A-V2-05 保持 `WAITING_HUMAN`。本次确认证据覆盖原图、原句、候选和组件。结构化实体与关系解析及原生初标字段仍待逐项确认，现有分歧也待裁决。评测模式仍拒绝工作稿，正式 test 待处理完毕后才能冻结评分。 [任务板](../research-v2-tasks.md) · [B 复审指引](research-v2-test-b-review-guide.md)
