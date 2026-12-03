# research-v2 缩减范围正式发布

2026-11-30 · Codex / assistant。用户在会话中确认已检查、直接发布现有通过校验的集合，并停止补样。本次发布真实 **val 21 组、train 51 组**，以现有真人记录和正式用途校验为准。

- **val 冻结完成。** 21 个独立复核源图，包含 19 个主分析组和 2 个辅助组。图库为原 val 1000 图。绑定 6 个源图、方向 3 个、同义 9 个、完整真假追加 8 个。排除当前工作稿中 5 个暂缓组和 4 个待修组。辅助组 BV09、BV11 单列。 [冻结协议](../../data/semantic/frozen-val-v1/protocol.json) · [辅助组](../../artifacts/research-v2-formal-release-20261130-v1/evidence/val-auxiliary.jsonl) · [val 排除](../../artifacts/research-v2-formal-release-20261130-v1/evidence/val-exclusions.jsonl)
- **train 发布完成。** 51 个已核验源图，排除 8 个未通过组。包含 27 条同义、34 对真假追加及 2 对局部绑定组件；当前发布的 train 方向组件为 0。 [train 样本](../../data/semantic/train-verified-v1/samples.jsonl) · [train 发布回执](../../data/semantic/train-verified-v1/release.json) · [train 排除](../../data/semantic/train-verified-v1/excluded.jsonl)

从正式路径重新加载并通过协议成员摘要、样本摘要、实际图像字节和源图/场景划分校验。下游脚本预检为 `READY`，缺失输入为 0。此预检验证程序输入；方向局部监督效果及关系消融仍缺相应训练数据。发布时未启动训练。历史接触过 100 条 test 细粒度草稿的事实保留在协议与实验设计中，本次发布没有新增 test 图文审查或用 test 选择配置。 [范围签核及文件摘要](../../artifacts/research-v2-formal-release-20261130-v1/evidence/release-scope.json) · [正式输入预检](../../artifacts/research-v2-formal-release-20261130-v1/formal-inputs.json) · [实验设计](../experiments.md)

隔离环境完整回归 206 项通过，1 项因 Windows 符号链接权限跳过。 [完整回归日志](../../artifacts/research-v2-formal-release-20261130-v1/all-tests.log)
