"""Verify the real human inbox without declaring human review or running models."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess

from fgir.data import file_digest
from fgir.files import read_json,read_jsonl,write_json
from fgir.semantic_curation import load_parse_plans,compile_parsing
from fgir.semantic_data import validate_semantics
from fgir.semantic_parsing import verify_generation_components,load_parsing_predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inbox",default="artifacts/human-review-ready-20261030-v2")
    parser.add_argument("--output",required=True)
    args = parser.parse_args()
    inbox,output = Path(args.inbox),Path(args.output)
    output.mkdir(parents=True,exist_ok=False)
    summary = read_json(inbox / "summary.json")
    plan_path = Path("docs/reports/assistant-parsing-20261029/plans-v1.txt")
    plans = load_parse_plans(plan_path)
    bindings = read_jsonl(inbox / "plan-bindings.jsonl")
    by_id = {b["sample_id"]:b for b in bindings}
    assert len(by_id) == len(plans) == 139
    for path,sha in summary["original_files_unchanged"].items():
        assert file_digest(path) == sha,path
    results = {};ids = {}
    for split in ("val","train"):
        folder = Path(f"data/semantic/{split}-human-ready-v1")
        rows = read_jsonl(folder / "samples.work.jsonl")
        screened = read_jsonl(folder / "samples.assistant-screened.jsonl")
        for name in ("samples.work.jsonl","samples.assistant-screened.jsonl"):
            validate_semantics(folder / name,"data/prepared/flickr8k-v1","draft","data")
            assert file_digest(folder / name) == summary["splits"][split]["files"][name]
        original_by_id = {}
        for source_folder in {by_id[r["sample_id"]]["source_directory"] for r in rows}:
            original_by_id.update({r["sample_id"]:r for r in read_jsonl(Path(source_folder) / "samples.work.jsonl")})
        for row in rows:
            original = original_by_id[row["sample_id"]]
            key = by_id[row["sample_id"]]["key"]
            compiled = compile_parsing(row["text"],plans[key])
            assert {"entities":row["entities"],"relations":row["relations"]} == compiled
            assert row["assistant_parsing_revision"]["plan_sha256"] == file_digest(plan_path)
            assert row["assistant_parsing_revision"]["previous_parsing"] == {"entities":original["entities"],"relations":original["relations"]}
            for field in ("schema_version","sample_id","source_image_id","source_query_id","split","text","group_id","scene_group_id","assigned_to","independent_reviewer","provenance","review","source_visual_label"):
                assert row[field] == original[field],(key,field)
            for before,after in zip(original["variants"],row["variants"]):
                for field in ("id","text","type","visual_label","naturalness","review"):
                    assert before[field] == after[field],(key,field)
                for field in ("span","before","after"):
                    assert before["edit"][field] == after["edit"][field]
            assert len(row["variants"]) == len(original["variants"])
            assert all(item["review"]["annotator_kind"] == "assistant" for item in [row,*row["variants"],*row["units"]])
            assert row["assistant_assessment"]["human_parse_verified"] is False
            for unit in row["units"]:
                variant = next(v for v in row["variants"] if v["id"] == unit["variant_id"])
                a,b = unit["span"];c,d = variant["edit"]["span"]
                assert row["text"][a:c]+variant["edit"]["after"]+row["text"][d:b] == unit["foil"]
        html = (inbox / split / "board.html").read_text(encoding="utf-8")
        entries = json.loads(html.split("const entries=",1)[1].split(";\nlet visible=",1)[0])
        assert [e["record"] for e in entries] == rows
        for entry in entries:
            assert file_digest(inbox / split / entry["image"]) == entry["image_sha256"] == entry["record"]["review"]["image_sha256"]
        assert "__SEMANTIC_REVIEW_LOGIC__" not in html
        script = html.split("<script>",1)[1].split("</script>",1)[0]
        if shutil.which("node"):
            path = output / f"{split}-embedded-script.js"
            path.write_text(script,encoding="utf-8")
            subprocess.run([shutil.which("node"),"--check",str(path)],check=True,capture_output=True)
        ids[split] = {r["source_image_id"] for r in rows}
        results[split] = {"sources":len(rows),"entities":sum(len(r["entities"]) for r in rows),
            "attributes":sum(len(e["attributes"]) for r in rows for e in r["entities"]),
            "relations":sum(len(r["relations"]) for r in rows),"variants":sum(len(r["variants"]) for r in rows),
            "units":sum(len(r["units"]) for r in rows),"recommended_sources":len(screened),
            "labels":dict(Counter(r["source_visual_label"] for r in rows)),"page_entries_and_images_verified":True}
    assert not ids["val"] & ids["train"]
    for name,sha in read_json(inbox / "ui-source/manifest.json").items():
        assert file_digest(inbox / "ui-source" / name) == sha
    prediction_bindings = read_json("docs/reports/assistant-parsing-20261029/independent-prediction-bindings-v1.json")
    for path,sha in prediction_bindings["files"].items():
        assert file_digest(path) == sha,path
    predictions = {}
    for split in ("val","train"):
        generation_dir = Path(f"data/semantic/{split}-independent-parser-input-v1")
        verify_generation_components(read_json(generation_dir / "generation.json"),generation_dir / "samples.work.jsonl")
        work = read_jsonl(f"data/semantic/{split}-human-ready-v1/samples.work.jsonl")
        prediction_path = Path(f"data/semantic/{split}-independent-parsing-predictions-v1/predictions.json")
        selected,_ = load_parsing_predictions(prediction_path,work,work[0]["provenance"]["source_manifest_sha256"],"real")
        predictions[split] = {"covered_sources":len(selected),"sha256":file_digest(prediction_path),"components_verified":True}
    write_json(output / "verification.json",{"splits":results,"plans":len(plans),"images":139,
        "train_val_disjoint":True,"original_files_unchanged":True,"human_gold_count":0,
        "all_parses_match_authored_plans":True,"independent_predictions_untouched":True,
        "complete_independent_predictions":predictions,
        "ui_source_manifest_sha256":file_digest(inbox / "ui-source/manifest.json")})
    print(results)


if __name__ == "__main__":
    main()
