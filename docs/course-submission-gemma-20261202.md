# 细粒度图文检索大作业

**NLP5组 · 刘明昊、赵佳中、宋福岩、刘子铭**

## 本组研究

我们研究文本搜图对细节的判断。描述中的颜色属于哪个对象，谁在追谁，以及同一句话换个说法后能否找到同一张图，都是单独考察的问题。实验使用同一个 CLIP ViT-B/32，冻结图像分支，只训练文本侧 LoRA。在匹配训练预算和数据的条件下，比较四种监督方式。

| 实验 | 文本侧训练设置 | 测试集 R@1（三个种子均值） |
| --- | --- | ---: |
| N0 | 完整句图文对齐 | 53.840% |
| N1 | 加入完整句错误描述 | 53.847% |
| N2 | 对同一批编辑使用组件级监督 | 53.833% |
| N3 | 在 N2 上加入显式同义一致性约束 | 53.840% |

本轮未检出组件监督或同义一致性带来的稳定提升。正式语义诊断中，12 个运行在各项成功或失败判断上保持一致。训练使用 51 个源图，包含 2 组绑定编辑，缺少有效方向训练组件。测试的方向诊断也只有 4 个源图。结论适用于这次缩减范围的实验。 [LoRA 试点和数据范围](reports/research-v2-released-pilot.md) · [LoRA 正式测试与逐例分析](reports/research-v2-formal-test-20261201.md)

## 公开模型演示

实时网页使用 Google DeepMind 的公开预训练模型 EmbeddingGemma 2，在 Flickr8k 图库上运行本地检索。课程组直接使用固定权重，无课程数据微调。下表是公开模型在英文查询上的检索成绩。R@1 统计数据集指定的目标图排在第一的比例。

| 数据划分 | 图库 | 查询 | 首图命中 | R@1 | R@5 | R@10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Flickr8k 验证集 | 1,000 | 5,000 | 4,110 | 82.20% | 96.04% | 98.36% |
| Flickr8k 测试集 | 1,000 | 5,000 | 4,090 | 81.80% | 95.98% | 98.40% |

81.80% 衡量公开模型的整体检索能力。LoRA 各项训练改动的效果由上面的 N0–N3 受控实验评估。公开模型评测使用本地 CUDA BF16 推理，模型版本、查询设置和数据划分在运行前冻结。历史 CLIP 和 LoRA 实验曾使用同一 Flickr8k 测试集。 [公开模型卡](https://huggingface.co/google/embeddinggemma-2)

## 打开演示

1. 完整解压 ZIP，双击 `01-打开检索网页.html`。网页可离线观看 EmbeddingGemma 2 的真实 Top-5 检索回放。
2. 要输入新查询，在 Windows x64 上双击 `install.cmd`。首次安装需要联网和约 8 GB 可用磁盘空间。脚本会创建包内独立环境，准备模型权重并下载、校验演示图库。必要时会为当前用户安装 Python 3.14。
3. 看到 `Setup complete` 后，双击 `start-course-demo.cmd`。浏览器将打开本机页面 `http://127.0.0.1:8502`。输入中文或英文描述后点“检索”，可查看图片并导出 JSON。资源准备完成后可离线检索，实时展示使用 CPU，图片向量已随包提供。中文已通过示例检索验证。

首次安装会访问 PyTorch、PyPI、Hugging Face 和 Flickr8k 的 GitHub 下载镜像。下载中断后可再次运行 `install.cmd`。Flickr8k 用于课程教学，原图版权和 Flickr 条款见 [数据集项目页](https://hockenmaier.cs.illinois.edu/Framing_Image_Description/KCCA.html)。

## 复核材料

| 材料 | 包内路径 |
| --- | --- |
| 模型版本、权重与协议摘要 | `gemma-assets/release.json` |
| 验证集与测试集指标 | `gemma-assets/val-metrics.json`、`gemma-assets/test-metrics.json` |
| 实时检索源码和评测源码 | `scripts/course-gemma/app.py`、`scripts/course-gemma/engine.py`、`scripts/course-gemma/evaluate.py` |
| 三组真实演示结果 | `gemma-preview/replay.json` |
