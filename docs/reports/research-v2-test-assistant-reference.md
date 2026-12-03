# 正式 test 的助手参考意见

2026-12-01 · Codex/assistant。按 100 组正式 test 工作稿的展示顺序，查看 100 张来源图、309 条候选和 9 个关联组件。逐图说明保留、修订或暂缓的理由。原候选和照片摘要均与交付包一致。 [逐组看图页](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html) · [逐项 JSONL](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/reference-opinions.jsonl) · [核对回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/receipt.json)

| 项目 | 助手参考判断 |
| --- | --- |
| 100 条原句 | 69 条建议保留，29 条关键信息待核，2 条与图片冲突。 |
| 95 条同义候选 | 52 条基本等义，其中 38 条所在原句也建议保留。43 条建议改写或移除。 |
| 100 对真假追加 | 57 对符合原定真假顺序，其中 38 对所在原句也建议保留。6 对实际真假颠倒，9 对两边都被反驳，28 对至少一边证据不足。 |
| 9 条绑定编辑 | 6 条图像支持将其作为反例，其中 5 条所在原句也建议保留。3 条编辑应替换。 |
| 5 条方向编辑 | 5 条反转与画面冲突。第 092 组的前后关系清楚，原句的蹲姿仍待核，其余 4 组原句可保留。 |
| 9 个关联组件 | 建议修订片段边界或更换无效编辑。多处片段停在颜色词，缺少承载该颜色的名词。 |

## 优先核对

- 第 018 组原句写两个孩子都坐着，右边孩子实际在站。第 082 组把人与狗都写成站立，画面中的人明显蹲着。建议先暂缓这两个原句。更换原始描述时应另行绑定数据集中对应的原始查询。 [018](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-018) · [082](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-082)
- 第 034 组的橙白色属于摩托车，第 098 组跳起来接球的是狗。建议先纠正这类改变属性归属或动作主体的同义候选。 [034](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-034) · [098](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-098)
- 第 047 组拍于室内，候选将室外标作真。第 005 组看到五人，两条新增的人数描述都不成立。第 003 组没有可辨认天空，两种颜色均存疑。建议分别重建、换条件或暂缓，保留实际看图理由。 [047](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-047) · [005](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-005) · [003](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-assistant-reference-20261201-v1/index.html#task-003)

现在由你负责项目，可从上面的明显错误开始作单人初标，再逐组确认拟保留的原句和对照。当前正式 test 协议要求真人初标和另一位真人独立复核；参考意见的身份记录为助手，尚无新的人审记录或 test 分数。

## 项目负责人意见

项目负责人在会话中确认，其意见与上述逐组参考一致，采纳该版本的全部 100 组判断。采纳记录绑定具体版本摘要与覆盖范围，逐组理由继续标示助手来源。本次登记为项目负责人意见，正式 test 的逐项初标和独立复核状态仍为待完成。 [采纳记录](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-owner-opinion-20261201-v1/adoption.json)
