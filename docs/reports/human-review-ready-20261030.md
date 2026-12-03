# research-v2：独立准备完成与真人接手

日期：2026-10-30。执行者：Codex / assistant，本会话。用户要求先完成agent可独立执行的工作，再由真人处理必须人工判断的部分。

**当前不依赖人工数据的准备已完成：139组文本解析草稿、完整独立模型预测、审核表单、数据/资源/分词预检及条件式实验入口均已实际交付。正式研究阶段仍等待真实人工审核和覆盖决策；15组正式训练、正式分数与test没有伪称完成。** 保留此前全部未提交修改、源任务包、历史数据与ZIP；没有提交、推送、开启其他会话或调用外部AI推理。

## 已完成

| 交付 | 实际结果 |
| --- | --- |
| 原130组及补充9组文本解析 | 139/139逐条编写并锚定原文；422个对象、343项属性、283条关系。所有非语法词均被对象/属性/谓词span覆盖；这只是遗漏检查，不能据此证明语义正确 |
| 历史与引用迁移 | 每条保存previous_parsing、旧引用、映射策略及输入摘要。15个已不匹配新解析的历史方向目标明确退至句子范围，保留原因，不虚构新关系。436变体的文本/真假/自然性/原审核及52组件的同次编辑保留 |
| 人工问题清单 | 31组介词归属、指代、比较 referent、数量/动作范围等歧义列到页面和JSONL；24组原句仍uncertain，供真人实际判断。T085的不确定身份判断保持 |
| 统一审核入口 | `start-human-review.cmd` 指向 `artifacts/human-review-ready-20261030-v2/index.html`，val33组、train106组，附真实图片、解析、旧助手意见、导入导出与排除留痕，无需Python或联网即可审核 |
| 人工表单 | 必须输入真人姓名和自己的意见、主动逐项确认。初标不会自动继承旧复核人；独立复核拒绝相同初标人，分歧保留disputes；第三人裁决保留旧历史。支持移除变体并保留关联组件及排除理由。来源/划分/原句/分配/provenance受保护 |
| 完整独立预测 | 原30/100组模型预测未改字节；实际用本地Qwen补3/6组，组成val33/train106的完整模型预测。未读取作者解析计划或修订金标作为模型输入。分量样本、原始输出、模型/prompt、receipt均有摘要绑定 |
| 真实资源 | CLIP、5998图raw train缓存、1000图raw val索引、已有真实两步开发权重的重载/模型身份通过；本轮没有执行优化器更新 |
| 分词与实验预检 | 建议筛选版315条原句/变体/组件文本全部低于77 token限制（val最长28，train最长26），没有静默截断。正式实验预检只缺核验train和独立frozen-val两份人工产物；显式--run时也会在缺失门槛处拒绝 |
| 安装与回归 | 新wheel已构建并核对包含离线页面JS/HTML；完整207项测试，206通过、1项Windows符号链接权限跳过，36.690秒；生成专项27项、解析/审核转换专项6项及Node测试通过 |

审核表单用明确synthetic夹具实际点击验证初标、独立复核与争议留痕。真实页面仅检查加载、导航和空身份拒绝，没有代填真人身份。最终Node回归还确认新增争议不会反向写入旧review历史。真实val和train页面均已打开核对；图片加载正常，页面无横向溢出，截图在 `artifacts/human-review-verification-20261030-v1/review-page.png`。

## 当前工作包

| 划分 | 完整源组/变体/组件 | 解析对象/属性/关系 | 助手建议筛选 |
| --- | --- | --- | --- |
| val | 33 / 102 / 13 | 107 / 76 / 74 | 25组、46变体；绑定1组、方向2组 |
| train | 106 / 334 / 39 | 315 / 267 / 209 | 88组、140变体；绑定2组、方向3组 |

完整文件为 `data/semantic/val-human-ready-v1/samples.work.jsonl` 和train对应目录；建议筛选文件为各目录的 `samples.assistant-screened.jsonl`。所有源组仍标assistant，0组human金标；完整val的8组、train的16组原句仍uncertain。建议筛选仅便于查看，不自动成为正式发布集合。

原val30组分配8/8/7/7不改，补充3组有自己的分配，含补充后为9/9/8/7；train含补充后27/27/26/26。源图/派生文本划分保持一致，train与val不交叉；补充val不静默替换原试点。

解析方案为 `docs/reports/assistant-parsing-20261029/plans-v1.txt`，139条均由assistant依据原caption编写。单对象动作以action属性保留，不捏造事件实体；指代、比较对象、意图和不确定归属显式留问题。新解析是待真人确认的工作草稿，不是模型预测、真实人工金标或一次新的全量看图复核。

## 独立解析预测补齐

9组补充预测实际使用本机缓存Qwen2.5-0.5B-Instruct，CPU4线程、greedy、seed42，禁用下载；权重摘要 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`，prompt摘要 `b28c65ee6e46518e60798be21f2b45280ea996da5fa2c9533da0f44ffcc79be0`。最初误把snapshot路径作为model ID传入而被本地缓存检查拒绝，未运行模型；改用已缓存的模型ID后完整9组成功，失败与成功日志均保留。

原始模型输出与新补充输出另存为两个不可变分量，再生成明确标记为composite的预测输入；不是声称重跑了139组。导出器实际核对每个分量的samples/generation/receipt/raw字节、模型/prompt身份、ID及合并内容，拒绝错摘要、重复或不一致记录。

| 预测文件 | 覆盖 | SHA-256 |
| --- | --- | --- |
| `data/semantic/val-independent-parsing-predictions-v1/predictions.json` | 33组 | `18231533a1d22c139f8291ff55d58d5a2b114dadd8b4a90b4633e2467459bf3b` |
| `data/semantic/train-independent-parsing-predictions-v1/predictions.json` | 106组 | `db77cd4d24aecf5cfec3688dbaa9e8b98be29afab0d649d28986a4fb1177bd4d` |

源分量位于 `data/semantic/{val,train}-direction-parser-source-v1/`、`*-direction-parser-generated-v1/` 和原 `pilot-val-candidates-v5`、`train-candidates-v4`；合并的实际samples/raw/receipt位于 `*-independent-parser-input-v1/`。旧30/100预测摘要与上轮不可变ZIP清单逐文件一致，绑定证据为 `docs/reports/assistant-parsing-20261029/independent-prediction-bindings-v1.json`。模型预测质量没有拿助手草稿冒充gold评分；缺少人工数据时不填假F1。

## 已实测入口和证据

以下均是实际运行过的脚本，未虚构新注册CLI：

```powershell
python scripts/prepare-human-review-20261030.py
python scripts/render-human-review-inbox.py --output artifacts/human-review-ready-20261030-v2
python scripts/verify-human-review-ready.py --output artifacts/human-review-verification-20261030-final
.\.venv-abcd-acceptance\Scripts\python.exe scripts/research-v2-local-preflight.py --resources --output artifacts/human-review-preflight-20261030-v1
.\.venv-abcd-acceptance\Scripts\python.exe scripts/complete-independent-parser-20261030.py
.\.venv-abcd-acceptance\Scripts\python.exe scripts/continue-after-human-review.py
```

现有版本输出已存在，重建时须选新目录或使用全新接收环境，脚本不会覆盖旧目录。`continue-after-human-review.py`默认只检查；本轮显式--run的负例也实测拒绝，未产生正式输出或optimizer。未来两份真实输入通过门槛后，agent再用该入口启动N0/N1/N2/N3/N2-no-relation×42/43/44，而不要求你操作训练命令。

数据/页面/原记录/组件/独立预测复验：`artifacts/human-review-verification-20261030-final/verification.json`；资源和token预检：`artifacts/human-review-preflight-20261030-v1/preflight.json`；全部测试日志：`artifacts/human-review-tests-20261030-release.log`；模型补充日志：`artifacts/human-review-independent-parser-20261030-retry.log`。`git diff --check`通过，只有既有换行规范提示。

交接ZIP为 `dist/fgir-human-review-ready-20261030-v1.zip`；SHA见同名 `.zip.sha256`，逐成员清单在包内 `human-review-manifest.json`，构建/核对信息在 `artifacts/human-review-verification-20261030-final/package.json`。包包括实际139张图片、两版离线审核页、解析计划、源候选/审核记录、原始模型输出、完整预测、源数据元数据、源码/测试/新wheel及说明。它不含大模型权重/5998图缓存；本机训练资源已另行实际核对，换机训练须另传先前资源包或按交接重建，不能用synthetic替代。

## 你接下来只需完成的人工部分

1. 看图确认/修改真值、自然性、对象属性归属和31组歧义，说明不确定和排除理由；不要为覆盖强造负例。
2. val由另一位真人独立复核，有分歧再交第三位真人裁决；train完成真实核验或符合既定协议的真实人工抽检。
3. 确认覆盖、规模与排除/补充方案。有效训练错误编辑目前只有绑定2组/方向3组，不能把88组正例当作88组有效对照，也不能据此声称关系消融已经有说服力。
4. 把导出的JSONL路径交回本会话。合并、程序修正、来源检查、有效集合发布/val冻结、后续训练与评测继续由agent执行。

此时尚不存在 `data/semantic/train-verified-v1/samples.jsonl` 与 `data/semantic/frozen-val-v1/protocol.json`；正式训练、D正式分数与N2/N3切换、正式test和真实效果案例分析都待人工数据与后续模型到位。它们是明确受依赖阻塞的后续工作，没有因本次准备完成而标DONE。详细操作见 [真人接手说明](../handoff-human-v2.md)。
