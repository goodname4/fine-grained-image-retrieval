"""Prepare source-only parser tasks and separate draft direction review cohorts."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

from fgir.data import file_digest
from fgir.files import new_directory, read_json, read_jsonl, write_json, write_jsonl
from fgir.semantic_data import source_context, validate_record, verify_source_image
from fgir.semantic_evaluation import load_semantic_protocol
from fgir.semantic_generation import ANIMATE_NOUNS
from fgir.semantic_parsing import export_generation_parsing, load_parsing_predictions
from fgir.semantic_review import render_semantics


BUNDLE = Path("data/prepared/flickr8k-v1")
DATA = Path("data")
PILOT = Path("artifacts/c-v2/released-pilot-20261201-v1")
FROZEN_TEST = Path("data/semantic/frozen-test-20261201-v1/protocol.json")
OLD_TEST = Path("data/annotations/fine-v1/annotations.work.jsonl")
TEST_HANDLED = PILOT / "formal-test-tasks-draft-v1/samples.work.jsonl"
TRAIN_HANDLED = (
    Path("data/semantic/train-verified-v1/samples.jsonl"),
    Path("data/semantic/train-candidates-v4/samples.work.jsonl"),
    Path("data/semantic/train-direction-supplement-v1/samples.work.jsonl"),
)
REVIEWER = {"A": "B", "B": "A", "C": "D", "D": "C"}
SEED = 42
CAPACITY = {"train": 30, "test": 20}
ROLE_CAPACITY = {"train": 10, "test": 7}
ACTION = re.compile(r"^(.+?) ((?:(?:is )?(?:chasing|following|pushing|pulling|leading)|chases|follows|pushes|pulls|leads)) (.+)$", re.I)
ROLE_HEADS = ANIMATE_NOUNS | {"baby", "toddler", "kid", "puppy", "deer", "wolf", "goat", "pup"}
EVENT_ADJUNCT = re.compile(r"\s+(?:(?:across|through|around|along|up|down|at)\s+(?:an? |the )?"
                            r"|(?:in|on)\s+(?:an? |the )?)(?:[a-z-]+ ){0,3}"
                            r"(?:grass|sand|snow|field|beach|pen|enclosure|water|park|path|road|street|"
                            r"yard|grounds|dirt|stairs|hill|slope|pole|trail)\b", re.I)
INVERSE = {"in front of": "behind", "behind": "in front of", "to the left of": "to the right of",
           "to the right of": "to the left of", "on the left of": "on the right of",
           "on the right of": "on the left of", "above": "below", "below": "above"}
SPATIAL = re.compile(r"\b(?:" + "|".join(INVERSE) + r")\b", re.I)
WORD = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)?")
HEADS = ANIMATE_NOUNS | set("""men women boys girls children people dogs puppies horses cats player players
    swimmer runner cyclist rider skier skateboarder soldier officer police crowd baby toddler group team deer
    ball car cars truck trucks bus bicycle bike bikes motorcycle scooter vehicle stroller boat train fence
    railing rail wall tree trees bench table chair window door building house houses store sign net gate
    pole rock boulder mountain mountains hill statue fountain tent pool skateboard camera person""".split())
OBJECT_BOUNDARY = re.compile(r"[,.;!?]|\s+(?:and|while|with|near|at|on|into|beside|next|who|that|where)\s", re.I)


def order_key(*parts):
    return sha256("|".join(map(str, (SEED, *parts))).encode()).hexdigest()


def anchor(identifier, word):
    return {"id": identifier, "head": word.group(), "span": list(word.span()), "attributes": []}


def role_phrase(value):
    return re.sub(r"^(?:the other|an?|the|one|another|other)\s+", "", " ".join(value.lower().split()))


def action_variant(caption, split):
    action = ACTION.fullmatch(caption)
    if not action:
        return None
    subj, predicate, tail = action.groups()
    location = EVENT_ADJUNCT.search(tail.rstrip(" .!?"))
    if split == "train" and not location:
        return None
    end = action.start(3) + (location.start() if location else len(tail.rstrip(" .!?")))
    obj = caption[action.start(3):end]
    if not obj or role_phrase(subj) == role_phrase(obj):
        return None
    if any(re.search(r"[,.;!?]|\b(?:two|three|and|or|who|that|while|toy|photo|drawing|statue)\b", value, re.I)
           for value in (subj, obj)):
        return None
    left = [word for word in WORD.finditer(caption, 0, len(subj)) if word.group().lower() in ROLE_HEADS]
    right = [word for word in WORD.finditer(caption, action.start(3), end) if word.group().lower() in ROLE_HEADS]
    if len(left) != 1 or len(right) != 1:
        return None
    for suffix in (caption[left[0].end():len(subj)].strip(), caption[right[0].end():end].strip()):
        if suffix and not re.fullmatch(r"(?:in|with|wearing|dressed in) [a-z -]+", suffix, re.I):
            return None
    after = (obj[0].upper() if caption[0].isupper() else obj[0].lower()) + obj[1:] + f" {predicate} " + subj[0].lower() + subj[1:]
    entities = [anchor("e1", left[0]), anchor("e2", right[0])]
    relation = {"id": "r1", "subject": "e1", "object": "e2", "predicate": predicate, "span": list(action.span(2))}
    variant = {"id": "v-direction", "type": "minimal_edit", "text": after + caption[end:], "target_unit_id": "r1",
               "phenomenon": "relation_direction", "semantic_relation": "changed", "visual_label": "uncertain",
               "naturalness": "uncertain", "edit": {"field": "r1.direction", "span": [0, end], "before": caption[:end], "after": after}}
    component = {"id": "u-direction", "type": "relation", "entity_ids": ["e1", "e2"], "variant_id": "v-direction",
                 "span": [0, end], "text": caption[:end], "foil": after}
    return "role_swap", entities, relation, variant, component


def direction_variant(caption, split):
    """Return at most one reversible edit whose component retains both endpoints."""
    action = action_variant(caption, split)
    if action:
        return action

    predicate = SPATIAL.search(caption)
    if predicate is None or re.search(r"\bfrom\s+$", caption[:predicate.start()], re.I):
        return None
    prefix = caption[:predicate.start()]
    if re.search(r"[.;!?]|\b(?:and|while|which|who)\b", prefix, re.I):
        return None
    left = [word for word in WORD.finditer(prefix) if word.group().lower() in HEADS]
    boundary = OBJECT_BOUNDARY.search(caption, predicate.end())
    tail_end = boundary.start() if boundary else len(caption)
    right = [word for word in WORD.finditer(caption, predicate.end(), tail_end) if word.group().lower() in HEADS]
    if len(left) != 1 or len(right) != 1 or left[0].group().lower() == right[0].group().lower():
        return None
    subject, obj = left[0], right[0]
    start, end = predicate.span()
    # An article alone is not enough to make the full sentence a component.
    omitted_prefix = re.sub(r"^(?:a|an|the)\s*", "", caption[:subject.start()].strip(), flags=re.I)
    if not WORD.search(omitted_prefix) and not WORD.search(caption[obj.end():]):
        return None
    entities = [anchor("e1", subject), anchor("e2", obj)]
    relation = {"id": "r1", "subject": "e1", "object": "e2", "predicate": predicate.group(), "span": [start, end]}
    replacement = INVERSE[predicate.group().lower()]
    variant = {"id": "v-direction", "type": "minimal_edit", "text": caption[:start] + replacement + caption[end:],
               "target_unit_id": "r1", "phenomenon": "relation_direction", "semantic_relation": "changed",
               "visual_label": "uncertain", "naturalness": "uncertain",
               "edit": {"field": "r1.direction", "span": [start, end], "before": predicate.group(), "after": replacement}}
    component = {"id": "u-direction", "type": "relation", "entity_ids": ["e1", "e2"], "variant_id": "v-direction",
                 "span": [subject.start(), obj.end()], "text": caption[subject.start():obj.end()],
                 "foil": caption[subject.start():start] + replacement + caption[end:obj.end()]}
    family = "lateral" if "left" in predicate.group().lower() or "right" in predicate.group().lower() else "depth_or_height"
    return family, entities, relation, variant, component


def prior_scenes(context, files, split):
    scenes = set()
    for path in files:
        for row in read_jsonl(path):
            image_id = row["source_image_id"]
            if image_id not in context["images"] or context["images"][image_id]["split"] != split:
                raise ValueError(f"Historical exclusions do not bind {split} sources: {path}")
            scenes.add(context["scenes"][image_id])
    return scenes


def prepare_directions(output, context, split, excluded):
    eligible = {}
    for pair in context["pairs"].values():
        if pair["split"] == split and (scene := context["scenes"][pair["image_id"]]) not in excluded:
            candidate = direction_variant(pair["text"], split)
            if candidate:
                eligible.setdefault(scene, []).append((pair, candidate))
    # Select by fixed hash, using each scene once. No visual or retrieval scores enter selection.
    ordered_scenes = sorted(eligible, key=lambda scene: order_key(split, scene))
    picked = []
    used = set()
    eligible_families = Counter()
    for scene in ordered_scenes:
        eligible[scene].sort(key=lambda item: order_key(split, item[0]["query_id"]))
        eligible_families.update({item[1][0] for item in eligible[scene]})
    for family, limit in (("role_swap", ROLE_CAPACITY[split]), ("lateral", 3), (None, CAPACITY[split])):
        remaining = min(limit, CAPACITY[split] - len(picked))
        for scene in ordered_scenes:
            if not remaining:
                break
            if scene in used:
                continue
            candidate = next((item for item in eligible[scene] if family is None or item[1][0] == family), None)
            if candidate:
                picked.append(candidate)
                used.add(scene)
                remaining -= 1
    if not picked:
        raise ValueError(f"No eligible {split} direction candidates.")
    rows = []
    for i, (pair, (family, entities, relation, variant, unit)) in enumerate(picked):
        image_id = pair["image_id"]
        review = {"status": "draft", "disputes": [], "image_sha256": verify_source_image(context, image_id, DATA)}
        role = "ABCD"[i % 4]
        row = {"schema_version": "fgir-semantic-v1", "sample_id": f"semantic:{pair['query_id']}",
               "source_query_id": pair["query_id"], "source_image_id": image_id, "group_id": image_id,
               "scene_group_id": context["scenes"][image_id], "split": split, "text": pair["text"],
               "source_visual_label": "uncertain", "entities": entities, "relations": [relation],
               "variants": [{**variant, "review": dict(review)}], "units": [{**unit, "review": dict(review)}],
               "review": review, "assigned_to": role, "independent_reviewer": REVIEWER[role],
               "provenance": {"source_manifest_sha256": context["manifest_sha256"], "seed": SEED,
                              "code_revision": file_digest(__file__), "generator": {"name": "source-only"},
                              "candidate_builder": {"kind": "deterministic-text-rules", "family": family}}}
        validate_record(row, context, "draft")
        rows.append(row)
    target = output / f"direction-{split}"
    target.mkdir()
    samples = target / "samples.work.jsonl"
    write_jsonl(samples, rows)
    audit = render_semantics(samples, BUNDLE, DATA, target / "review")
    return {"eligible_scenes": len(eligible), "excluded_scenes": len(excluded), "cap": CAPACITY[split],
            "sample_count": len(rows), "samples_sha256": file_digest(samples), "board": f"direction-{split}/review/board.html",
            "eligible_families": dict(sorted(eligible_families.items())),
            "families": dict(Counter(r["provenance"]["candidate_builder"]["family"] for r in rows)),
            "status": "WAITING_HUMAN", "image_bytes_checked": audit["image_bytes_checked"]}


def prepare_blind_parser(output):
    protocol, rows, _ = load_semantic_protocol(FROZEN_TEST)
    source = PILOT / "formal-test-local-candidates-v1/samples.work.jsonl"
    export = export_generation_parsing(source, output / "parser-reference")
    predictions, identity = load_parsing_predictions(output / "parser-reference/predictions.json", rows,
                                                       protocol["source_manifest_sha256"], "real")
    cohort = sorted(rows, key=lambda row: order_key("parser-blind", row["source_query_id"]))
    blind = output / "parser-blind"
    blind.mkdir()
    registry = {}
    tasks = []
    for i, row in enumerate(cohort):
        task_id = f"P{i + 1:02d}"
        role = "ABCD"[i % 4]
        tasks.append({"task_id": task_id, "caption": row["text"], "initial": role, "review": REVIEWER[role]})
        registry[task_id] = {key: row[key] for key in ("sample_id", "source_query_id", "source_image_id")}
    write_json(blind / "tasks.json", tasks)
    digest = file_digest(blind / "tasks.json")
    template = Path(__file__).with_name("parser-blind.html").read_text(encoding="utf-8")
    payload = json.dumps({"task_sha256": digest, "tasks": tasks}, ensure_ascii=True).replace("<", "\\u003c")
    (blind / "index.html").write_text(template.replace("__BLIND_TASKS__", payload), encoding="utf-8", newline="\n")
    write_json(output / "parser-reference/registry.json", {"task_sha256": digest, "frozen_test_sha256": file_digest(FROZEN_TEST),
                                                           "tasks": registry, "existing_prediction_identity": identity})
    exact = sum(all(predictions[row["sample_id"]][key] == row[key] for key in ("entities", "relations")) for row in rows)
    return {"sample_count": len(rows), "task_sha256": digest, "historical_prediction_count": export["sample_count"],
            "bound_prediction_count": len(predictions), "old_labels_exact_matches": exact,
            "status": "WAITING_HUMAN", "board": "parser-blind/index.html"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    context = source_context(BUNDLE)
    if context["data_kind"] != "real":
        raise ValueError("This supplement requires the real Flickr8k data.")
    test_history = (OLD_TEST, TEST_HANDLED, FROZEN_TEST.with_name("samples.jsonl"))
    historical = read_json(TEST_HANDLED.with_name("selection.json"))
    if file_digest(OLD_TEST) != historical["history_sha256"]:
        raise ValueError("Historical-test exclusion ledger changed.")
    with new_directory(args.output) as output:
        parser_receipt = prepare_blind_parser(output)
        train = prepare_directions(output, context, "train", prior_scenes(context, TRAIN_HANDLED, "train"))
        test = prepare_directions(output, context, "test", prior_scenes(context, test_history, "test"))
        receipt = {"schema_version": "fgir-nlp-completion-work-v1", "seed": SEED, "data_kind": "real",
                   "rules_sha256": file_digest(__file__), "source_manifest_sha256": context["manifest_sha256"],
                   "prior_inputs": {str(path): file_digest(path) for path in (*TRAIN_HANDLED, *test_history)},
                   "selection": "deterministic caption rules and seed-hashed scene order; one per scene; reserve role swaps (train up to 10, test up to 7), then up to three lateral cases, then fill; no model scores or visual filtering",
                   "parser": parser_receipt, "train": train, "test": test,
                   "history": "Previous standard Flickr8k test exposure remains. The supplement excludes the historical 100 draft scenes and the 100 later semantic task scenes, including all 56 frozen cases."}
        write_json(output / "receipt.json", receipt)
        print(json.dumps({key: receipt[key] for key in ("parser", "train", "test")}))


if __name__ == "__main__":
    main()
