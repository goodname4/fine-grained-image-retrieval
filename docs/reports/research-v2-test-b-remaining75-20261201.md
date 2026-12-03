# 正式 test 剩余 75 组复核底稿

2026-12-01 · Codex/assistant。补齐此前未收到逐项复审证据的 75 组，逐图核对 75 条原句、232 条候选和 7 个组件。候选包括 70 条同义、75 对真假追加、7 条绑定和 5 条方向。每组附原图、原始查询、候选全文、助手判断、画面依据及 A 的原判。 [75 组看图页](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html) · [逐项 JSONL](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/visual-reviews.assistant.jsonl)

## 看图结果

| 项目 | 组数 | 判定 |
| --- | ---: | --- |
| 原句可保留 | 50 | 画面支持原句的主要细节。 |
| 原句待核 | 23 | 至少一处关键细节无法从现有画面确认。 |
| 原句与画面冲突 | 2 | 018 的右侧孩子站着，082 的男子蹲着。 |
| 追加顺序正确 | 42 | 追加分句按既有顺序为真、假。 |
| 追加顺序颠倒 | 5 | 018、019、047、058、079 的既有顺序为假、真。 |
| 追加两条均假 | 7 | 当前两条均被画面反驳。 |
| 追加证据不足 | 21 | 至少一条追加无法确认。 |

与 A 的既有判定相比，19 组有标签或候选处置差异。例如，043 的扶梯运行方向难由静帧确认，054 的第三只赛狗背号被遮挡，062 的石头结构更像砌石墙。034 的橙白配色属于摩托车，098 中跳起的是狗，这两条同义候选应修订。 [043](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html#task-043) · [054](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html#task-054) · [062](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html#task-062) · [034](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html#task-034) · [098](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/index.html#task-098)

## 合并与确认

新版工作稿共 100 组。既有 25 组 B 真人独立看图记录完整保留，其余 75 组附助手逐项证据。合并冲突为 0，草稿结构和源图字节校验通过。逐项记录 SHA-256 为 5b6ee0879c28cd621777207032a5d589f0b3abc6dabf0388ea558aa49b202f7d，新版工作稿 SHA-256 为 ed69d7af15103aa0c0b036b45063b5df58198ef038bd3d469c1691c4c6d9003b。 [新版工作稿](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/merged/samples.work.jsonl) · [核对回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/receipt.json) · [合并回执](../../artifacts/c-v2/released-pilot-20261201-v1/formal-test-b-remaining75-assistant-20261201-v1/merged/merge.json)

原分工中这 75 组由 B、C、D 各负责初标 25 组。B 如亲自逐项核对，可提交对这批底稿的确认意见。正式独立复核须与实际初标人不同，B 此前亲自初标的组需要另一位真人担任独立复核人。结构化解析、正式初复核字段和分歧处置仍待完成，A-V2-05 保持 WAITING_HUMAN。 [既有 B 入库记录](research-v2-test-b-independent-intake-20261201.md) · [续接核验](research-v2-test-ab-continuation-20261201.md)
