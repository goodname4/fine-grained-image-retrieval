# research-v2：真人接手说明

**全员分发请优先使用[完整人工操作手册](human-operation-manual-v2.md)和`dist/fgir-human-operation-20261030-v1.zip`。** 完整解压打开`index.html`，每人从A/B/C/D任务册进入；该精简操作包带全部实际图片、候选和组件，包含中文歧义清单、具体点击步骤、交叉复核筛选说明及提交模板。原`start-human-review.cmd`和下述历史完整研究交接包仍可使用，数据基线相同。

更新：2026-10-30。139组文本解析草稿、图片、旧助手判断、模型预测、程序校验与后续实验入口已准备完毕。你负责实际看图和研究判断；导入合并、结构修正、发布、冻结、训练和评测可交回agent执行。

## 1. 从这里打开

双击仓库根目录 `start-human-review.cmd`，或打开 `artifacts/human-review-ready-20261030-v2/index.html`。页面及images目录需保留在一起；无需安装Python、联网或启动服务。最新交接包为 `dist/fgir-human-review-ready-20261030-v1.zip`，换机后先完整解压，再打开入口。

| 页面 | 数量 | 内容 |
| --- | --- | --- |
| val/board.html | 33组、102变体、13组件 | 原30组＋3组方向补充候选 |
| train/board.html | 106组、334变体、39组件 | 原100组＋6组方向补充候选 |

所有原始候选都保留，包含助手建议排除和不确定的内容，供你核对。另有建议筛选版：val25组46变体，train88组140变体；不是正式金标或训练发布。原val30组A/B/C/D分配8/8/7/7不变，含补充后分别9/9/8/7；train含补充后27/27/26/26。A/B/C/D是任务标签，不是真人姓名。

## 2. 实际需要做的事

1. 选择“人工初标”，填写你自己的真实姓名和看图依据。逐项核对原句、对象/属性/关系、变体和组件；选择视觉判断和自然性，主动勾选已检查项，再点“记录本组人工审核”。填写姓名不会自动改状态，未逐项确认不能批量签署。
2. 不确定就保留uncertain并写清理由；原caption没说某事不等于图片反驳它。无效变体可点“移除并记录排除理由”，旧变体及关联组件会进入排除记录。真假追加须保留同一source/control_pair_id的一真一假，不能跨图凑对。来源、划分、原句和分配受保护。
3. 解析需要改动时，可展开JSON修正；也可以先保留不确定并写明“哪个对象/属性/关系应如何改”，把文件交给agent修成新版本后再确认，无需自己写代码。31组特殊歧义已逐组显示，包括指代、介词归属、比较人物、动作意图和T085的身份问题。
4. 点击“导出全部JSONL”，建议每几组下载一次备份。网页只在内存保存，刷新或关闭会丢失未下载的编辑；原始包不会被覆盖。文件另存新名字，不覆盖其他人的版本。
5. val初标后，交给**另一位真实的人**打开同一页面并“导入JSONL”，选择“独立复核”，填写其真实姓名、自己的看图意见并逐项核验。不能由同一人换两个名字或由agent充当第二人。若对保留标签有分歧，程序保留争议并显示数量；由第三位真人选择“第三人争议裁决”处理。第三人同样不能使用初标/已有复核人的身份。

训练标签也需真实图像核验；若另采用本地自动视觉核验，必须如实标automatic并有真实人工抽检。本轮是assistant意见，不是该路线的自动核验结果，不能直接改身份发布。

你可先做初标，把导出JSONL的路径交回本会话，再安排独立复核。无需你手动合并、跑训练或整理结果。遇到来源保护/结构校验错误，把文件和具体看图意见交回即可。

## 3. 必须由真人决定的研究问题

- 24组原句仍标uncertain（val8/train16）；你需确认支持、保留不确定或有据排除。
- 当前建议可用的绑定/方向对照很少：val绑定1＋方向2，train绑定2＋方向3。88组训练正例不等于88组有效语义负例。请判断覆盖是否足够、哪些排除合理、是否需按公开规则补充样本；不能为凑数强行判负。
- 新增3组val不自动替换原30组。正式集合规模、替换和覆盖/排除清单须明确确认，工具检查不能代替这一判断。
- 正式test仍须方法、配置和数据冻结后，再构建/真人复核；历史test接触继续披露。

## 4. agent收到文件后执行

以 `data/semantic/val-human-ready-v1/samples.work.jsonl` 和 `data/semantic/train-human-ready-v1/samples.work.jsonl` 为本次共同基线。初标与独立复核分阶段合并；第二阶段基线必须是初标合并后的版本，不能把不同阶段文件强行覆盖。合并工具保留冲突和双方内容。

```powershell
.\.venv-abcd-acceptance\Scripts\python.exe -m fgir merge-semantic-reviews --samples data/semantic/val-human-ready-v1/samples.work.jsonl --reviews 实际初标导出文件.jsonl --output data/semantic/val-human-initial-merged-v1
.\.venv-abcd-acceptance\Scripts\python.exe -m fgir audit-semantic-review --samples data/semantic/val-human-initial-merged-v1/samples.work.jsonl --expected-source-count 30 --output artifacts/val-human-initial-audit-v1
```

以上“实际初标导出文件”仍待真人产生；现有CLI已注册实测，不代表这份未来文件已存在。agent会按真实审核判断另存有效集合和完整排除清单，处理缺项/争议，确认覆盖后再调用freeze-semantics。不能直接把仍含uncertain或未审项的33组文件冻结。

train完成真实核验后，先用export-semantic-train --check-only检查，再另存release；若含automatic标签，training-audit必须由真实抽检产生，绑定最终发布samples.jsonl的实际字节。未审记录整组排除；同一release供所有N方法使用。

后续默认文件路径为 `data/semantic/train-verified-v1/samples.jsonl`、`data/semantic/frozen-val-v1/protocol.json`。独立模型预测已覆盖全部33/106组，位于 `data/semantic/val-independent-parsing-predictions-v1/predictions.json` 与train对应目录；它们不包含本次助手修正的解析，未来有效子集可直接按source ID选择。

已实测的检查入口：

```powershell
.\.venv-abcd-acceptance\Scripts\python.exe scripts/continue-after-human-review.py
```

默认仅检查；只有真实输入齐备且通过现有门槛，显式加--run才启动15组实验。目前缺两份人工产物时会拒绝启动，不产生optimizer或假成绩。人工数据返还后，训练、D导出与A评价继续由agent处理。

详细证据与摘要见 [本轮报告](reports/human-review-ready-20261030.md)。
