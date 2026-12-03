# 细粒度图文检索大作业验收与提交

系统使用 CLIP 将英文描述和图像映射到共享向量空间，以余弦相似度检索图库。研究部分在固定图片编码器和同种子训练设置下比较 N0–N3 文本 LoRA，分别检查标准检索和细粒度语义诊断。

## 一、整体验收

在**解压后的项目根目录**打开 PowerShell。第一次运行先执行安装脚本，等安装结束后再测试。

~~~powershell
.\install.cmd
.\test-course.cmd
node --test tests/test_semantic_review_controls.js
~~~

安装会在当前目录创建 `.venv`。在解压目录里如需直接运行 Python 测试，可使用以下命令。

~~~powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
~~~

本机复验共 207 项 Python 测试，206 项通过。Windows 无法创建测试用符号链接，相关一项跳过。Node 审核交互测试通过。使用 Streamlit 测试接口重新运行真实查询，E0、N2、N3 各返回 5 张可读图片。禁用网络连接时查询成功，完成 N2 → E0 → N3 → N2 切换后，N2 的排名、分数及制品身份一致。导出的 JSON 只使用便携图片 ID。

正式结果使用 12 个预先在 val 选定的 checkpoint。标准检索覆盖 5,000 条 test 查询和 1,000 张图库图像。冻结语义诊断覆盖 56 个源图、114 条候选。独立结构化解析预测缺测。 [正式 test 报告](reports/research-v2-formal-test-20261201.md)

## 二、打开检索网页

- 解压后双击顶层的 [01-打开检索网页.html](../01-打开检索网页.html)。网页直接显示真实查询 two dogs playing on grass 的三栏 Top-5 结果、图片 ID 和模型分数，所需图片已随包提供。
- 如需输入新查询，在依赖及本地资产齐全时双击 start-course-demo.cmd。实时检索使用 val 图库，正式成绩独立记录在 test 报告中。

## 三、换机运行与提交

- 提交 ZIP 包含源码、测试、冻结语义 test、标准结果摘要、逐样本语义结果、演示索引和 checkpoint、已验证的查询回放。完整 Flickr8k 图片集、CLIP 基座和运行依赖需要本地准备。
- 老师可以直接打开顶层网页查看包内图片。需要实时查询时，Windows 下依次双击 install.cmd、prepare-course-assets.cmd、start-course-demo.cmd。资源准备会联网取得固定来源的 Flickr8k 压缩包和 CLIP 权重，只从数据压缩包中提取本系统用到的 1,000 张 val 图片。
- 已准备好的图片会逐张校验并复用，模型与索引的权重摘要一致才会继续。Flickr8k 下载压缩包约 1.1 GB，另有 CLIP 权重，首次下载需要时间。
- 使用包内已核验的索引和固定 checkpoint 重算正式 test 时，用同一 Python 安装 threadpoolctl，再在项目根目录执行 python reproduce-test.py。重算写入独立目录。首次安装依赖需要网络。
- 按课程平台要求填写姓名、学号、组员和分工，然后上传主 ZIP。如果课程平台另收报告，可参考包内正式 test 报告。检查压缩包可以解开，并保留随附 SHA-256。

[正式 test 报告](reports/research-v2-formal-test-20261201.md) · [数据来源和使用范围](data.md) · [本地演示说明](demo.md)
