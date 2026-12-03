# A 独立复核审核

日期为 2026-11-30。执行者为 Codex / assistant。**A 的转录包可作为待裁决工作稿接收。当前 val 和 train 均未达到正式发布条件。**

本轮逐行对照统一初标、A 的两版复核和助手底稿，复跑合并、数据覆盖审计及训练发布预检，并抽看 10 张源图。真人复核的证据为已保存的会话确认及转录回执。本轮图片判断均为助手意见。

## 复核记录

| 检查 | val | train |
| --- | ---: | ---: |
| 通过草稿结构与源图字节校验 | 33/33 | 106/106 |
| A 复核 B / C / D 初标的组数 | 9 / 8 / 7 | 27 / 26 / 26 |
| A 初标、待 B 复核 | 9 | 27 |
| A 已复核且有分歧或待修 | 20 | 69 |
| 其中与初标视觉或自然性标签有分歧 | 11 | 40 |
| 文件合并冲突 | 0 | 0 |

两版回执、样本、底稿、待办清单以及统一初标包中的 8 份原始提交均匹配记录的 SHA-256。新增 67 组与 v1 的 C/D 补充清单一致，原始分工和实际复核人均可追溯。B 初标的 36 组在 v1、v2 中逐行相同。103 组的源图、原句、解析内容、变体和组件文本均保持初标基线，源句及各项评判与助手底稿相符。初标审核对象保存在 `previous_review`，初标解析确认可回查统一基线。89 组待办清单与记录中的问题逐项一致。 [复核回执](../../artifacts/human-independent-intake-20261130-a-v2/intake.json) · [初标回执](../../artifacts/human-initial-intake-20261130-v2/intake.json) · [逐项审计](../../artifacts/a-independent-review-audit-20261130-v1/audit.json)

## 阻塞与抽查发现

1. **val 尚缺有效现象覆盖。** 33 组中只有 V01、V02、V03、V17 四组通过当前逐组评测校验。四组都有同义句和完整真假追加对照，绑定和方向的通过组数均为 0。V23 的白狗与蓝帐篷绑定有可见证据，A 已保留绑定，但整组因两条天空追加项缺证而待处理。SV00 的方向项仍待 B 复核。29 组待复核、修正或有据排除，随后还须完成覆盖签核。 [val 覆盖审计](../../artifacts/a-independent-review-audit-20261130-v1/val-coverage/coverage.json) · [待处理清单](../../artifacts/human-independent-intake-20261130-a-v2/follow-up.jsonl)
2. **当前 train 预检放行条件不足以支持 N1/N2 粒度比较。** 预检接受 18/106 组，其中 10 组已有 A 复核，另 8 组只有 A 初标。接受集合仅有 ST02、ST03、ST04 三组带关联组件的最小编辑，无绑定组件。三组组件正例逐字等于整句原文，组件错误例逐字等于整句错误编辑。ST02、ST03 已录入 A 保留意见，ST04 等待 B。正式使用前需要与同一编辑对齐的局部组件，或在研究决策中调整比较范围。 [逐项审计](../../artifacts/a-independent-review-audit-20261130-v1/audit.json) · [实验设计](../experiments.md)
3. **两条通过结构校验的 val 原句需要补核。** V01 的复审意见已注明单帧难确认翻腾方向，但保留的原句和同义句都明确写了后空翻。画面显示人物腾空倒悬，需复核人说明能否辨认向后翻转。V17 中左侧人物和牵绳相连的小狗可见，前景男子看起来站立，小狗向他立起，需复核原句 `A man and a woman walk their small dogs` 对两人的动作是否都有足够依据。这两条为本轮助手抽查意见，提交给实际复核人确认。 [V01 源图](../../data/images/2891162278_fbf96be4f4.jpg) · [V17 源图](../../data/images/3618504267_d7eaa495d0.jpg)

抽看任务为 V01、V02、V03、V05、V17、V23、SV00、ST02、ST03、ST04。V05 对看不到天空的两项均暂缓，与图片相符。ST02 的人和鸟还存在常识先验，记录中已提示。其余源图本轮核查字节与登记身份。

## 回归与状态

- 语义专项 36 项全部通过。隔离环境完整回归 207 项，206 通过，Windows 符号链接权限导致 1 项跳过。 [语义日志](../../artifacts/a-independent-review-audit-20261130-v1/semantic-tests.log) · [完整日志](../../artifacts/a-independent-review-audit-20261130-v1/all-tests.log)
- 完整 val 工作文件评测校验及完整 train 工作文件训练校验均返回退出码 2。训练导出只运行预检。 [val 日志](../../artifacts/a-independent-review-audit-20261130-v1/val-eval-gate.log) · [train 日志](../../artifacts/a-independent-review-audit-20261130-v1/train-gate.log)
- H-V2-01 保持 `WAITING_HUMAN`，A-V2-04 和 B-V2-02 保持 `BLOCKED`。先由 B 复核 A 初标的 36 组，按清单交不同真人处理标签分歧及修订，最后确认现象覆盖和实验范围。 [任务板](../research-v2-tasks.md)

复跑脚本和机器可读证据位于 `artifacts/a-independent-review-audit-20261130-v1/`。脚本从仓库根目录运行，复跑时复制到新的证据目录，以便保留当前结果。 [审计脚本](../../artifacts/a-independent-review-audit-20261130-v1/audit.py)
