# 人工审核提交说明（第一轮·成员 C 人工初标）

- 实际姓名：宋福岩
- 分工标签（A/B/C/D）：C
- 实际日期：2026-11-30
- 阶段（初标/独立复核/裁决）：人工初标
- 输入基线文件名及从何处取得：来自 `fgir-human-operation-20261030-v1.zip`（SHA-256 `2d790753c84a81be5b40578c56505ebf110f8612fa4353114182d3233438f031`，与本地 `artifacts/c-v2/followup-20261104-v1/human-operation-package/` 完全一致）内的：
  - `baseline/val.samples.work.jsonl`（SHA-256 `6652e8beaecd83d19cff125f2b966f2f2c59e77620e070800d3ad2b9eea16631`，33 行）
  - `baseline/train.samples.work.jsonl`（SHA-256 `4e06e7c046252dd5c605194f1c15fad470bc46758ac4688556f277a564e56603`，106 行）
- val输出JSONL路径：`docs/reports/c-v2-round1-initial-20261130/initial_C_宋福岩_val_20261130_r01.jsonl`（导出全量 33 行，仅修改 C 负责的 8 组，其余 25 组原样保留；SHA-256 `e26b2e51a836cf0ea79ac2854e2f439a726d90e88f955d7b7f1d100941e550e8`；已通过 `fgir validate-semantics --purpose draft` 校验，见同目录 `validation-summary.json`）
- train输出JSONL路径：`docs/reports/c-v2-round1-initial-20261130/initial_C_宋福岩_train_20261130_r01.jsonl`（导出全量 106 行，仅修改 C 负责的 26 组，其余 80 组原样保留；SHA-256 `b11db96b00fc65951a75c8c5e4bcf145da2b49dac6633387da709bf2de6afed2`；已通过 `fgir validate-semantics --purpose draft` 校验，见同目录 `validation-summary.json`）
- 实际已审核sample ID：合计 **34 组**（`val` 8 组 / 23 变体 / 2 组件 + `train` 26 组 / 83 变体 / 10 组件），具体如下：
  - **val（8/8 已完成）**：
    1. `V02` `semantic:3541483943_9776baee7c#0`
    2. `V06` `semantic:3386953179_84c2d7922f#3`
    3. `V10` `semantic:2123932281_1a4fd38455#0`
    4. `V14` `semantic:2192333873_2a0cbe849d#2`
    5. `V18` `semantic:3549140234_e99b07c739#1`
    6. `V22` `semantic:2266144051_614b2d62b0#0`
    7. `V26` `semantic:1056249424_ef2a2e041c#3`
    8. `SV02` `semantic:3532098999_4e07a0a17e#0`
  - **train（26/26 已完成）**：
    1. `T002` `semantic:3487419819_e3f89444ce#0`
    2. `T006` `semantic:3484842724_ef1124c87a#4`
    3. `T010` `semantic:1287064529_aa4e4f3c31#0`
    4. `T014` `semantic:859620561_de417cac1e#0`
    5. `T018` `semantic:3463922449_f6040a2931#4`
    6. `T022` `semantic:2769605231_dae8b30201#4`
    7. `T026` `semantic:3638577494_fe55f7b4cb#0`
    8. `T030` `semantic:2088120475_d6318364f5#4`
    9. `T034` `semantic:2650568697_ffb79bf2ea#1`
    10. `T038` `semantic:2456907314_49bc4591c4#4`
    11. `T042` `semantic:3150252702_828a570d46#2`
    12. `T046` `semantic:3516299821_8f0375d221#0`
    13. `T050` `semantic:2623247254_3bfc795121#4`
    14. `T054` `semantic:340425915_490293058f#2`
    15. `T058` `semantic:2751466788_4fab701cc3#3`
    16. `T062` `semantic:1527297882_dededc7891#3`
    17. `T066` `semantic:374176648_ba4b88c221#3`
    18. `T070` `semantic:3335370208_460fc19bfa#3`
    19. `T074` `semantic:2453318633_550228acd4#0`
    20. `T078` `semantic:101654506_8eb26cfb60#2`
    21. `T082` `semantic:501684722_0f20c4e704#2`
    22. `T086` `semantic:2419591925_1038c6c570#1`
    23. `T090` `semantic:2144049642_070cf541b4#1`
    24. `T094` `semantic:1406010299_5755339f08#3`
    25. `T098` `semantic:3649387275_75295baa28#0`
    26. `ST02` `semantic:1799188614_b5189728ba#3`
- 尚未审核sample ID：无（第一轮 C 分配的 val 8 组与 train 26 组已全部完成；第二轮独立复核 D 的 33 组待第一轮统一基线合并后进行）。

## 待修正 / 排除 / 争议

按一项一行填写：sample ID｜变体/组件/解析ID｜原文片段｜问题｜自己的可见图像依据｜建议修改或排除｜是否尚待别人确认。

### val 划分
- `semantic:2123932281_1a4fd38455#0`（V10）｜原句｜`wearing a halter top`｜原句服饰细节正面难以完全确证，判 `uncertain`｜正面可见胸前斜向绕颈细带，但看不到后颈系带结构｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:2123932281_1a4fd38455#0`（V10）｜`v-direction`、`u-direction`｜`Cake at a table eats a girl wearing a halter top.`｜无生命体“蛋糕吃女孩”语义荒谬、自然性 `unacceptable`，且 `u-direction` 覆盖整句｜画面为小女孩坐桌前端蛋糕盘吃蛋糕，非蛋糕吃人｜建议排除或降级，不宜作高质量细粒度方向负例｜是（待 D 复核与团队决策）
- `semantic:2123932281_1a4fd38455#0`（V10）｜`v-paraphrase`｜`A girl eating cake at a table.`｜删除了原句服装条件 `wearing a halter top`，不构成严格同义改写｜画面支持女孩在桌前吃蛋糕，但漏掉了原句服饰限定｜建议重写或排除｜是（待 D 复核）
- `semantic:2192333873_2a0cbe849d#2`（V14）｜原句｜`A snowboarder crashes into another .`｜原句器物类型与相撞关系均看不清，判 `uncertain`｜前排绿衣小孩扑倒扬雪、后排黑红衣小孩在其后上方，红色器物难辨单板或雪橇，看不出是否相撞｜待复核确认是否整组排除｜是（待 D 复核）
- `semantic:2192333873_2a0cbe849d#2`（V14）｜`v-paraphrase`｜`Another snowboarder falls off his board.`｜将“相撞”篡改为“从板上摔下”，非同义改写｜画面同样无法确认单板与坠板过程｜建议排除或重写｜是（待 D 复核）
- `semantic:3549140234_e99b07c739#1`（V18）｜`v-add-true`、`v-add-false`｜`... along a low rail There is one person ...` / `... There are two people ...`｜原句末尾缺句号导致与追加句连写（`rail There`），自然性判 `unacceptable`｜画面明确仅 1 人，视觉真假清晰，仅拼接标点有误｜建议补标点重生成或记录自然性缺陷｜是（待整理处理）
- `semantic:2266144051_614b2d62b0#0`（V22）｜原句｜`all black gear` / `buildings ... nearby`｜原句中 `all black` 与 `nearby` 存视觉模糊，判 `uncertain`（解析已正确将 `no leaves` 留作否定属性，无虚构树叶）｜骑行者袖子有明显白色条纹，背景建筑虚化严重难判断距离｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:1056249424_ef2a2e041c#3`（V26）｜原句及整组｜`Two children play with a balloon in mud on a sunny day .`｜原句与图片事实冲突（按规则选 `uncertain` 并建议整组排除）｜晴天两孩在积水硬化路面上奔跑，远处地上的橙色大球更像皮球而非气球且两人未在玩它，也非泥地｜建议整组排除｜是（待 D 复核与团队决策）
- `semantic:1056249424_ef2a2e041c#3`（V26）｜`v-paraphrase`｜`Children are playing with a balloon in mud on a sunny day.`｜除事实冲突外还删去了数量词 `Two`，非严格同义｜同上｜随整组排除｜是（待 D 复核）
- `semantic:3532098999_4e07a0a17e#0`（SV02）｜`u-direction`｜`A little dog chases a Chihuahua .`｜组件覆盖整句（关联的 `v-direction` 方向反转本身有效且自然）｜后排白色小狗在草坪上追逐前排吉娃娃｜提示组件为整句级，关联方向编辑有效｜是（待团队决策覆盖口径）

### train 划分
- `semantic:3487419819_e3f89444ce#0`（T002）｜`v-paraphrase`｜`A dolphin is swimming above water.`｜新增原句没有的动作 `swimming` 且语义别扭、自然性 `unacceptable`｜海豚仅头部和上半身探出水面，静态图无法确证“在水面上方游泳”｜建议排除或重写｜是（待 D 复核）
- `semantic:3487419819_e3f89444ce#0`（T002）｜`v-add-true`、`v-add-false`｜`... above water There is one person ...` / `... There are two people ...`｜画面 0 人导致 `v-add-true` 本身被反驳（真假追加对无效），且缺句号致 `water There` 连写不自然｜画面中没有任何人｜建议排除该追加对｜是（待整理处理）
- `semantic:1287064529_aa4e4f3c31#0`（T010）｜`v-binding`、`u-binding`｜`A tan and black dog in the snow` / `black and tan` ↔ `tan and black`｜仅同一只狗的两个并列颜色词换序，语义等价，不构成有效属性绑定负例｜雪地中一只黑黄褐色相间的狗，两种词序均被图片支持｜建议排除或重写｜是（待 D 复核）
- `semantic:1287064529_aa4e4f3c31#0`（T010）｜`v-paraphrase`｜`A tan dog is in the snow.`｜删去了原句 `black` 颜色条件，非严格同义改写｜狗毛明显同时含黑色与黄褐色｜建议排除或重写｜是（待 D 复核）
- `semantic:1287064529_aa4e4f3c31#0`（T010）｜`v-add-true`、`v-add-false`｜`... in the snow There is one person ...` / `... two people ...`｜画面 0 人导致 `v-add-true` 被反驳（追加对无效），且缺句号致 `snow There` 连写不自然｜画面中没有任何人｜建议排除该追加对｜是（待整理处理）
- `semantic:3463922449_f6040a2931#4`（T018）｜`v-paraphrase`｜`The blue and yellow tube is being chased by a brown dog.`｜将“跑向”篡改为“被追逐”，被图片反驳且非同义｜压着沙袋的静止蓝黄隧道不会被狗追逐｜建议排除或重写｜是（待 D 复核）
- `semantic:3463922449_f6040a2931#4`（T018）｜`u-binding`｜`brown dog is running towards a blue and yellow`｜组件末尾截断缺少中心名词 `tube`｜对应有效的颜色绑定反转编辑，仅短语跨度截断｜建议修正跨度补全 `tube`｜是（待整理修改并二次确认）
- `semantic:3463922449_f6040a2931#4`（T018）｜`v-add-true`、`v-add-false`｜`... It is daytime.` / `... It is nighttime.`｜室内人工照明场馆无法判断昼夜，双判 `uncertain`｜画面为封闭室内赛场，无天空或室外光线线索｜建议排除该昼夜追加对｜是（待 D 复核）
- `semantic:3638577494_fe55f7b4cb#0`（T026）｜`v-paraphrase`｜`A brown dog stands on a bank, looking at another dog inside a pond.`｜将池塘狗的 `brown` 属性错误转移到岸边狗身上，且遗漏 `pet` 与池塘狗颜色，非同义且被图片反驳｜岸边狗为浅米白色，池塘里的狗才是棕色｜建议排除或重写｜是（待 D 复核）
- `semantic:2088120475_d6318364f5#4`（T030）｜原句｜`Two couples pose with a snowman .`｜社会关系 `couples` 无法看图核验（且中间为雪人玩偶服），判 `uncertain`｜四名年轻人站在毛绒雪人人偶两侧合影，无法证实是否为两对情侣｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:2088120475_d6318364f5#4`（T030）｜`v-paraphrase`｜`Couples are posing with a snowman.`｜遗漏数量词 `Two`，非严格同义改写｜同上｜建议修正或排除｜是（待 D 复核）
- `semantic:2650568697_ffb79bf2ea#1`（T034）｜原句｜`Two men are sitting on steps in front of a city building .`｜镜头未拍到台阶背后建筑，无法证实 `in front of a city building`，判 `uncertain`｜两名男子坐于户外台阶旁水景石沿，镜头朝向城市马路与车辆，未见对应大楼｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:3150252702_828a570d46#2`（T042）｜`v-direction`、`u-direction`｜`Through the air after leaving a large snow ramp flies a snowboarder.`｜仅为状语前置倒装句，未反转动作或方向语义，仍被图片支持；`u-direction` 覆盖整句｜画面仍为单板滑雪者离开雪坡跳台腾空飞行｜建议排除或重写｜是（待 D 复核）
- `semantic:3150252702_828a570d46#2`（T042）｜`v-paraphrase`｜`The snowboarder lands on the other side of the ramp after flying through the air.`｜将腾空状态篡改为已着陆，被图片反驳且非同义｜滑雪者仍在高空腾飞，未着陆｜建议排除或重写｜是（待 D 复核）
- `semantic:3150252702_828a570d46#2`（T042）｜`v-add-true`、`v-add-false`｜`... The sky is blue.` / `... The sky is green.`｜无可见天空（偏蓝背景为阴影雪山坡面），双判 `uncertain`｜背景可见山坡上的木屋、树林与雪道，全程无天空｜建议排除该天空颜色追加对｜是（待 D 复核）
- `semantic:3516299821_8f0375d221#0`（T046）｜`v-paraphrase`｜`The baseball player swings at the ball.`｜将 `hitting`（击中）弱化为 `swings at`（挥棒），非严格同义改写｜画面支持击球手朝球挥棒（注：黄球偏垒球特征，球棒与球略有间距，本人按日常击打场景判原句支持，复核可再核）｜建议重写或排除｜是（待 D 复核）
- `semantic:3516299821_8f0375d221#0`（T046）｜`v-add-true`、`v-add-false`｜`... hitting the ball The photo ...`｜原句末尾缺句号导致连写不自然（`ball The`），自然性判 `unacceptable`｜背景露天红土球场与树林支持 `outdoors`、反驳 `indoors`｜建议补标点或标注自然性缺陷｜是（待整理处理）
- `semantic:2623247254_3bfc795121#4`（T050）｜`v-add-true`、`v-add-false`｜`... The photo was taken outdoors.` / `... indoors.`｜真假追加极性颠倒：`v-add-true(outdoors)` 被反驳、`v-add-false(indoors)` 被支持｜封闭砖墙、墙面照片装饰与室内灯光明确为室内拍摄｜建议互换角色或修正｜是（待整理处理）
- `semantic:340425915_490293058f#2`（T054）｜`v-binding`、`u-binding`｜`with an black vest on` / `black dog lies in the snow with an orange`｜`v-binding` 含冠词语法错误 `an black`（自然性 `unacceptable`）；`u-binding` 末尾截断缺少名词 `vest`｜黑棕狗穿亮橙背心躺雪地，颜色绑定本身被反驳，但语法与跨度有误｜建议修正冠词为 `a black` 并补全组件跨度 `vest`｜是（待整理修改并二次确认）
- `semantic:340425915_490293058f#2`（T054）｜`v-direction`、`u-direction`｜`In the snow with an orange vest on lies a brown and black dog.`｜仅为状语前置倒装，未翻转方向语义，仍被图片支持；`u-direction` 覆盖整句｜画面仍为黑棕狗穿橙背心躺雪地｜建议排除或重写｜是（待 D 复核）
- `semantic:2751466788_4fab701cc3#3`（T058）｜`v-paraphrase`｜`People are standing on the street in the middle of a city surrounded by tall buildings.`｜新增复数动作 `standing` 并将“街道中央”篡改为“城市正中心”，非严格同义改写且判 `uncertain`｜马路上仅警察一人明确站立，其余人步行或骑行，且无法仅凭街景确证处于城市地理中心｜建议排除或重写｜是（待 D 复核）
- `semantic:1527297882_dededc7891#3`（T062）｜解析 `e3`（重点问题）｜`Jack Sparrow`｜`e3(Jack Sparrow)` 仅为扮装比较参照对象（`like`），不是画面中多出来的第二个人｜放大原图可见单一年轻男子扮成杰克船长且虹膜明确为棕色｜建议在解析中显式标记 `e3` 为比较参照而非实景人物｜是（待整理修改并二次确认）
- `semantic:1527297882_dededc7891#3`（T062）｜`v-binding`、`u-binding`｜`A brown man with young eyes` / `young man with brown`｜跨类互换年龄与瞳色造成 `young eyes` 表达不自然（`unacceptable`）；`u-binding` 末尾截断缺少名词 `eyes`｜人物肤色偏浅并非 `brown man`，且 `young eyes` 搭配怪异｜建议排除或重写｜是（待 D 复核）
- `semantic:1527297882_dededc7891#3`（T062）｜`v-paraphrase`｜`A young man dressed up like Jack Sparrow is seen.`｜遗漏 `with brown eyes` 属性，非严格同义改写｜画面支持该简化句，但缺失瞳色条件｜建议重写或排除｜是（待 D 复核）
- `semantic:1527297882_dededc7891#3`（T062）｜`v-add-true`、`v-add-false`｜`... outdoors.` / `... indoors.`｜闪光灯近拍粗糙砖墙背景无法区分室内外，双判 `uncertain`｜无天空、天花板、门窗或家具线索｜建议排除该室内外追加对｜是（待 D 复核）
- `semantic:3335370208_460fc19bfa#3`（T070）｜解析 `e3`（重点问题）｜`one`｜`e3(one)` 并非第三个人，而是 `e1(Two men)` 的子集成员指代｜共乘边三轮越野摩托的两名男子中，左侧男子滑落探入泥水坑｜建议在解析中显式关联 `e3` 属于 `e1`｜是（待整理修改并二次确认）
- `semantic:3335370208_460fc19bfa#3`（T070）｜`v-paraphrase`｜`One of two men falls off a dirt bike into a muddy puddle.`｜遗漏“两人共同骑行”前提，非严格信息等价改写｜画面显示两人共乘一辆越野摩托｜建议重写或排除｜是（待 D 复核）
- `semantic:2453318633_550228acd4#0`（T074）｜`v-binding`、`u-binding`｜`brown and black` ↔ `black and brown`｜仅同一只狗的并列颜色词换序，语义等价，不构成有效属性绑定负例｜黑棕色德牧跃过火圈，两种词序均被图片支持｜建议排除或重写｜是（待 D 复核）
- `semantic:2453318633_550228acd4#0`（T074）｜`v-add-true`、`v-add-false`｜`... The sky is blue.` / `... The sky is green.`｜顶部天空区域严重过曝发白且被浓烟遮挡，双判 `uncertain`｜无法可靠辨别天空颜色｜建议排除该天空颜色追加对｜是（待 D 复核）
- `semantic:501684722_0f20c4e704#2`（T082）｜解析 `e2/e3/e4`（重点问题）｜`one` / `other` / `third`｜`e2/e3/e4` 均为 `e1(three girls)` 的子集成员指代，并非额外人物｜共三名女孩：`e2` 左侧亲吻者、`e3` 中间被亲吻大笑者、`e4` 右侧后仰者｜建议在解析中显式标注成员指代｜是（待整理修改并二次确认）
- `semantic:501684722_0f20c4e704#2`（T082）｜`v-paraphrase`｜`Three well-dressed girls are kissing each other, with a third leaning back.`｜把单向亲吻错改为“三个女孩互相亲吻”且人数指代自相矛盾，被图片反驳且非同义｜仅左侧女孩单方面亲吻中间女孩脸颊，右侧女孩仰倒未参与亲吻｜建议排除或重写｜是（待 D 复核）
- `semantic:2419591925_1038c6c570#1`（T086）｜原句及追加对｜`A child standing on a heavy chain fence at a dock .`｜画面无水体、船只或码头特征，无法证实 `at a dock`，判 `uncertain`；且俯拍无天空，天空追加对双 `uncertain`｜男童踩在铁链围栏上，下方仅见木板道、枯草与沙地｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:2144049642_070cf541b4#1`（T090）｜原句｜`A little girl is carefully coloring in the pictures of a coloring book .`｜女孩手握黑色画笔且笔尖被画面底边裁切，不确定是在勾画轮廓还是涂色，且 `carefully` 较主观，判 `uncertain`｜小女孩低头看涂色本，旁有一桶彩笔，但手中为黑笔且未见落笔处｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:2144049642_070cf541b4#1`（T090）｜`v-paraphrase`｜`The little girl is coloring pictures from a coloring book.`｜遗漏 `carefully` 且将 `coloring in the pictures of` 改为 `pictures from`，非严格同义改写｜同上｜建议修正或排除｜是（待 D 复核）
- `semantic:1406010299_5755339f08#3`（T094）｜`v-direction`、`u-direction`｜`An eye patch and a bright colored bandanna wears a young kid.`｜无生命配件穿戴小孩语义荒谬，且并列复数主语接单数动词 `wears` 主谓不一致（自然性 `unacceptable`）；`u-direction` 覆盖整句｜小男孩戴着眼罩和鲜艳头巾，非配件穿戴人｜建议排除或重写｜是（待 D 复核）
- `semantic:3649387275_75295baa28#0`（T098）｜原句与解析（重点问题）｜`A white and brown dog appears to be walking on the water .`｜脚下实为退潮带波纹反光的湿沙滩，无水上行走视觉效果，判 `uncertain`；解析须保留 `appears to be` 不可字面断言水上行走｜白棕狗行走在带波纹反光的湿沙滩上｜待复核确认保留或排除｜是（待 D 复核）
- `semantic:3649387275_75295baa28#0`（T098）｜`v-binding`、`u-binding`｜`white and brown` ↔ `brown and white`｜仅同实体并列颜色换序，语义等价，不构成有效属性绑定负例｜同一只白棕狗｜建议排除或重写｜是（待 D 复核）
- `semantic:3649387275_75295baa28#0`（T098）｜`v-paraphrase`｜`A brown and white dog is walking on the water.`｜删去不确定限定词 `appears to be`，直接断言“在水上行走”，违背重点要求且被图片反驳｜狗实际走在湿沙滩上，并非真在水面上行走｜建议排除或重写｜是（待 D 复核）
- `semantic:3649387275_75295baa28#0`（T098）｜`v-add-true`、`v-add-false`｜`... There is one person ...` / `... two people ...`｜画面 0 人导致 `v-add-true` 被反驳，真假追加对无效｜画面中没有任何人｜建议排除该追加对｜是（待整理处理）
- `semantic:1799188614_b5189728ba#3`（ST02）｜`u-direction`｜`A young boy chasing a gull on the beach`｜组件覆盖整句（关联的 `v-direction` 方向反转本身有效且自然）｜海滩上小男孩跑向正在走开的海鸥，非海鸥追男孩｜提示组件为整句级，关联方向编辑有效｜是（待团队决策覆盖口径）

---

我确认上述已审项由本人实际看图完成；未审或不能判断内容已经列出。确认姓名与日期：待本人核对后填写（两份 JSONL 内全部 34 组记录已由宋福岩本人于 2026-11-30 实际看图录入并导出）。
