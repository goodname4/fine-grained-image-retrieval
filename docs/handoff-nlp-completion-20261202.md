# 原路线补全交接

2026-12-02 · NLP5组

使用 `artifacts/nlp-completion-20261202-v2/`。三项材料均已生成，当前状态为 `WAITING_HUMAN`。原冻结数据及成绩继续作为第一轮证据。

回收位置为 `artifacts/nlp-completion-human-returns-20261202-v1/` 下的 `parser/`（JSON）、`direction-train/`（JSONL）和 `direction-test/`（JSONL）。请保留各人原始导出。

| 材料 | 组数 | 打开位置 |
| --- | ---: | --- |
| 解析盲标 | 56 | [parser-blind/index.html](../artifacts/nlp-completion-20261202-v2/parser-blind/index.html) |
| 方向训练候选 | 30，动作角色互换 10，空间关系反转 20 | [direction-train/review/board.html](../artifacts/nlp-completion-20261202-v2/direction-train/review/board.html) |
| 方向测试候选 | 20，动作角色互换 6，空间关系反转 14 | [direction-test/review/board.html](../artifacts/nlp-completion-20261202-v2/direction-test/review/board.html) |

## 一、解析盲标

1. 各成员选择原有 A/B/C/D 角色。每人初标 14 题，另独立复核 14 题。A 与 B 互审，C 与 D 互审。初标和复核都只看原句，各自完成后导出 JSON。分发时只交 `parser-blind/index.html`，它已内嵌题目。
2. 在原句中选名词中心词作为实体。属性值选原文词，并选明所属实体。关系选原文中的连续谓词或介词短语，再分别选语义主语和宾语。主动句按施事到受事，被动句按含义确定两端。对范围或指代有分歧，在备注里说明。属性名称尽量统一用 `color`、`size`、`count` 等基本类别。
3. 练习例句 `A small goat follows a gray horse.`。实体是 `goat` 和 `horse`，`small` 属于 `goat`，`gray` 属于 `horse`，`follows` 从 `goat` 指向 `horse`。这个例句用于对齐标注口径。
4. 每题点击确认，关页前导出。回收文件用校验器核对题包、角色、原文位置和自审冲突。第三人裁决分歧后，通过真人记录在新路径冻结解析金标，再与固定预测计算实体、属性绑定和有向关系 F1。

原本冻结的 56 句全部绑定到此前本地生成的预测，原记录中 53 组与模型解析逐字段完全一致。`parser-reference/` 是回收评分时用的独立目录。盲标者在提交前不接触这里的预测和旧解析。关于第一轮的人工确认范围，见 [原正式测试](reports/research-v2-formal-test-20261201.md:3)。

返回文件校验示例。最后的参数是实际回收的 JSON，可分批传入，输出使用新版本目录。

```powershell
$env:PYTHONPATH = (Resolve-Path -LiteralPath src).Path
python scripts/check-parser-blind-returns.py --tasks artifacts/nlp-completion-20261202-v2/parser-blind/tasks.json --output artifacts/parser-blind-returns-v1 returns/A-initial.json returns/B-review.json
```

## 二、方向样本的看图复核

1. 训练与测试的材料分别处理。复制审核页时保留相邻的 `images/` 目录。看图核对原句是否成立，反向句是否明确与图像矛盾，以及两句是否自然。空间方向按同一观察参考系判断。图片无法确认谁在追谁、前后被遮挡或反向句也成立时，记录排除理由。
2. 同时核对组件和整句使用同一次方向编辑，组件保留两端对象和动作或关系。每类审核使用两位组员，保留图片依据、姓名、意见及争议。交回各自的 JSONL 导出，按原有流程合并、裁决和冻结。
3. 训练审核通过后，合并原 51 个已核验训练源图和新增合格样本，另发一个训练版本。现有 `n2.json` 与 `n2-no-relation.json` 已提供配对配置，使用相同训练数据、随机种子、预算和验证选择规则。先冻结配置和验证协议，再运行正式测试。
4. 测试候选只进入诊断。现有 test 方向样本 4 组与新增复核通过的样本分别报告，再按固定协议给出汇总。试验仍需报告方向正确项胜率、同义查询共同命中率和整体 R@1。

筛选按预先写入脚本的文本规则、SHA-256 固定顺序及每场景一组执行。测试补充排除了原 100 个历史草稿场景与此后 100 个语义任务场景，旧冻结的 56 组包含在排除集里。此前使用完整 Flickr8k 标准测试集的记录仍需在报告披露。候选通过原文锚点、划分、图片摘要和本地 CLIP 分词检查。30 个训练组的关系组件都比原句短，候选的视觉真假仍需看图确认。

[筛选与来源回执](../artifacts/nlp-completion-20261202-v2/receipt.json) · [原配对实验要求](research-v2-tasks.md) · [方向消融配置](../configs/training/n2-no-relation.json)
