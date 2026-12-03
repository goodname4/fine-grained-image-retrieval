"""Preserve pre-review model parses separately from human semantic gold."""
from pathlib import Path
import hashlib

from .data import file_digest
from .files import new_directory, read_json, read_jsonl, write_json
from .semantic_data import digest, parsing_sets


def verify_generation_components(generation, samples):
    """Bind a composite to real untouched pre-review component bytes."""
    components = generation.get("components")
    if not isinstance(components,list) or not components:
        raise ValueError("composite generation components must be a nonempty list")
    merged,raw = [],[]
    for component in components:
        directory = Path(component["directory"])
        for name,key in (("samples.work.jsonl","samples_sha256"),("generation.json","generation_sha256"),
                         ("receipt.json","receipt_sha256"),("raw-outputs.jsonl","raw_outputs_sha256")):
            digest(component.get(key),key)
            if file_digest(directory / name) != component[key]:
                raise ValueError(f"composite component digest mismatch: {name}")
        metadata = read_json(directory / "generation.json")
        receipt = read_json(directory / "receipt.json")
        if metadata.get("samples_sha256") != component["samples_sha256"] or receipt.get("samples_sha256") != component["samples_sha256"]:
            raise ValueError("composite requires untouched component samples")
        if metadata["generator"] != component["generator"] or any(metadata["generator"].get(k) != generation["generator"].get(k) for k in ("weights_sha256","prompt_sha256")):
            raise ValueError("composite generator weight/prompt identity mismatch")
        rows = read_jsonl(directory / "samples.work.jsonl")
        if component.get("sample_ids") != [r["sample_id"] for r in rows]:
            raise ValueError("composite component sample IDs mismatch")
        merged.extend(rows)
        raw.extend(read_jsonl(directory / "raw-outputs.jsonl"))
    if len({r["sample_id"] for r in merged}) != len(merged) or merged != read_jsonl(samples):
        raise ValueError("composite samples differ from untouched generation components")
    if raw != read_jsonl(Path(samples).parent / "raw-outputs.jsonl"):
        raise ValueError("composite raw outputs differ from generation components")
    return components


def export_generation_parsing(samples, output):
    samples = Path(samples)
    generation = read_json(samples.parent / "generation.json")
    receipt = read_json(samples.parent / "receipt.json")
    actual = file_digest(samples)
    if generation.get("samples_sha256") != actual or receipt.get("samples_sha256") != actual:
        raise ValueError("parser export requires untouched generator output, never edited human gold")
    generator = generation["generator"]
    if generator.get("name") in ("human", "source-only"):
        raise ValueError("parser predictions must originate in an actual language generator")
    for key in ("weights_sha256", "prompt_sha256"):
        digest(generator.get(key), key)
    rows = read_jsonl(samples)
    predictions = []
    for row in rows:
        parsing = {"entities": row["entities"], "relations": row["relations"]}
        parsing_sets(parsing, row["text"], "prediction parsing")
        predictions.append({"sample_id": row["sample_id"], "source_image_id": row["source_image_id"],
            "source_query_id": row["source_query_id"], "split": row["split"],
            "text_sha256": hashlib.sha256(row["text"].encode()).hexdigest(), "parsing": parsing})
    result = {"schema_version": "fgir-semantic-parsing-predictions-v1", "data_kind": receipt["audit"]["data_kind"],
        "source_manifest_sha256": receipt["audit"]["source_manifest_sha256"], "generator": generator,
        "origin": "immutable local generation before human correction; not copied from frozen gold",
        "generation_samples_sha256": actual, "generation_receipt_sha256": file_digest(samples.parent / "receipt.json"),
        "raw_outputs_sha256": file_digest(samples.parent / "raw-outputs.jsonl"),
        "source_snapshot_sha256": generation.get("source_snapshot_sha256"), "predictions": predictions}
    if "components" in generation:
        result["generation_components"] = verify_generation_components(generation,samples)
    with new_directory(output) as target:
        write_json(target / "predictions.json", result)
    return {"output": str(output), "sample_count": len(predictions),
            "predictions_sha256": file_digest(Path(output) / "predictions.json")}


def load_parsing_predictions(path, gold, manifest_sha256, data_kind):
    payload = read_json(path)
    if (payload.get("schema_version") != "fgir-semantic-parsing-predictions-v1"
            or payload.get("data_kind") != data_kind or payload.get("source_manifest_sha256") != manifest_sha256):
        raise ValueError("parser prediction source/data kind mismatch")
    for key in ("generation_samples_sha256", "generation_receipt_sha256", "raw_outputs_sha256"):
        digest(payload.get(key), key)
    generator = payload.get("generator")
    if not isinstance(generator, dict) or generator.get("name") in (None, "human", "source-only"):
        raise ValueError("parser generator provenance missing")
    for key in ("weights_sha256", "prompt_sha256"):
        digest(generator.get(key), key)
    items = payload.get("predictions")
    if not isinstance(items, list) or any(not isinstance(p, dict) or not isinstance(p.get("sample_id"), str) for p in items):
        raise ValueError("invalid parser predictions")
    by_id = {p["sample_id"]: p for p in items}
    if len(by_id) != len(items):
        raise ValueError("duplicate parser sample IDs")
    selected = {}
    for row in gold:
        prediction = by_id.get(row["sample_id"])
        if (prediction is None or any(prediction.get(k) != row[k] for k in ("source_image_id", "source_query_id", "split"))
                or prediction.get("text_sha256") != hashlib.sha256(row["text"].encode()).hexdigest()):
            raise ValueError("parser predictions do not cover or bind frozen source captions")
        parsing_sets(prediction.get("parsing"), row["text"], "prediction parsing")
        selected[row["sample_id"]] = prediction["parsing"]
    return selected, {"file_sha256": file_digest(path), **{k: v for k, v in payload.items() if k != "predictions"}}
