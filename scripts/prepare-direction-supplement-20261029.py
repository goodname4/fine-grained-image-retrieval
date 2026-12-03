"""Prepare split-preserving rule-only direction candidates, never visual labels.

Select at most six new images per split in original query-ID order, using an
explicit linguistic layout predicate before any image review or model score.
These supplemental records do not replace the original 30 val assignments.
"""
import copy
import argparse
import random
import re
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory, read_jsonl, write_json, write_jsonl
from fgir.semantic_data import source_context, validate_semantics, verify_source_image
from fgir.semantic_generation import ANIMATE_NOUNS, EVENT_LOCATION, STOPWORDS, VERBISH, AUX, build_variants
from fgir.semantic_review import render_semantics


def nominal(phrase):
    words = phrase.casefold().split()
    if not words or words[-1] not in ANIMATE_NOUNS:
        return False
    return not any(w in (STOPWORDS - {"a", "an", "the", "another", "one"}) | VERBISH | AUX |
                   {"toy", "statue", "photo", "picture", "drawing"} for w in words[:-1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("all", "val", "train"), default="all")
    args = parser.parse_args()
    context = source_context("data/prepared/flickr8k-v1")
    current = [*read_jsonl("data/semantic/pilot-val-candidates-v2/samples.work.jsonl"),
               *read_jsonl("data/semantic/train-candidates-v1/samples.work.jsonl")]
    excluded_images = {r["source_image_id"] for r in current}
    for split in (("val", "train") if args.split == "all" else (args.split,)):
        target = Path(f"data/semantic/{split}-direction-supplement-v1")
        if target.exists():
            raise ValueError(f"output exists: {target}")
        selected, attempts, seen = [], [], set()
        pairs = sorted((p for p in context["pairs"].values() if p["split"] == split), key=lambda r: r["query_id"])
        for pair in pairs:
            m = re.fullmatch(r"(.+?) ((?:is )?(?:chasing|following)|chases|follows) (.+?)(?:\s*\.)?", pair["text"])
            if not m:
                continue
            reason = None
            subject, predicate, obj = m.groups()
            loc = EVENT_LOCATION.search(" " + obj)
            if loc:
                obj = (" " + obj)[:loc.start()].strip()
            if pair["image_id"] in excluded_images or pair["image_id"] in seen:
                reason = "existing source group or earlier selected caption for this image"
            elif not nominal(subject) or not nominal(obj):
                reason = "outside conservative simple singular-animate NP layout"
            elif len(selected) >= 6:
                reason = "predeclared six-image per-split limit"
            if reason:
                attempts.append({"query_id": pair["query_id"], "reason": reason})
                continue
            text = pair["text"]
            p0, p1 = m.span(2)
            o0 = m.start(3)
            entities = [{"id": "e1", "head": subject, "span": [0,len(subject)], "attributes": []},
                        {"id": "e2", "head": obj, "span": [o0,o0+len(obj)], "attributes": []}]
            relations = [{"id": "r1", "subject": "e1", "object": "e2", "predicate": predicate, "span": [p0,p1]}]
            variants, units, _ = build_variants(text, entities, relations, "", random.Random(42))
            variants = [v for v in variants if v["id"] == "v-direction"]
            if not variants:
                attempts.append({"query_id": pair["query_id"], "reason": "direction builder declined layout"})
                continue
            sha = verify_source_image(context, pair["image_id"], "data")
            review = {"status": "draft", "image_sha256": sha, "disputes": []}
            for item in variants + units:
                item["review"] = copy.deepcopy(review)
            i = len(selected)
            row = {"schema_version": "fgir-semantic-v1", "sample_id": f"semantic:{pair['query_id']}",
                "group_id": pair["image_id"], "scene_group_id": context["scenes"][pair["image_id"]],
                "source_image_id": pair["image_id"], "source_query_id": pair["query_id"], "split": split,
                "text": text, "source_visual_label": "uncertain", "entities": entities, "relations": relations,
                "variants": variants, "units": units, "assigned_to": "ABCD"[i % 4],
                "independent_reviewer": {"A":"B", "B":"A", "C":"D", "D":"C"}["ABCD"[i % 4]],
                "provenance": {"source_manifest_sha256": context["manifest_sha256"],
                    "generator": {"name":"source-only", "weights_sha256":None, "prompt_sha256":None},
                    "candidate_builder": {"kind":"deterministic-rules-no-model", "script_sha256":file_digest(__file__),
                        "rules_sha256":file_digest("src/fgir/semantic_generation.py")},
                    "seed":42, "code_revision":"20261029-direction-supplement-v1"}, "review":review}
            selected.append(row)
            seen.add(pair["image_id"])
        if not selected:
            raise ValueError(f"no eligible {split} candidates; do not fabricate coverage")
        with new_directory(target) as staging:
            write_jsonl(staging / "samples.work.jsonl", selected)
            write_jsonl(staging / "selection-exclusions.jsonl", attempts)
            audit = validate_semantics(staging / "samples.work.jsonl", "data/prepared/flickr8k-v1", "draft", "data")
            write_json(staging / "selection.json", {"split":split, "audit":audit,
                "selection_rule":"original query-ID ascending; first eligible caption per new image; at most six; singular animate simple NPs, asymmetric chase/follow; optional whitelisted event location; no image or score selection",
                "no_test_selection":True, "replaces_original_pilot":False,
                "notice":"Rule-only proposals, not LM predictions or visual truth. All labels draft/uncertain."})
        render_semantics(target / "samples.work.jsonl", "data/prepared/flickr8k-v1", "data",
                         f"artifacts/semantic-{split}-direction-supplement-v1")
        print(split, [(r["source_image_id"],r["text"],r["variants"][0]["text"]) for r in selected])


if __name__ == "__main__":
    main()
