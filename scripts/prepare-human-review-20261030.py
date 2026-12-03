"""Publish all 139 assistant parsing proposals and a ready offline human inbox.

Run once from the repository root. All historical artifacts stay immutable;
new outputs refuse replacement. This does not create human labels or gold.
"""
from collections import Counter
import copy
import hashlib
import re
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory, read_jsonl, write_json, write_jsonl
from fgir.semantic_curation import load_parse_plans, revise_record_parsing
from fgir.semantic_data import validate_semantics
from fgir.semantic_review import render_semantics


PLAN = Path("docs/reports/assistant-parsing-20261029/plans-v1.txt")
OUTPUT = Path("artifacts/human-review-ready-20261030-v1")
SOURCES = (
    ("V","val","pilot-val-assistant-reviewed-v3"),
    ("T","train","train-assistant-reviewed-v3"),
    ("SV","val","val-direction-assistant-reviewed-v1"),
    ("ST","train","train-direction-assistant-reviewed-v1"),
)
GRAMMAR_WORDS = set("a an the is are was were be being been and or of to in on at with by from for as it its their his her there while that which this those these each other".split())


def main():
    for path in (OUTPUT,Path("data/semantic/val-human-ready-v1"),Path("data/semantic/train-human-ready-v1")):
        if path.exists():
            raise ValueError(f"output exists: {path}")
    plans = load_parse_plans(PLAN)
    rows = {"val":[],"train":[]}; recommended = {"val":[],"train":[]}
    bindings, questions, old_hashes = [], [], {}
    for prefix,split,folder in SOURCES:
        source = Path("data/semantic") / folder
        old_rows = read_jsonl(source / "samples.work.jsonl")
        old_screened = {r["sample_id"]:r for r in read_jsonl(source / "samples.assistant-screened.jsonl")}
        for name in ("samples.work.jsonl","samples.assistant-screened.jsonl","review-summary.json"):
            old_hashes[str(source / name)] = file_digest(source / name)
        for i, original in enumerate(old_rows):
            key = f"T{i:03d}" if prefix == "T" else f"{prefix}{i:02d}"
            revised = revise_record_parsing(original,plans[key],file_digest(PLAN))
            revised["assistant_parsing_revision"].update(date="2026-10-30",plan_key=key,
                original_samples_sha256=file_digest(source / "samples.work.jsonl"))
            spans = [e["span"] for e in revised["entities"]] + [a["span"] for e in revised["entities"] for a in e["attributes"]] + [r["span"] for r in revised["relations"]]
            uncovered = [m[0] for m in re.finditer(r"[\w'-]+",revised["text"])
                if m[0].casefold() not in GRAMMAR_WORDS and not any(a <= m.start() < m.end() <= b for a,b in spans)]
            if uncovered:
                raise ValueError(f"unassigned content tokens in {key}: {uncovered}")
            revised["assistant_parsing_revision"]["content_token_coverage"] = {"unassigned":[],
                "policy":"All non-grammar word tokens occur in an authored entity, attribute or predicate span. Coverage is not semantic correctness."}
            for before,after in zip(original["variants"],revised["variants"]):
                for field in ("text","visual_label","naturalness","review"):
                    assert before[field] == after[field],(key,field)
                for field in ("span","before","after"):
                    assert before["edit"][field] == after["edit"][field]
            rows[split].append(revised)
            if revised["sample_id"] in old_screened:
                clean = copy.deepcopy(revised)
                baseline = old_screened[revised["sample_id"]]
                valid_variants = {v["id"] for v in baseline["variants"]}
                valid_units = {u["id"] for u in baseline["units"]}
                clean["variants"] = [v for v in clean["variants"] if v["id"] in valid_variants]
                clean["units"] = [u for u in clean["units"] if u["id"] in valid_units]
                recommended[split].append(clean)
            bindings.append({"key":key,"sample_id":revised["sample_id"],"split":split,
                "source_image_id":revised["source_image_id"],"caption_sha256":hashlib.sha256(revised["text"].encode()).hexdigest(),
                "original_samples_sha256":file_digest(source / "samples.work.jsonl"),
                "source_directory":str(source),"plan_sha256":file_digest(PLAN)})
            if plans[key]["questions"]:
                questions.append({"key":key,"sample_id":revised["sample_id"],"questions":plans[key]["questions"]})
    assert len(bindings) == len(plans) == 139
    assert len({b["sample_id"] for b in bindings}) == 139
    assert not {r["source_image_id"] for r in rows["val"]} & {r["source_image_id"] for r in rows["train"]}
    summaries = {}
    for split in ("val","train"):
        destination = Path(f"data/semantic/{split}-human-ready-v1")
        with new_directory(destination) as staging:
            write_jsonl(staging / "samples.work.jsonl",rows[split])
            write_jsonl(staging / "samples.assistant-screened.jsonl",recommended[split])
            audit = validate_semantics(staging / "samples.work.jsonl","data/prepared/flickr8k-v1","draft","data")
            validate_semantics(staging / "samples.assistant-screened.jsonl","data/prepared/flickr8k-v1","draft","data")
            summary = {"schema_version":"fgir-human-review-preparation-v1","split":split,"source_count":len(rows[split]),
                "text_parse_proposal_count":len(rows[split]),"entities":sum(len(r["entities"]) for r in rows[split]),
                "attributes":sum(len(e["attributes"]) for r in rows[split] for e in r["entities"]),
                "relations":sum(len(r["relations"]) for r in rows[split]),
                "variant_count":sum(len(r["variants"]) for r in rows[split]),"unit_count":sum(len(r["units"]) for r in rows[split]),
                "source_visual_labels":dict(Counter(r["source_visual_label"] for r in rows[split])),
                "recommended_source_count":len(recommended[split]),
                "recommended_variants":sum(len(r["variants"]) for r in recommended[split]),
                "recommended_phenomena":dict(Counter(v["phenomenon"] for r in recommended[split] for v in r["variants"])),
                "reference_fallbacks":sum(len(r["assistant_parsing_revision"]["reference_fallbacks"]) for r in rows[split]),
                "original_assignment_count":dict(Counter(r["assigned_to"] for r in rows[split])),
                "plan_sha256":file_digest(PLAN),"human_gold_count":0,"audit":audit,
                "notice":"Ready for human work, not human-reviewed. Text proposals completed; all visual judgments remain the earlier assistant opinions. No parser predictions replaced."}
            summary["files"] = {p.name:file_digest(p) for p in staging.iterdir() if p.is_file()}
            write_json(staging / "review-summary.json",summary)
        summaries[split] = summary
    with new_directory(OUTPUT) as staging:
        write_jsonl(staging / "plan-bindings.jsonl",bindings)
        write_jsonl(staging / "questions-for-human.jsonl",questions)
        write_json(staging / "summary.json",{"splits":summaries,"original_files_unchanged":old_hashes,
            "plan_count":len(plans),"question_record_count":len(questions),"human_gold_count":0})
        (staging / "source").mkdir()
        for path in (PLAN,Path(__file__),Path("src/fgir/semantic_curation.py"),Path("src/fgir/semantic-human-review.js"),Path("src/fgir/semantic-board.html")):
            (staging / "source" / path.name).write_bytes(path.read_bytes())
        write_json(staging / "source/manifest.json",{p.name:file_digest(p) for p in (staging / "source").iterdir()})
        for split in ("val","train"):
            render_semantics(f"data/semantic/{split}-human-ready-v1/samples.work.jsonl","data/prepared/flickr8k-v1","data",staging / split)
        (staging / "index.html").write_text("""<!doctype html><meta charset='utf-8'><title>research-v2 人工接手</title>
<style>body{max-width:850px;margin:60px auto;padding:20px;font:18px/1.8 system-ui;color:#183047}a{color:#087985}li{margin:18px 0}</style>
<h1>research-v2 · 人工审核入口</h1><p>139组解析草稿已经整理；真实图片、原句、助手意见及历史记录都在本包。所有数据仍待真人确认。</p>
<ol><li><a href='val/board.html'>验证集33组：原30组＋3组方向补充</a><br>每组需真人初标，再导出并交另一位真人独立复核；补充组不自动替换原试点。</li>
<li><a href='train/board.html'>训练集106组：原100组＋6组方向补充</a><br>核对真值、解析、变体和排除理由。助手建议筛选88组；这不是正式发布数量。</li></ol>
<p>填写真实姓名与自己的看图依据，逐项选择标签并确认。记录本组审核后点击“导出全部JSONL”保存；独立复核人导入初标文件再继续。建议每几组导出一次备份。</p>
<p>初标与独立复核不能由同一人完成；分歧会保留为争议，交第三人裁决。高级JSON可修改解析，来源字段受保护。</p>
<p>不确定内容可以保留待判断或填写理由移除变体；旧内容保存在排除记录中。页面刷新不会自动保存未下载的工作。</p>""",encoding="utf-8")
    for path,sha in old_hashes.items():
        assert file_digest(path) == sha
    print(summaries)


if __name__ == "__main__":
    main()
