# research-v2 正式发布剩余清单

2026-11-30 · Codex / assistant。逐项对照初标合并稿和定稿候选。上一版在候选筛除后给部分样本加了助手暂缓标记，这些标记额外阻塞了已经复核且内容未改动的保留项。本版对源句、解析、保留的变体与组件及其人工记录逐字段核对；完全一致时才将助手标记归档到独立日志。保留的真人意见和真实分歧均照原样记录。 [归档日志](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/archived-assistant-markers.jsonl)

## 可按缩减试点范围签核

| 数据 | 现有通过校验的集合 | 实际覆盖 |
| --- | ---: | --- |
| val | 14 个独立源图 | 绑定 1、方向 1、同义 9、成对真假追加 8。SV00 沿用已复核的整句方向组件 |
| train | 50 个独立源图 | 局部绑定组件 2、同义 26、成对真假追加 34；局部方向组件 0 |

两份子集均通过正式用途验证和源图字节校验。train 发布预检已接纳 50/50 组，val 覆盖审计只剩 14 组低于原约 30 组规模这一项。若接受缩减试点，项目负责人只需一次签核确认实用集合、排除和结论范围，随后可执行成对正式发布。该范围可做小规模验证及绑定组件试跑，方向监督粒度及其消融的结论需留待方向组件齐备。 [val 已复核子集](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/val.reviewed-subset.jsonl) · [train 已复核子集](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/train.reviewed-subset.jsonl) · [覆盖审计](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/val-coverage/coverage.json) · [train 预检](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/train-check-only.json)

## 若保留较完整的候选范围

- **val** 另有 12 个源图待定，包括 8 个新源图和 V06、V18、V19、V21 的修订或争议。SV00 的短组件也是待定件，但其原已复核版本已纳入上表。26 个现有候选全部定案后，若仍按原约 30 组继续扩充，按确定的规则补约 4 个有效源图。
- **train** 另有 9 组待定。其中 ST02、ST03、ST04 的短组件决定方向监督粒度比较是否成立；T054、T073 可扩大绑定覆盖；另 4 组属于追加文本修订或分歧。

完整逐项清单列明待定的 ID 和标签，已通过校验的保留内容直接沿用。正式路径仍等待项目发布范围确认。 [唯一待定清单](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/pending.jsonl) · [校验回执](../../artifacts/research-v2-release-checklist-20261130-v1/checklist/receipt.json)
