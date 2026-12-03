"""Verify repaired real artifacts and retained formal gates; never infer labels."""
import argparse
from collections import Counter
from pathlib import Path

from fgir.data import file_digest
from fgir.files import read_json, read_jsonl, write_json
from fgir.semantic_data import validate_semantics, freeze_semantics
from fgir.semantic_parsing import load_parsing_predictions
from fgir.semantic_review_intake import audit_semantic_review
from fgir.semantic_train import export_semantic_train


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts/assistant-repair-verification-20261029-v1")
    args = parser.parse_args()
    output = Path(args.output)
    output.mkdir(exist_ok=False)
    evidence = read_json("artifacts/assistant-repair-20261029-v1/repair.json")
    for path, sha in evidence["original_files_unchanged"].items():
        assert file_digest(path) == sha, path
    reviewed = {}
    ids = {"train":set(), "val":set()}
    for split, folder, board in (
        ("val","pilot-val-assistant-reviewed-v3","semantic-pilot-val-assistant-reviewed-v3"),
        ("train","train-assistant-reviewed-v3","semantic-train-assistant-reviewed-v3"),
        ("val","val-direction-assistant-reviewed-v1","semantic-val-direction-assistant-reviewed-v1"),
        ("train","train-direction-assistant-reviewed-v1","semantic-train-direction-assistant-reviewed-v1"),
    ):
        base = Path("data/semantic") / folder
        work = read_jsonl(base / "samples.work.jsonl")
        screened = read_jsonl(base / "samples.assistant-screened.jsonl")
        summary = read_json(base / "review-summary.json")
        for name, sha in summary["files"].items():
            assert file_digest(base / name) == sha
        for name in ("samples.work.jsonl", "samples.assistant-screened.jsonl"):
            validate_semantics(base / name,"data/prepared/flickr8k-v1","draft","data")
        for row in work:
            ids[split].add(row["source_image_id"])
            for item in [row,*row["variants"],*row["units"]]:
                assert item["review"]["annotator_kind"] == "assistant"
                assert "reviewer_kind" not in item["review"]
        for row in screened:
            assert row["source_visual_label"] == "supported"
            for unit in row["units"]:
                v = next(v for v in row["variants"] if v["id"] == unit["variant_id"])
                a,b = unit["span"]; c,d = v["edit"]["span"]
                assert row["text"][a:c]+v["edit"]["after"]+row["text"][d:b] == unit["foil"]
        board_path = Path("artifacts") / board
        assert read_json(board_path / "receipt.json")["samples_sha256"] == file_digest(base / "samples.work.jsonl")
        assert Counter(file_digest(p) for p in (board_path / "images").iterdir()) == Counter(r["review"]["image_sha256"] for r in work)
        reviewed[folder] = {"work_count":len(work), "screened_count":len(screened),
            "screened_variants":sum(len(r["variants"]) for r in screened),
            "screened_phenomena":dict(Counter(v["phenomenon"] for r in screened for v in r["variants"])),
            "screened_units":sum(len(r["units"]) for r in screened), "samples_sha256":file_digest(base / "samples.work.jsonl")}
    assert not ids["train"] & ids["val"]
    train = read_jsonl("data/semantic/train-assistant-reviewed-v3/samples.work.jsonl")
    row = next(r for r in train if "3569284680" in r["sample_id"])
    assert row["source_visual_label"] == "uncertain"
    assert next(v for v in row["variants"] if v["id"] == "v-binding")["visual_label"] == "uncertain"
    assert all("3569284680" not in r["sample_id"] for r in read_jsonl("data/semantic/train-assistant-reviewed-v3/samples.assistant-screened.jsonl"))
    replay = {}
    for folder, original, predictions in (
        ("pilot-val-candidates-v5","pilot-val-candidates-v2","pilot-val-parsing-predictions-v4"),
        ("train-candidates-v4","train-candidates-v1","train-parsing-predictions-v3"),
    ):
        base = Path("data/semantic") / folder
        rows = read_jsonl(base / "samples.work.jsonl")
        generation = read_json(base / "generation.json")
        rejects = {r["sample_id"]:r["items"] for r in read_jsonl(base / "rejections.jsonl")}
        assert all(s["rejections"] == len(rejects[s["sample_id"]]) for s in generation["summary"])
        assert read_jsonl(base / "raw-outputs.jsonl") == read_jsonl(Path("data/semantic") / original / "raw-outputs.jsonl")
        for name, sha in read_json(base / "source-manifest.json")["files"].items():
            assert file_digest(base / "source" / name) == sha
        assert file_digest(base / "source/fgir/semantic_generation.py") == file_digest("src/fgir/semantic_generation.py")
        selected, _ = load_parsing_predictions(Path("data/semantic") / predictions / "predictions.json", rows,
            rows[0]["provenance"]["source_manifest_sha256"], "real")
        assert all(selected[r["sample_id"]] == {"entities":r["entities"],"relations":r["relations"]} for r in rows)
        replay[folder] = {"sample_count":len(rows), "variant_count":sum(len(r["variants"]) for r in rows),
            "rejected_items":sum(len(items) for items in rejects.values()), "samples_sha256":file_digest(base / "samples.work.jsonl"),
            "raw_preserved":True,"current_generation_source_snapshot_matches":True}
    coverage = audit_semantic_review("data/semantic/pilot-val-assistant-reviewed-v3/samples.assistant-screened.jsonl",
        "data/prepared/flickr8k-v1","data",output / "val-coverage",30)
    train_gate = export_semantic_train("data/semantic/train-assistant-reviewed-v3/samples.assistant-screened.jsonl",
        "data/prepared/flickr8k-v1","data",output / "must-not-release",check_only=True)
    assert train_gate["accepted_count"] == 0
    try:
        freeze_semantics("data/semantic/pilot-val-assistant-reviewed-v3/samples.assistant-screened.jsonl",
            "data/prepared/flickr8k-v1","data",output / "must-not-freeze","real","Historical exposure remains disclosed; assistant data is not gold.")
    except ValueError as exc:
        freeze_gate = {"status":"BLOCKED","reason":str(exc)}
    else:
        raise AssertionError("assistant unexpectedly passed eval gate")
    assert not (output / "must-not-freeze").exists() and not (output / "must-not-release").exists()
    write_json(output / "verification.json", {"reviewed":reviewed,"replay":replay,"train_val_disjoint":True,
        "original_files_unchanged":True,"train_gate":train_gate,"freeze_gate":freeze_gate,"coverage":coverage,
        "notice":"Structural and provenance verification only; visual judgments remain single-assistant."})
    print({"reviewed":reviewed,"replay":replay,"train_accepted":train_gate["accepted_count"],"freeze":freeze_gate})


if __name__ == "__main__":
    main()
