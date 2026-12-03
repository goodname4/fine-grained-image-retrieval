"""Build a member-facing manual and actual offline tasks without changing labels."""
import argparse
from collections import Counter
import csv
import hashlib
import html
import io
import json
from pathlib import Path
import re
import shutil
import zipfile


QUESTIONS_ZH = {
    "V00": "核对on the street修饰狗还是同时修饰购物车与狗；不要只凭词序确定归属。",
    "V04": "确认两个人是否都穿殖民时期风格服装。",
    "V06": "wearing red表示衣着颜色属性，不要额外虚构一个名为red的对象。",
    "V11": "第二次提到的人群指回前面的人群；原句没有给出准确人数。",
    "V14": "another指另一位单板滑雪者，须结合图片确认对应人物。",
    "V22": "no leaves是否定条件，不能把它解析成肯定存在的树叶对象。",
    "V24": "确认阳光反射与走绳情境；attempting只能表示尝试，不能断言成功。",
    "T006": "softball在此是活动名称，不能据此添加图片中可见的球。",
    "T021": "fence-of-bull可能表示围栏/围场关系，并非所有权；确认关系范围。",
    "T033": "两个his分别指谁？原句似乎指狗的嘴，须核对男孩、狗与嘴的关系。",
    "T060": "保留原句不自然的cooking on dish措辞；不要静默改写，也不能从外貌推断族裔。",
    "T061": "holding cups是否同时适用于两名男子？检查两人的手和杯子。",
    "T062": "Jack Sparrow是比较/装扮参照，不是图片中多出来的人；眼睛颜色仍须核实。",
    "T063": "high可能修饰跳跃动作，保留句子范围的修饰待确认，不强行归给某个人。",
    "T067": "making faces是做鬼脸的习语，不能据此另建一个独立的脸对象。",
    "T070": "one是前述两名男子之一；须人工解释具体指代。",
    "T080": "核对谁在游泳、underwater修饰什么；原句存在归属歧义。",
    "T081": "第二个black同时修饰裤子和衬衫；核对两件衣物是否都为黑色。",
    "T082": "one/other/third指人群中的不同成员；结合图片厘清亲吻、倾身的角色。",
    "T085": "boy/girl对应关系只有文字草稿；不能凭外套颜色断言角色身份，保留不确定性。",
    "T087": "原句两处table可能指同一张桌子；文本提及跨度仍分开，核对共指。",
    "T088": "pirate是装扮比较，不是图片中的第二个人。",
    "T089": "to catch表达接球意图，不证明已经接住或持有。",
    "T092": "to hit表达击打意图，不证明已经接触目标。",
    "T096": "颜色并列本身不构成独立的属性绑定对照。",
    "T097": "保留原句seating措辞，不要静默改写源句。",
    "T098": "保留appears to be walking的不确定措辞，不能断言真的在水面行走。",
    "SV02": "品种与身份对应仍无法可靠确认；解析仅是文本草稿。",
    "ST00": "具体犬种没有独立确认，须核对并可保留原句不确定。",
    "ST01": "两个角色没有可区分的身份描述，交换后可能仍是等价描述，不能强造方向负例。",
    "ST05": "两个角色没有可区分的身份描述，交换后可能仍是等价描述，不能强造方向负例。",
}

STYLE = """body{max-width:1120px;margin:32px auto;padding:0 22px;color:#203247;
font:16px/1.75 system-ui,'Microsoft YaHei',sans-serif}h1,h2,h3{line-height:1.4}
h1{font-size:30px}h2{margin-top:36px;border-bottom:2px solid #cbdadf;padding-bottom:8px}
a{color:#087985}table{border-collapse:collapse;width:100%;margin:18px 0;font-size:14px}
td,th{border:1px solid #ced8df;padding:9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}
th{background:#eef4f5}code,pre{background:#eff3f5;overflow-wrap:anywhere;white-space:pre-wrap}
article{border:1px solid #cbdadf;border-radius:10px;padding:20px;margin:22px 0;break-inside:avoid}
img{max-width:100%;max-height:440px;object-fit:contain}small{color:#536779}
.notice{padding:16px;background:#fff3d9;border-left:5px solid #c78a28}.nav{display:flex;gap:20px;flex-wrap:wrap}
@media print{body{max-width:none;margin:0}a{color:inherit}article{break-inside:auto}}
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def page(title, body):
    return ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{STYLE}</style></head><body>{body}</body></html>')


def inline(value):
    value = html.escape(value)
    value = re.sub(r"`([^`]+)`", r"<code>\1</code>", value)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", value)


def manual_html(value):
    result, in_table = [], False
    for line in value.splitlines():
        if line.startswith("| "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r"[-: ]+", c) for c in cells):
                continue
            if not in_table:
                result.append("<table>")
                tag = "th"
                in_table = True
            else:
                tag = "td"
            result.append("<tr>"+"".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells)+"</tr>")
            continue
        if in_table:
            result.append("</table>")
            in_table = False
        heading = re.match(r"^(#{1,3}) (.*)$", line)
        if heading:
            level = len(heading[1])
            result.append(f"<h{level}>{inline(heading[2])}</h{level}>")
        elif line.strip():
            result.append(f"<p>{inline(line)}</p>")
    if in_table:
        result.append("</table>")
    return "\n".join(result)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def task(row, split, role):
    revision = row["assistant_parsing_revision"]
    key = revision["plan_key"]
    return {"阶段": role, "划分": split, "任务号": key, "sample_id": row["sample_id"],
            "初标分工": row["assigned_to"], "复核分工": row["independent_reviewer"],
            "原句": row["text"], "现有原句判断_非人工": row["source_visual_label"],
            "变体数": len(row["variants"]), "组件数": len(row["units"]),
            "中文重点问题": QUESTIONS_ZH.get(key, "常规全项核验"), "本人进度_自行填写": ""}


def task_card(row, split, image):
    esc = html.escape
    key = row["assistant_parsing_revision"]["plan_key"]
    body = (f'<article id="{esc(key)}"><h3>{esc(key)} · {esc(row["sample_id"])}</h3>'
            f'<p>{split} · 初标{row["assigned_to"]} / 复核{row["independent_reviewer"]} · '
            f'现有原句判断：{esc(row["source_visual_label"])}（assistant，待人审）</p>'
            f'<img loading="lazy" src="{esc(image)}" alt="{esc(key)}真实源图">'
            f'<p><strong>英文原句：</strong>{esc(row["text"])}</p>')
    if key in QUESTIONS_ZH:
        body += f'<p class="notice">重点：{esc(QUESTIONS_ZH[key])}</p>'
    body += '<p><strong>文本解析草稿：</strong></p><ul>'
    for entity in row["entities"]:
        attrs = "；".join(a["name"]+"="+a["value"] for a in entity["attributes"])
        body += f'<li>{esc(entity["id"])} · {esc(entity["head"])} · {esc(attrs)}</li>'
    for rel in row["relations"]:
        body += f'<li>{esc(rel["id"])} · {esc(rel["subject"])} → {esc(rel["predicate"])} → {esc(rel["object"])}</li>'
    body += '</ul><table><tr><th>变体ID / 类型</th><th>实际需核验文本</th><th>关联与检查</th></tr>'
    for variant in row["variants"]:
        detail = f'现象：{variant["phenomenon"]}；目标：{variant["target_unit_id"]}'
        if variant.get("control_pair_id"):
            detail += '；追加配对：'+variant["control_pair_id"]
        body += (f'<tr><td>{esc(variant["id"])}<br>{esc(variant["type"])}</td>'
                 f'<td>{esc(variant["text"])}</td><td>{esc(detail)}；逐项选视觉判断和自然性</td></tr>')
    body += '</table>'
    if row["units"]:
        body += '<p><strong>实际需核验组件：</strong></p><ul>'
        for unit in row["units"]:
            body += (f'<li>{esc(unit["id"])}（关联{esc(unit["variant_id"])}）：'
                     f'{esc(unit["text"])} → {esc(unit["foil"])}</li>')
        body += '</ul>'
    return body + (f'<p><a href="../review/{split}/board.html">打开{split}审核页</a>，'
                   f'按上方初标分工筛选，核对sample ID后填写。此任务册只供阅读，不保存判断。</p></article>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--archive", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output, archive = root / args.output, root / args.archive
    checksum = archive.with_suffix(archive.suffix + ".sha256")
    if output.exists() or archive.exists() or checksum.exists():
        raise ValueError("目标已存在；请使用全新版本目录和ZIP路径")
    inbox = root / "artifacts/human-review-ready-20261030-v2"
    source_paths = {s: root / f"data/semantic/{s}-human-ready-v1/samples.work.jsonl" for s in ("val", "train")}
    rows = {s: read_rows(p) for s, p in source_paths.items()}
    bindings = {str(p.relative_to(root)).replace("\\", "/"): sha(p) for p in source_paths.values()}
    manual = root / "docs/human-operation-manual-v2.md"
    bindings[manual.relative_to(root).as_posix()] = sha(manual)
    bindings[Path(__file__).resolve().relative_to(root).as_posix()] = sha(Path(__file__))
    assert len(rows["val"]) == 33 and len(rows["train"]) == 106
    assert sum(len(r["variants"]) for rs in rows.values() for r in rs) == 436
    assert sum(len(r["units"]) for rs in rows.values() for r in rs) == 52
    assert {r["assistant_parsing_revision"]["plan_key"] for rs in rows.values() for r in rs
            if r["assistant_parsing_revision"]["questions_for_human"]} == set(QUESTIONS_ZH)
    for rs in rows.values():
        for row in rs:
            assert (row["assigned_to"], row["independent_reviewer"]) in (("A", "B"), ("B", "A"), ("C", "D"), ("D", "C"))
            assert all(item["review"].get("annotator_kind") == "assistant" for item in [row, *row["variants"], *row["units"]])
    output.mkdir(parents=True)
    for name in ("tasks", "members", "forms", "baseline"):
        (output / name).mkdir()
    # Exact copies of existing pages, records and actual images; no human labels are written.
    for split in rows:
        shutil.copytree(inbox / split, output / "review" / split)
        shutil.copy2(source_paths[split], output / "baseline" / f"{split}.samples.work.jsonl")
    shutil.copy2(manual, output / "MANUAL.md")
    (output / "manual.html").write_text(page("全员人工操作手册", '<a href="index.html">返回入口</a>'+manual_html(manual.read_text(encoding="utf-8"))), encoding="utf-8")

    all_tasks, images = [], {}
    for split, rs in rows.items():
        board = (output / "review" / split / "board.html").read_text(encoding="utf-8")
        entries = json.loads(board.split("const entries=", 1)[1].split(";\nlet visible=", 1)[0])
        assert [e["record"] for e in entries] == rs
        for entry in entries:
            image_path = output / "review" / split / entry["image"]
            assert sha(image_path) == entry["image_sha256"] == entry["record"]["review"]["image_sha256"]
            images[entry["record"]["sample_id"]] = "../review/"+split+"/"+entry["image"]
        all_tasks.extend(task(r, split, "初标") for r in rs)
    write_csv(output / "tasks/all-initial-tasks.csv", all_tasks)
    question_tasks = [t for t in all_tasks if t["任务号"] in QUESTIONS_ZH]
    write_csv(output / "tasks/questions.csv", question_tasks)
    write_csv(output / "tasks/source-uncertain.csv", [t for t in all_tasks if t["现有原句判断_非人工"] == "uncertain"])
    workload = {}
    for member in "ABCD":
        body = (f'<p><a href="../index.html">返回入口</a> · <a href="../manual.html">操作手册</a> · '
                f'<a href="../tasks/{member}.csv">本人任务CSV</a></p><h1>成员{member} · 实际任务册</h1>'
                '<p class="notice">先读手册。此册展示全部实际图片、原句、变体、组件和重点问题；'
                '判断必须在审核页面填写并导出JSONL。当前所有内容仍待真人确认。</p>')
        member_tasks, counts = [], {}
        for stage, field in (("初标", "assigned_to"), ("独立复核", "independent_reviewer")):
            for split, rs in rows.items():
                selected = [r for r in rs if r[field] == member]
                counts[stage+"_"+split] = len(selected)
                owner = selected[0]["assigned_to"]
                body += (f'<h2>{stage} · {split} · {len(selected)}组</h2>'
                         f'<p>页面成员选择 <strong>{owner}</strong>；阶段选择<strong>{"人工初标" if stage == "初标" else stage}</strong>。'
                         + ('复核必须先导入agent给的统一初标基线。' if stage != "初标" else '') + '</p>')
                body += '<p>'+" · ".join(f'<a href="#{"r-" if stage != "初标" else ""}{r["assistant_parsing_revision"]["plan_key"]}">{r["assistant_parsing_revision"]["plan_key"]}</a>' for r in selected)+'</p>'
                for row in selected:
                    member_tasks.append(task(row, split, stage))
                    card = task_card(row, split, images[row["sample_id"]])
                    if stage != "初标":
                        card = card.replace('<article id="', '<article id="r-', 1)
                    body += card
        workload[member] = counts
        write_csv(output / "tasks" / f"{member}.csv", member_tasks)
        (output / "members" / f"{member}.html").write_text(page(f"成员{member}任务册", body), encoding="utf-8")

    forms = {
        "member-mapping.md": """# 真实成员对应表（负责人填写）

本表为空白模板，不代表已经有人审核。四个标签应对应不同真人。

| 分工 | 真实姓名 | 填写日期 |
| --- | --- | --- |
| A | 待填写 | 待填写 |
| B | 待填写 | 待填写 |
| C | 待填写 | 待填写 |
| D | 待填写 | 待填写 |

第一轮各自初标 → agent合并统一基线 → 第二轮A/B、C/D交叉复核 → agent合并 → 第三人裁决 → 覆盖决策。
""",
        "submission-template.md": """# 人工审核提交说明（每人每轮复制一份）

- 实际姓名：待填写
- 分工标签（A/B/C/D）：待填写
- 实际日期：待填写
- 阶段（初标/独立复核/裁决）：待填写
- 输入基线文件名及从何处取得：待填写
- val输出JSONL路径：待填写（未操作则明确写未完成）
- train输出JSONL路径：待填写（未操作则明确写未完成）
- 实际已审核sample ID：待填写，不得将导出总行数当作本人审核数
- 尚未审核sample ID：待填写

## 待修正 / 排除 / 争议

按一项一行填写：sample ID｜变体/组件/解析ID｜原文片段｜问题｜自己的可见图像依据｜建议修改或排除｜是否尚待别人确认。

待填写；确实没有时本人写“无”。请特别列出解析/属性归属分歧、整组排除、单边追加对、尚未记录到网页的修改。

我确认上述已审项由本人实际看图完成；未审或不能判断内容已经列出。确认姓名与日期：待本人填写。
""",
        "research-decisions.md": """# 最终人工研究决策（审核后由真实负责人及讨论成员填写）

当前是空白表，不是覆盖验收，也不是冻结许可。计数由agent依据真实审核生成后请真人核实。

- 真实负责人 / 参加讨论成员 / 实际日期：待填写
- 依据的最终审核版本文件名：待填写
- 原30组val逐组保留 / 排除 / 待定及理由（可附agent计数清单）：待填写
- 3组补充val分别作何用途，是否有据替换、替换对象及规则：待填写
- 最终val有效源图数 / train有效源图数：待审核后填写
- 属性绑定 / 关系方向 / 同义 / 真假追加各现象有效源图数及不足：待审核后填写
- 所有争议是否裁决；仍不确定的清单及排除依据：待填写
- 是否需要补样；公开选择规则 / 提供方 / 下一步：待填写
- 若规模或覆盖不足，缩小哪些实验或结论：待填写
- val不进入训练、test不参与本次选择及历史test接触披露：待确认并如实填写
- 决策结论（继续补充 / 交agent准备发布及冻结 / 暂缓，含理由）：待填写

不能以助手建议25/88组或程序校验通过代替本表的真实判断。不能按模型分数挑标签。
""",
    }
    for name, content in forms.items():
        (output / "forms" / name).write_text(content, encoding="utf-8")
        (output / "forms" / name.replace(".md", ".html")).write_text(page(name, '<a href="../index.html">返回入口</a>'+manual_html(content)), encoding="utf-8")
    landing = ('<h1>research-v2 · 全员人工操作包</h1><p>2026-10-30 · 真实图片139张 · 全部候选436个 · 组件52个</p>'
               '<p class="notice">完整解压后从这里开始。无需安装Python或联网。所有输入仍是assistant草稿，0组人工金标。</p>'
               '<h2>第一步：阅读与分工</h2><p><a href="manual.html">打开完整操作手册</a> · '
               '<a href="forms/member-mapping.html">填写真实成员对应表说明</a></p>'
               '<h2>第二步：打开自己的实际任务册</h2><div class="nav">'
               + ''.join(f'<a href="members/{m}.html">成员{m}任务册</a>' for m in "ABCD")+'</div>'
               '<p>任务册包含本人初标和复核的图片、原句、变体、组件与中文重点问题。任务CSV在tasks目录。</p>'
               '<h2>第三步：在审核页记录并导出</h2><p><a href="review/val/board.html">val审核页（33组）</a> · '
               '<a href="review/train/board.html">train审核页（106组）</a></p>'
               '<p>成员筛选仅按初标分工：A复核选B，B复核选A，C复核选D，D复核选C。'
               '先初标并交回agent合并，再导入统一初标基线复核；不要同时叠加导入不同成员文件。</p>'
               '<h2>交回内容</h2><p>每人每轮：val JSONL + train JSONL + '
               '<a href="forms/submission-template.html">提交说明</a>。模板在forms目录，可复制填写。'
               '最后由实际负责人填写<a href="forms/research-decisions.html">研究决策表</a>。</p>'
               '<p>点击记录或保存不等于下载；务必“导出全部JSONL”。不确定可保留，不得伪造真人身份或强造负例。</p>')
    (output / "index.html").write_text(page("全员人工操作包", landing), encoding="utf-8")
    (output / "START-HERE.txt").write_text("完整解压本包，打开index.html。先读manual.html，再打开members中自己的任务册。实际审核在review页面填写并导出JSONL。此包仅含assistant待审草稿，不包含已签署human审核。\n", encoding="utf-8")

    # Check every local HTML link/image and exact baseline bytes before distribution.
    checked_links = 0
    for path in output.rglob("*.html"):
        anchors = re.findall(r'\b(?:href|src)=[\"\']([^\"\']+)[\"\']', path.read_text(encoding="utf-8"))
        for target in anchors:
            if target.startswith(("#", "http:", "https:", "data:")):
                continue
            target_path = (path.parent / html.unescape(target.split("#", 1)[0])).resolve()
            assert target_path.is_relative_to(output.resolve()) and target_path.is_file(), (path, target)
            checked_links += 1
    for split, source_path in source_paths.items():
        assert sha(source_path) == sha(output / "baseline" / f"{split}.samples.work.jsonl")
    for relative, digest in bindings.items():
        assert sha(root / relative) == digest
    assert len(question_tasks) == 31
    assert sum(r["source_visual_label"] == "uncertain" for rs in rows.values() for r in rs) == 24
    manifest = {p.relative_to(output).as_posix(): sha(p) for p in sorted(output.rglob("*")) if p.is_file()}
    receipt = {"schema_version": "fgir-human-operation-package-v1", "created_date": "2026-10-30",
               "prepared_by": "Codex / assistant", "human_gold_count": 0, "source_bindings": bindings,
               "sources": {s: len(rs) for s, rs in rows.items()}, "variants": 436, "units": 52,
               "questions": 31, "source_uncertain": 24, "workload": workload,
               "verified_local_links": checked_links, "baseline_and_page_records_identical": True,
               "images_verified": len(images), "files": manifest}
    (output / "manifest.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(output.rglob("*")):
            if path.is_file():
                handle.write(path, path.relative_to(output).as_posix())
    with zipfile.ZipFile(archive) as handle:
        assert handle.testzip() is None
        assert len(handle.namelist()) == len(set(handle.namelist())) == len(manifest)+1
        for name, digest in manifest.items():
            assert hashlib.sha256(handle.read(name)).hexdigest() == digest
    archive_sha = sha(archive)
    checksum.write_text(archive_sha+"  "+archive.name+"\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "archive": str(archive), "archive_bytes": archive.stat().st_size,
                      "sha256": archive_sha, "workload": workload, "verified_local_links": checked_links,
                      "verified_members": len(manifest)+1, "images": len(images), "human_gold_count": 0}, ensure_ascii=False))


if __name__ == "__main__":
    main()
