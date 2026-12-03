# research-v2 缺口补全记录

日期：2026-10-29。执行者：Codex / assistant，本会话接续联合验收。工作基于`526374e`及已有未提交验收文档，未提交、推送或开启其他会话。结论：**B生成器缺陷已修复，真实val/train候选、本机C/D开发资源和审核接收工具已补齐；正式训练和评测仍等待真实人工数据。**

## 已完成的代码与验收

- `semantic_generation.py`在下标读取前拒绝空关系字段，保留逐项原因，畸形行不再中断后续记录；空属性owner也会被拒绝。生成前检查源绑定和既有目录。生成目录新增源码字节快照和清单摘要，每条记录绑定生成开始时的快照；运行期间其他代码变化不会替换已经捕获的字节。
- 新增`prepare-semantic-train`，按train源图与原caption独立确定性抽样、保持场景划分、检查实际图片字节、保留8/8/7/7原val分工。
- 新增`export-semantic-train`，逐源记录检查train审核门槛，排除未审/争议/assistant监督，导出完整排除内容、质量统计及release成员摘要；要求共同的有效编辑/组件与同义曝光池。自动标签必须另有真实人工抽检，检查逻辑与C训练入口共用，标准库CLI不导入torch。
- 新增`merge-semantic-reviews`与`audit-semantic-review`。不变的全量导出不会覆盖别人的新工作；同源不同修改保留所有提案、显式标记争议，禁止冻结/训练。覆盖审计报告真人复核、待审、各现象、not_applicable与源图数量，不替真人签署充分性判断。
- 新增`export-generation-parsing`，只接收摘要匹配的原始生成候选，单独保存人工修改前的预测。D的`export-text-lora --parsing-predictions`检查源caption/划分/manifest/样本覆盖后使用该独立预测；不传时仍为缺测。固定语言解析器与LoRA评分是不同模块，不能把所有N共享的解析结果声称为LoRA解析能力提升。
- D准备、验证与打包脚本支持新版本路径；打包包含未提交但未被忽略的新源码，拒绝覆盖已有ZIP。新增`configs/demo-local-v2.json`及`start-local-v2.cmd`，保留旧E流程及原配置。

全套unittest：**188项，187通过，1项Windows符号链接权限跳过**，56.184秒。B专项18项、审核接收专项6项、D专项10项通过，含整批不中断、原始源码快照、独立划分、排除清单、自动标签人工抽检、冲突阻断、预测来源及错caption拒绝。18个新版CLI帮助均正常；train发布CLI用明确synthetic完整夹具实际成功，真实草稿只产出BLOCKED预检；`python -S`禁用site-packages后train导出预检仍正常。合成数据没有混入下面的真实产物。

环境：`.venv-abcd-acceptance`，Python3.14.2、torch2.11.0+cpu、transformers4.57.6、NumPy2.4.1、Pillow12.3.0、Streamlit1.66.1。本轮采用CPU，没有修改系统torch或占用GPU训练。下载仅用于准备公开权重/依赖，所有模型推理在本地执行。

## 新生成的真实数据

| 输入 / 产物 | 实际结果 |
| --- | --- |
| val原始辅助源 | 仍为30组，分工8/8/7/7，8条assistant原句预审原样保留，0组独立人工金标 |
| `data/semantic/pilot-val-candidates-v2/` | 30组、101实体、18关系、99变体、10组件、79项拒绝；绑定6、方向4、同义29、真假追加各30；全部候选视觉标签uncertain |
| val样本SHA-256 | `22836bdf3d942502efa03a05dfcf3b7c62e738d0e82a33d9181c0e21686273ef` |
| `data/semantic/train-source-v1/` | 独立100张train图、每图1条原caption，A/B/C/D各25组；图片字节通过，没有val/test优化输入 |
| `data/semantic/train-candidates-v1/` | 100组、299实体、51关系、328变体、33组件、292项拒绝；绑定16、方向17、同义95、真假追加各100 |
| train样本SHA-256 | `172b81be5da199434a00262d44868d1af90fea9d40f652ab64805990d36687bf` |
| 独立解析预测 | `data/semantic/pilot-val-parsing-predictions-v1/predictions.json`，来自人工修改前的生成输出，30组；不会在未来人审后抄金标补预测 |

生成器为实际本地Qwen2.5-0.5B-Instruct，快照`7ae557604adf67be50417f59c2c2f167def9a775`，权重SHA-256=`fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`；提示词SHA-256=`b28c65ee6e46518e60798be21f2b45280ea996da5fa2c9533da0f44ffcc79be0`，seed42，CPU4线程、greedy。实际环境与来源在各`generation.json`，代码在各`source/`与`source-manifest.json`，原始模型输出和逐项拒绝完整保留。v2是新生成版本，不冒充B历史v1逐字节副本；历史源码摘要也没有补造。

审核页为`artifacts/semantic-pilot-val-candidates-v2/board.html`与`artifacts/semantic-train-candidates-v1/board.html`。val覆盖审计实际返回WAITING_HUMAN、30组待审、0组独立金标；train发布预检实际返回BLOCKED、100组排除、0组获准训练，没有创建`train-verified-v1/samples.jsonl`。

另传审核包为`dist/fgir-semantic-review-20261029-v1.zip`，17,845,308字节，SHA-256=`8d123e4bc9327311c49a5c4788b088e3e9b9d63e315c36068c63cfb1b4d265a3`；包含原助手预审、两类候选、源码快照、独立解析预测、带真实图片的两套审核页及真人交接说明，239个文件成员，CRC通过。包内没有虚构的真人记录或训练放行文件。

候选不代表高质量金标：模板真假、改写信息保持、方向与语法仍须真实看图判断。30组val的绑定/方向候选覆盖有限，不能用结构通过宣称正式诊断覆盖充分。100组train是明确的初始候选范围，不宣称完成全量训练数据准备。

## C/D本机开发资源恢复

真实基础CLIP已下载并保存到`models/clip-vit-base-patch32/`，权重摘要=`d5853196afb60ca6373692d9af911aacd8fa821af6d4af54720d4eb9c8f5da0a`，与历史报告一致。

- `data/features/clip-local-rebuild-20261029-v1/`：1000张val图片向量、5998张train图片向量；float32、禁TF32、确定性算法；均来自原始CLIP冻结图片塔。
- `artifacts/d-v2-local-rebuild-20261029-v1/e0-val/index.npz`：raw val索引，SHA-256=`7193f6daf8118de6d683a23c681505953a9390717549474403a2920a1d3ea025`。
- `artifacts/c-v2/n0-smoke-seed42-local-20261029-v1/`：真实16张train图、2次更新、16,384个LoRA参数。原参数摘要不变、图片输出差0、CPU重载文本/分数差0；best=`2dbed1f7f80c661615c77d4ff3c3a274ec6122716b8e2f2365cdc37f0f019a0c`，last=`12b401025de3e2d6df558bd0d2e2f5ac17a847778514bca9c8d70dcafcefa976`。
- `artifacts/d-v2-local-rebuild-20261029-v1/n0-development/`：真实checkpoint、receipt、文本特征和run-v2，5000条val查询，每条1000图完整排名。
- `data/prepared/flickr8k-v1/retrieval-v2.json`：新建本机回调索引位置和CPU编码配置，没有覆盖原冻结文件。

这些是本机新重建，**不是C原开发ZIP，也不是D旧资源包**。模式保持development_smoke、semantic_dataset_sha256=null，不评分为正式N0、不用于正式选模。原C包逐字节核对仍未发生，它不阻止当前开发演示。

本轮独立开发交接包为`artifacts/c-v2/c-v2-local-development-handoff-20261029-v1.zip`，141,413字节，SHA-256=`8a0625df5c1ab3bf018fc7f2d4991911527ba5e2da9f6ec45319345fb4386ae1`，包含12个checkpoint/配置/日志/审计成员，CRC通过。

本轮实测E0→N0-development→E0→N0-development结果精确恢复；图片存在、离线查询、便携JSON和Streamlit实际按钮检查通过，页面返回10张真实结果图。1000图图库、K=10、CPU、4条查询各5次、每模型预热4次，端到端p50/p95：E0为25.93/28.72毫秒，N0-development为49.06/62.83毫秒。报告含冷启动/编码/排序分段；不包含浏览器绘制与图片解码，且与本轮其他CPU任务并行，不能称为正式N2/N3性能。

开发资源包：`dist/fgir-v2-local-ready-20261029-v1.zip`，SHA-256=`960a9228b4fc53eaf9417a030f16fe5c1c2bb89f05b57053975b8565b7dca30f`。保留原文件名/摘要区别，未上传外部服务。CRC、独立解压和禁止socket连接后的本地查询验证见本轮证据。

本机可运行`start-local-v2.cmd`；只显示真实可用的E0和N0-development，不展示缺失的正式N2/N3为成功入口。全新机器按包内说明安装依赖后使用；第一次依赖安装需要联网。

## 实际命令与证据

本轮命令均已经执行，日志在`artifacts/research-v2-completion-20261029-v1/`：

```powershell
.\.venv-abcd-acceptance\Scripts\python.exe -m fgir prepare-semantic-train --output data/semantic/train-source-v1 --count 100 --seed 42 --code-revision 526374e-dirty
.\.venv-abcd-acceptance\Scripts\python.exe artifacts/research-v2-completion-20261029-v1/complete-candidates.py
.\.venv-abcd-acceptance\Scripts\python.exe scripts/prepare-d-v2-local.py --rebuild-development --device cpu --batch-size 16 --threads 4 --output-root artifacts/d-v2-local-rebuild-20261029-v1 --features-root data/features/clip-local-rebuild-20261029-v1 --development-output artifacts/c-v2/n0-smoke-seed42-local-20261029-v1
.\.venv-abcd-acceptance\Scripts\python.exe scripts/verify-d-v2-local.py --config configs/demo-local-v2.json --export artifacts/d-v2-local-rebuild-20261029-v1/n0-development --output-root artifacts/research-v2-completion-20261029-v1/real-demo-verification --device cpu
.\.venv-abcd-acceptance\Scripts\python.exe scripts/build-demo-package.py --include-v2-assets --config configs/demo-local-v2.json --output dist/fgir-v2-local-ready-20261029-v1.zip
```

已存在目录/ZIP拒绝覆盖；换机重建或重跑须选择新版本路径。`data/`、`artifacts/`、`models/`、`dist/`都被Git忽略，拉源码不能取得这些资源。摘要、真实统计、审核/训练预检、开发审计及包验证精简副本见同目录`research-v2-completion-20261029.json`，实际文件在上述路径。

## 尚未完成与下一步

1. **H-V2-01，WAITING_HUMAN**：30组val真人初标、另一位真人互审、争议处理与覆盖/排除判断，入口见[真人审核交接](../handoff-human-v2.md)。
2. **B-V2-02，BLOCKED**：100组train候选真实视觉核验；采用automatic时还需真人抽检。出口已具备，但不能把草稿包装成train-verified。
3. **A-V2-04，BLOCKED**：真实val独立金标与覆盖判断到位后，另存版本并冻结；当前没有frozen-val协议。
4. **C-V2-02、D-V2-02，BLOCKED**：最新真实预检只缺上述核验train和独立frozen-val。齐备后执行N0—N3/去关系×42/43/44共15组实验，保留全部验证选择/失败记录，再导出真实分数与完整排名。
5. **D-V2-03、A-V2-05，BLOCKED**：正式N2/N3到位后做真实切换/性能；方法与数据冻结后，另建独立test真人复核及正式评测、多种子统计、至少12个真实案例。没有以开发权重或合成结果补齐这些成绩。

本轮解除的是代码、候选与本地开发资源缺口。真实人工判断仍须由真人实际完成，不能由agent填写身份或放宽校验器来解锁。
