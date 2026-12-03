# research-v2 修订工作稿与发布预检

2026-11-30 · Codex / assistant。根据两批匿名确认整理了新的 val 和 train 工作稿，并重新运行项目覆盖审计及发布门槛。正式 val 冻结和 train 发布仍受阻。

## 新版工作稿

保留合并基线的 val 33 组、train 106 组、原句、源图和划分。另存 58 组共 109 项明确改动，包括移出 64 条变体或组件、修订 24 条同义句、修复 10 条追加断句、重配 6 条追加及处理其他 5 项原句、解析和组件问题。所有变更均与已登记的意见回执绑定，旧候选及旧审核记录可从逐项日志回查。新增或改写的候选保留草稿状态。两份工作稿均通过结构与源图字节校验。 [val 工作稿](../../artifacts/research-v2-release-preflight-20261130-v1/val/samples.work.jsonl) · [train 工作稿](../../artifacts/research-v2-release-preflight-20261130-v1/train/samples.work.jsonl) · [逐项日志](../../artifacts/research-v2-release-preflight-20261130-v1/edit-log.jsonl)

V23 成对移出缺天空证据的追加，保留原绑定候选及其组件供定案。T054 将 `an black` 改为 `a black` 并同步重建包含 `vest` 的组件跨度。T016、T050、T080 的真假追加已在草稿中重配。V01、V17 的原句按独立意见暂缓；因此逐组通过评测校验的 val 从 5 组降至 3 组。其余需判断或暂缓的项目保留原问题和对应意见。

## 第 2 步：覆盖审计

| 检查 | 实测 |
| --- | --- |
| val 逐组 eval 校验 | 3/33 组通过。其中方向 1 组、绑定 0 组、同义 2 组、完整真假追加 2 组 |
| train 逐组 train 校验与发布预检 | 17/106 组通过，89 组未进入预检接纳集合 |
| train 可用组件粒度 | 预检接纳集合仅 3 个方向组件，正例和错误例都与各自整句完全相同。真正短于整句的有效组件为 0 |

train 导出器的最低结构预检报告 `PENDING_RELEASE_VALIDATION`，现有三个整句组件满足其「存在关联组件」条件。研究设计要求 N1/N2 使用同次编辑并比较整句与组件监督，当前接纳集合无法支撑这项比较。V23、T054 和已有分歧意见的 T073 是可继续定案的绑定候选。覆盖是否接受以及实验结论范围仍待项目实际签核。 [val 覆盖](../../artifacts/research-v2-release-preflight-20261130-v1/val-coverage/coverage.json) · [train 预检](../../artifacts/research-v2-release-preflight-20261130-v1/train-check-only.json) · [实验设计](../experiments.md)

## 第 3 步：正式发布

在新路径实测完整 val 工作稿冻结，现有工具因未解决争议拒绝，未产生协议目录。train 只运行发布预检。正式实验预检确认仍缺 `data/semantic/frozen-val-v1/protocol.json` 与 `data/semantic/train-verified-v1/samples.jsonl`。上游需先完成剩余逐项处置，核验裁决记录及覆盖范围，再由 A、B 分别冻结或发布。 [执行证据](../../artifacts/research-v2-release-preflight-20261130-v1/preflight.json) · [正式输入预检](../../artifacts/research-v2-release-preflight-20261130-v1/formal-inputs.json) · [人工操作手册](../human-operation-manual-v2.md)

语义专项 36 项全部通过。隔离环境完整回归 206 项通过，1 项因 Windows 符号链接权限跳过。 [专项日志](../../artifacts/research-v2-release-preflight-20261130-v1/semantic-tests.log) · [完整日志](../../artifacts/research-v2-release-preflight-20261130-v1/all-tests.log)
