# research-v2 定稿候选包

2026-11-30 · Codex / assistant。定稿候选以已合并的真人复核、匿名意见和发布预检工作稿为基础。为每个现有样本记录保留或暂缓原因，补充稀缺现象，保留旧版本和审核历史。所有新增文本、解析和组件保留草稿状态。

## 候选覆盖

| 划分 | 候选源图 | 属性绑定 | 方向关系 | 同义句 | 成对真假追加 | 短于整句的关联组件 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| val | 26 | 6 | 4 | 13 | 10 | 9 |
| train | 59 | 4 | 3 | 31 | 40 | 7 |

现象按独立源图计数，同一源图可以覆盖多个现象。表格为待定稿候选计数。其中 BV09、BV11 存在明显的词汇先验，DV03 的带领关系需进一步核实。排除这些辅助案例后，val 候选仍涵盖 4 个绑定源图和 3 个方向源图。当前 val 候选规模距离约 30 源图的试点目标还有差距，最终规模和限制随覆盖决策记录。 [候选覆盖及摘要](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/receipt.json) · [逐组处置](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/dispositions.jsonl)

## 阶段性交付

- **val 原有样本。** V23 保留白狗、蓝帐篷绑定与其组件，缺天空证据的两条追加成对移出；V19、V21 补回同义句遗漏的条件；SV00 使用较短方向组件。 [val 候选数据](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/val.candidates.jsonl) · [val 看图页](../../artifacts/research-v2-final-candidate-20261130-v1/val-review/board.html)
- **val 补样。** 在候选冻结前，按固定的颜色词、归属名词与查询 ID 排序规则选出 18 张新 val 源图，逐图筛选后保留 5 张绑定候选，另外 13 张留存暂缓理由。另从 val 的追随、前后及带领类原句筛查补入 3 个方向候选，保留可区分角色及其同次错误编辑。规则只使用 val 样本，原试点和补样筛选均有记录。 [固定绑定选样](../../artifacts/research-v2-final-candidate-20261130-v1/binding-screen/selection.json) · [5 组绑定补样页](../../artifacts/research-v2-final-candidate-20261130-v1/val-binding-review/board.html) · [3 组方向补样页](../../artifacts/research-v2-final-candidate-20261130-v1/val-direction-review/board.html)
- **train 组件。** 属性绑定为 T018、T054、T064、T073，方向为 ST02、ST03、ST04。7 对组件正例与错误例均短于各自整句，且错误组件由同次编辑重建。ST02 的人鸟角色可能有词汇常识提示。 [train 候选数据](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/train.candidates.jsonl) · [train 看图页](../../artifacts/research-v2-final-candidate-20261130-v1/train-review/board.html)

## 定稿与发布条件

两份候选均通过草稿结构、源图实际字节、同次编辑与划分校验，val/train 源图和已知场景组无重叠。当前仅 2 个 val 和 14 个 train 候选保有可直接通过逐组正式校验的记录。val 整份文件首先在 V05 的未解决项被拒绝，train 整份文件首先在 T001 的未解决项被拒绝。新增源图与修订件还需要相应的真人证据；已确认的意见与新增内容的复核范围可以分别追溯。最终裁决后由项目确认实际保留范围并生成正式文件。 [val 正式校验](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/val-eval-gate.log) · [train 正式校验](../../artifacts/research-v2-final-candidate-20261130-v1/final-review/train-gate.log)

完整回归 206 项通过，1 项因 Windows 符号链接权限跳过。 [回归日志](../../artifacts/research-v2-final-candidate-20261130-v1/all-tests.log)
