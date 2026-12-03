"""Independent train sampling and release gates, with standard-library imports."""

from collections import Counter
import hashlib
from pathlib import Path
import shutil

from .data import file_digest
from .files import new_directory, read_json, read_jsonl, write_json, write_jsonl
from .semantic_data import source_context, validate_record, validate_semantics, verify_source_image


def prepare_semantic_train(bundle, data_root, output, count=100, seed=42, code_revision="working-tree"):
    if type(count) is not int or count < 1 or type(seed) is not int:
        raise ValueError("count must be positive and seed an integer")
    context = source_context(bundle)
    pool = [r for r in context["images"].values() if r["split"] == "train"]
    if count > len(pool):
        raise ValueError("train count exceeds training source images")

    def order(key):
        return hashlib.sha256(f"semantic-train-v1:{seed}:{key}".encode()).hexdigest()

    rows = []
    for i, image in enumerate(sorted(pool, key=lambda r: order(r["image_id"]))[:count]):
        pair = min((p for p in context["pairs"].values() if p["image_id"] == image["image_id"]),
                   key=lambda p: order(p["query_id"]))
        image_hash = verify_source_image(context, image["image_id"], data_root)
        rows.append({"schema_version": "fgir-semantic-v1", "sample_id": f"semantic:{pair['query_id']}",
            "group_id": image["image_id"], "scene_group_id": context["scenes"][image["image_id"]],
            "source_image_id": image["image_id"], "source_query_id": pair["query_id"], "split": "train",
            "text": pair["text"], "source_visual_label": "uncertain", "entities": [], "relations": [],
            "variants": [], "units": [], "assigned_to": "ABCD"[i % 4],
            "independent_reviewer": {"A": "B", "B": "A", "C": "D", "D": "C"}["ABCD"[i % 4]],
            "provenance": {"source_manifest_sha256": context["manifest_sha256"],
                "generator": {"name": "source-only", "weights_sha256": None, "prompt_sha256": None},
                "seed": seed, "code_revision": code_revision},
            "review": {"status": "draft", "image_sha256": image_hash, "disputes": []}})
    with new_directory(output) as target:
        write_jsonl(target / "samples.work.jsonl", rows)
        audit = validate_semantics(target / "samples.work.jsonl", bundle, "draft", data_root)
        write_json(target / "selection.json", {"schema_version": "fgir-semantic-train-selection-v1",
            "split": "train", "count": count, "seed": seed, "code_revision": code_revision,
            "selection_rule": "SHA256 semantic-train-v1 seed/image ID then original caption ID; no score screening",
            "source_files": context["source_files"], "assignments": dict(Counter(r["assigned_to"] for r in rows)),
            "samples_sha256": file_digest(target / "samples.work.jsonl"), "audit": audit,
            "test_access": "No val/test text or image sampled. Source split metadata validated only."})
    return {"output": str(output), **audit}


def verify_training_audit(path, samples_path, rows):
    """Shared by release and C training; never manufacture a human attestation."""
    reviews = [review for row in rows for review in
               [row["review"], *[x["review"] for x in row["variants"] + row["units"]]]]
    if any(r.get("annotator_kind") not in ("human", "automatic") for r in reviews):
        raise ValueError("assistant annotations are not verified default training supervision")
    if not any(r.get("annotator_kind") == "automatic" for r in reviews):
        return None
    if path is None:
        raise ValueError("automatic verification requires --training-audit with real human spot-check evidence")
    audit = read_json(path)
    if (audit.get("schema_version") != "fgir-semantic-training-audit-v1"
            or audit.get("samples_sha256") != file_digest(samples_path)
            or audit.get("reviewer_kind") != "human" or not audit.get("reviewer") or not audit.get("notes")
            or audit.get("unresolved_disputes") != []):
        raise ValueError("invalid or unbound human training spot-check audit")
    checked = audit.get("sampled_sample_ids")
    if (not isinstance(checked, list) or not checked or any(not isinstance(i, str) for i in checked)
            or len(checked) != len(set(checked)) or not set(checked) <= {r["sample_id"] for r in rows}):
        raise ValueError("human spot-check must identify actual training sample IDs")
    return {"sha256": file_digest(path), "checked_samples": len(checked), "total_samples": len(rows)}


def export_semantic_train(samples, bundle, data_root, output, training_audit=None, check_only=False):
    """Release intact verified records; list rejected records without editing labels.

    A partially reviewed record is excluded whole. Correct it/remove unsupported
    variants in a new human-reviewed input; export never silently prunes edits.
    semantic_dataset_sha256 always identifies the exact released samples.jsonl.
    """
    source_audit = validate_semantics(samples, bundle, "draft", data_root)
    context = source_context(bundle)
    rows = read_jsonl(samples)
    if any(r["split"] != "train" for r in rows):
        raise ValueError("train export refuses any val/test source; use independently sampled train records")
    accepted, excluded = [], []
    for row in rows:
        try:
            validate_record(row, context, "train")
            reviews = [row["review"], *[x["review"] for x in row["variants"] + row["units"]]]
            if any(r.get("annotator_kind") not in ("human", "automatic") for r in reviews):
                raise ValueError("assistant annotations are not verified default training supervision")
        except ValueError as exc:
            excluded.append({"sample_id": row["sample_id"], "source_image_id": row["source_image_id"],
                             "reason": str(exc), "record": row})
        else:
            accepted.append(row)
    variants = Counter(v["type"] for r in accepted for v in r["variants"])
    linked = Counter(v["phenomenon"] for r in accepted for v in r["variants"] if v["type"] == "minimal_edit"
                     and sum(u["variant_id"] == v["id"] for u in r["units"]) == 1)
    auto = any(x["review"].get("annotator_kind") == "automatic" for r in accepted
               for x in [r, *r["variants"], *r["units"]])
    missing = []
    if len({r["source_image_id"] for r in accepted}) < 2:
        missing.append("at least two verified source images required")
    if not linked:
        missing.append("shared verified minimal edits with exactly one linked unit required for N1/N2")
    if not variants["paraphrase"]:
        missing.append("verified paraphrases required for shared N2/N3 exposure")
    if auto and training_audit is None:
        missing.append("automatic labels require real human spot-check bound to released samples SHA-256")
    report = {"schema_version": "fgir-semantic-train-release-v1", "data_kind": source_audit["data_kind"],
        "status": "BLOCKED" if missing else "PENDING_RELEASE_VALIDATION", "missing": missing,
        "input_sha256": file_digest(samples), "source_manifest_sha256": context["manifest_sha256"],
        "input_count": len(rows), "accepted_count": len(accepted), "excluded_count": len(excluded),
        "variant_types": dict(variants), "linked_edit_phenomena": dict(linked),
        "exclusions": [{k: v for k, v in item.items() if k != "record"} for item in excluded],
        "digest_contract": "semantic_dataset_sha256 = SHA-256 of exact immutable samples.jsonl bytes; release.json binds all members",
        "review_notice": "Identity fields are attestations. Export cannot authenticate humans or certify image semantics."}
    if check_only:
        return report
    if missing:
        raise ValueError("verified train release blocked: " + "; ".join(missing))
    with new_directory(output) as target:
        write_jsonl(target / "samples.jsonl", accepted)
        audit = validate_semantics(target / "samples.jsonl", bundle, "train", data_root)
        spotcheck = verify_training_audit(training_audit, target / "samples.jsonl", accepted)
        write_jsonl(target / "excluded.jsonl", excluded)
        write_json(target / "audit.json", audit)
        if training_audit is not None:
            shutil.copyfile(training_audit, target / "training-audit.json")
        members = [p.name for p in target.iterdir() if p.is_file()]
        report.update(status="RELEASED", semantic_dataset_sha256=file_digest(target / "samples.jsonl"),
                      training_spotcheck=spotcheck, files={name: file_digest(target / name) for name in sorted(members)})
        write_json(target / "release.json", report)
    return {"output": str(output), **report}
