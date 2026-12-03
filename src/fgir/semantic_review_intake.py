"""Review intake and coverage evidence; never confer human review status."""

import copy
from collections import Counter
from pathlib import Path

from .data import file_digest
from .files import new_directory, read_jsonl, write_json, write_jsonl
from .semantic_data import PHENOMENA, source_context, validate_record, validate_semantics

SOURCE_FIELDS = ("schema_version", "sample_id", "group_id", "scene_group_id", "source_image_id",
                 "source_query_id", "split", "text", "assigned_to", "independent_reviewer", "provenance")


def merge_semantic_reviews(base, reviews, bundle, data_root, output):
    """Conservative three-way merge: unchanged exports cannot overwrite new work.

    Divergent edits to the same source record remain explicit conflicts, with
    every proposal retained. Conflict markers block both train and eval gates.
    """
    if not reviews:
        raise ValueError("at least one review export required")
    validate_semantics(base, bundle, "draft", data_root)
    original = read_jsonl(base)
    by_id = {r["sample_id"]: r for r in original}
    proposals = {sid: [] for sid in by_id}
    sources = []
    for path in reviews:
        validate_semantics(path, bundle, "draft", data_root)
        sha = file_digest(path)
        sources.append({"path": str(path), "sha256": sha})
        for row in read_jsonl(path):
            sid = row["sample_id"]
            if sid not in by_id:
                raise ValueError(f"unknown sample in review export: {sid}")
            ancestor = by_id[sid]
            if any(row.get(key) != ancestor.get(key) for key in SOURCE_FIELDS):
                raise ValueError(f"review export changed immutable source/assignment/provenance: {sid}")
            if row != ancestor:
                proposals[sid].append({"input_sha256": sha, "record": row})
    merged, conflicts, changed = [], [], []
    for ancestor in original:
        sid = ancestor["sample_id"]
        choices = []
        for proposal in proposals[sid]:
            if not any(p["record"] == proposal["record"] for p in choices):
                choices.append(proposal)
        if len(choices) > 1:
            conflicts.append({"sample_id": sid, "base_record": ancestor, "proposals": proposals[sid]})
            row = copy.deepcopy(ancestor)
            row["review"].setdefault("disputes", []).append({"kind": "merge_conflict",
                "evidence": "conflicts.jsonl", "input_sha256": [p["input_sha256"] for p in proposals[sid]]})
        elif choices:
            row = choices[0]["record"]
            changed.append(sid)
        else:
            row = ancestor
        merged.append(row)
    with new_directory(output) as target:
        write_jsonl(target / "samples.work.jsonl", merged)
        write_jsonl(target / "conflicts.jsonl", conflicts)
        audit = validate_semantics(target / "samples.work.jsonl", bundle, "draft", data_root)
        result = {"schema_version": "fgir-semantic-review-merge-v1", "status": "CONFLICTS" if conflicts else "MERGED",
            "base_sha256": file_digest(base), "inputs": sources, "changed_sample_ids": changed,
            "conflict_sample_ids": [c["sample_id"] for c in conflicts], "audit": audit,
            "samples_sha256": file_digest(target / "samples.work.jsonl"),
            "conflicts_sha256": file_digest(target / "conflicts.jsonl"),
            "notice": "No reviewer identity or semantic label was invented; resolve conflicts in a new version."}
        write_json(target / "merge.json", result)
    return {"output": str(output), **result}


def audit_semantic_review(samples, bundle, data_root, output, expected_source_count=30):
    if type(expected_source_count) is not int or expected_source_count < 1:
        raise ValueError("expected_source_count must be a positive integer")
    source = validate_semantics(samples, bundle, "draft", data_root)
    if set(source["splits"]) not in ({"val"}, {"test"}):
        raise ValueError("review coverage audit requires one val or test split; train uses export-semantic-train")
    rows, context = read_jsonl(samples), source_context(bundle)
    valid, pending = [], []
    for row in rows:
        try:
            validate_record(row, context, "eval")
            if not row["variants"]:
                raise ValueError("source group has no reviewed diagnostic variants")
        except ValueError as exc:
            pending.append({"sample_id": row["sample_id"], "source_image_id": row["source_image_id"],
                "assigned_to": row.get("assigned_to"), "independent_reviewer": row.get("independent_reviewer"),
                "reason": str(exc), "record": row})
        else:
            valid.append(row)
    phenomena = {name: {"variant_count": sum(v["phenomenon"] == name for r in valid for v in r["variants"]),
        "source_image_count": len({r["source_image_id"] for r in valid if any(v["phenomenon"] == name for v in r["variants"])})}
        for name in PHENOMENA}
    variants = Counter(v["type"] for r in valid for v in r["variants"])
    # Pair IDs are local to a source record; global type counts cannot prove
    # that any controlled comparison exists. Include pending/excluded records
    # in the inventory but never count them as reviewed usable pairs.
    reviewed_ids = {r["sample_id"] for r in valid}
    controls = []
    for row in rows:
        pairs = {}
        for variant in row["variants"]:
            if variant["type"] in ("true_addition", "false_addition"):
                pair_id = variant.get("control_pair_id")
                if not isinstance(pair_id, str) or not pair_id.strip():
                    pair_id = None
                pairs.setdefault(pair_id, []).append(variant)
        for pair_id, members in pairs.items():
            counts = Counter(v["type"] for v in members)
            issues = []
            if pair_id is None:
                issues.append("missing or invalid control_pair_id")
            for kind in ("true_addition", "false_addition"):
                if counts[kind] != 1:
                    issues.append(f"{kind}: expected 1, found {counts[kind]}")
            not_applicable = [v["id"] for v in members if v["visual_label"] == "not_applicable"]
            if not_applicable:
                issues.append("not_applicable members require documented exclusion")
            structurally_complete = not issues
            if row["sample_id"] not in reviewed_ids:
                issues.append("source record not independently reviewed/usable")
            controls.append({"sample_id": row["sample_id"], "control_pair_id": pair_id,
                "variant_ids": [v["id"] for v in members], "member_counts": dict(counts),
                "not_applicable_variant_ids": not_applicable,
                "structurally_complete": structurally_complete,
                "status": "INCOMPLETE" if issues else "COMPLETE", "issues": issues})
    complete_controls = sum(p["status"] == "COMPLETE" for p in controls)
    incomplete_controls = len(controls) - complete_controls
    total_images = len({r["source_image_id"] for r in rows})
    gaps = [f"no reviewed coverage: {name}" for name, count in phenomena.items() if not count["source_image_count"]]
    if total_images < expected_source_count:
        gaps.append(f"source coverage {total_images} below expected {expected_source_count}; justified exclusions/replacements require human approval")
    if pending:
        gaps.append(f"{len(pending)} source records need independent review, correction or documented exclusion")
    if not complete_controls or incomplete_controls:
        gaps.append(f"reviewed true/false addition controls incomplete: {complete_controls} complete, {incomplete_controls} incomplete source-local pairs")
    result = {"schema_version": "fgir-semantic-review-coverage-v1", "data_kind": source["data_kind"],
        "status": "WAITING_HUMAN" if gaps else "READY_FOR_HUMAN_COVERAGE_SIGNOFF",
        "samples_sha256": file_digest(samples), "source_manifest_sha256": context["manifest_sha256"],
        "expected_source_count": expected_source_count, "source_image_count": total_images,
        "independently_reviewed_record_count": len(valid), "pending_record_count": len(pending),
        "phenomena": phenomena, "variant_types": dict(variants), "gaps": gaps,
        "addition_controls": {"complete_pair_count": complete_controls,
            "incomplete_pair_count": incomplete_controls,
            "structurally_complete_pair_count": sum(p["structurally_complete"] for p in controls),
            "missing_member_pair_count": sum(any(p["member_counts"].get(k, 0) == 0 for k in ("true_addition", "false_addition")) for p in controls),
            "duplicate_member_pair_count": sum(any(n > 1 for n in p["member_counts"].values()) for p in controls),
            "not_applicable_pair_count": sum(bool(p["not_applicable_variant_ids"]) for p in controls),
            "pairs": controls},
        "assignments": dict(Counter(r.get("assigned_to", "unassigned") for r in rows)),
        "source_review_status": dict(Counter(r["review"]["status"] for r in rows)),
        "source_annotator_kind": dict(Counter(r["review"].get("annotator_kind", "missing") for r in rows)),
        "variant_visual_labels": dict(Counter(v["visual_label"] for r in rows for v in r["variants"])),
        "not_applicable_count": sum(v["visual_label"] == "not_applicable" for r in rows for v in r["variants"]),
        "human_coverage_signoff_required": True,
        "notice": "Counts and review attestations are structural evidence only; humans must assess adequacy, exclusions and semantics."}
    with new_directory(output) as target:
        write_jsonl(target / "pending.jsonl", pending)
        write_json(target / "coverage.json", result)
    return {"output": str(output), **result}
