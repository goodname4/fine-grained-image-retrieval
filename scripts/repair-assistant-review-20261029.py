"""Publish immutable errata for the 2026-10-29 assistant review (no human claims).

Run from the repository root. Requires the ignored original candidate/review
directories documented in docs/reports/assistant-repair-20261029.md.
Existing output directories are refused; historical generation metadata stays
unchanged. This script does not rerun or impersonate the original generator.
"""
import copy
from collections import Counter
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory, read_json, read_jsonl, write_json, write_jsonl
from fgir.semantic_data import validate_semantics
from fgir.semantic_review import render_semantics


EVIDENCE = Path("artifacts/assistant-repair-20261029-v1")
SID = "semantic:3569284680_44fef444ef#0"
REASON = ("Two children are visible from behind in red and pale pink clothing. "
          "Their boy/girl identities cannot independently be established from this image. "
          "The original gender-to-color mapping and its swapped foil remain uncertain; "
          "caption labels cannot serve as independent visual evidence.")


def main():
    target = Path("data/semantic/train-assistant-reviewed-v3")
    board = Path("artifacts/semantic-train-assistant-reviewed-v3")
    decisions_path = Path("docs/reports/assistant-review-20261029/decisions-v3.jsonl")
    for path in (EVIDENCE, target, board, decisions_path):
        if path.exists():
            raise ValueError(f"output exists: {path}")
    old = Path("data/semantic/train-assistant-reviewed-v2")
    original_hashes = {str(p): file_digest(p) for folder in (
        old, Path("data/semantic/pilot-val-candidates-v2"), Path("data/semantic/train-candidates-v1"))
        for p in folder.rglob("*") if p.is_file()}
    work = read_jsonl(old / "samples.work.jsonl")
    screened = read_jsonl(old / "samples.assistant-screened.jsonl")
    decisions = read_jsonl(old / "assistant-decisions.jsonl")
    exclusions = read_jsonl(old / "exclusions.jsonl")
    row = next(r for r in work if r["sample_id"] == SID)
    previous_row = copy.deepcopy(row)
    row["source_visual_label"] = "uncertain"
    row["review"] = {**row["review"], "previous_review": copy.deepcopy(row["review"]),
                     "image_evidence": REASON, "notes": "2026-10-29 reacceptance erratum: " + REASON}
    row["assistant_assessment"]["revision_reason"] = REASON
    for item in [*row["variants"], *row["units"]]:
        if item.get("id") not in ("v-binding", "u-binding"):
            continue
        item["review"] = {**item["review"], "previous_review": copy.deepcopy(item["review"]),
                          "image_evidence": REASON, "notes": REASON, "status": "annotated"}
        assessment = item["assistant_assessment"]
        previous = copy.deepcopy(assessment)
        assessment.update(decision="uncertain", reason=REASON, previous_assessment=previous)
        if "visual_label" in item:
            item["visual_label"] = "uncertain"
            assessment.update(code="U", visual_label="uncertain", actual_semantic_relation="changed")
    # Withhold the whole positive source too: its gender mapping is uncertain.
    screened = [r for r in screened if r["sample_id"] != SID]
    exclusions.extend([
        {"sample_id": SID, "item_id": "original", "reason": REASON, "previous_record": previous_row},
        {"sample_id": SID, "item_id": "v-binding", "reason": REASON,
         "original": next(v for v in previous_row["variants"] if v["id"] == "v-binding")},
    ])
    decision = next(d for d in decisions if d["sample_id"] == SID)
    previous_decision = copy.deepcopy(decision)
    decision.update(source_visual_label="uncertain", image_evidence=REASON,
                    previous_decision=previous_decision, revision_reason=REASON)
    decision["variants"]["v-binding"] = copy.deepcopy(next(v for v in row["variants"] if v["id"] == "v-binding")["assistant_assessment"])
    with new_directory(target) as staging:
        for name, rows in (("samples.work.jsonl", work), ("samples.assistant-screened.jsonl", screened),
                           ("assistant-decisions.jsonl", decisions), ("exclusions.jsonl", exclusions)):
            write_jsonl(staging / name, rows)
        audit = validate_semantics(staging / "samples.work.jsonl", "data/prepared/flickr8k-v1", "draft", "data")
        validate_semantics(staging / "samples.assistant-screened.jsonl", "data/prepared/flickr8k-v1", "draft", "data")
        summary = read_json(old / "review-summary.json")
        summary.update(source_labels=dict(Counter(r["source_visual_label"] for r in work)),
            screened_source_count=len(screened),
            screened_variant_types=dict(Counter(v["type"] for r in screened for v in r["variants"])),
            screened_phenomena=dict(Counter(v["phenomenon"] for r in screened for v in r["variants"])),
            screened_unit_count=sum(len(r["units"]) for r in screened), audit=audit,
            previous_review_summary_sha256=file_digest(old / "review-summary.json"), revision_reason=REASON)
        for kind in ("accept", "exclude", "uncertain"):
            summary[f"assistant_{kind}_count"] = sum(a["decision"] == kind for d in decisions for a in d["variants"].values())
        summary["files"] = {p.name: file_digest(p) for p in staging.iterdir() if p.is_file()}
        write_json(staging / "review-summary.json", summary)
    render_semantics(target / "samples.work.jsonl", "data/prepared/flickr8k-v1", "data", board)
    all_decisions = read_jsonl("data/semantic/pilot-val-assistant-reviewed-v3/assistant-decisions.jsonl") + decisions
    write_jsonl(decisions_path, all_decisions)
    with new_directory(EVIDENCE) as staging:
        corrections = []
        for name in ("pilot-val-candidates-v2", "train-candidates-v1"):
            folder = Path("data/semantic") / name
            generation = read_json(folder / "generation.json")
            details = {r["sample_id"]: r["items"] for r in read_jsonl(folder / "rejections.jsonl")}
            assert {s["sample_id"] for s in generation["summary"]} == set(details)
            corrected = copy.deepcopy(generation)
            for item in corrected["summary"]:
                item["rejections"] = len(details[item["sample_id"]])
            correction = {"schema_version": "fgir-generation-statistics-erratum-v1", "original_directory": str(folder),
                "original_generation_sha256": file_digest(folder / "generation.json"),
                "rejections_sha256": file_digest(folder / "rejections.jsonl"),
                "samples_sha256": file_digest(folder / "samples.work.jsonl"),
                "original_reported_total": sum(s["rejections"] for s in generation["summary"]),
                "corrected_total": sum(s["rejections"] for s in corrected["summary"]),
                "corrected_summary": corrected["summary"],
                "notice": "Metadata erratum only; original generator, raw output, source snapshot and records unchanged."}
            write_json(staging / f"{name}-statistics-erratum.json", correction)
            corrections.append(correction)
        for path, sha in original_hashes.items():
            assert file_digest(path) == sha, path
        write_json(staging / "repair.json", {"reviewer_kind": "assistant", "human_gold_count": 0,
            "revised_sample_id": SID, "reason": REASON, "summary": summary,
            "decisions": str(decisions_path), "decisions_sha256": file_digest(decisions_path),
            "original_files_unchanged": original_hashes,
            "statistics": [{k: c[k] for k in ("original_directory", "original_reported_total", "corrected_total")} for c in corrections]})
    print({"train": summary["screened_variant_types"], "sources": len(screened), "units": summary["screened_unit_count"]})


if __name__ == "__main__":
    main()
