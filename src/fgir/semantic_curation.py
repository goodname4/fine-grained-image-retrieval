"""Anchored assistant parsing proposals with explicit historical reference migration.

This is a text annotation compiler, not a visual verifier or model predictor.
It cannot create human attestations. Ambiguous repeated phrases require an
explicit one-based @occurrence suffix in the authored plan.
"""
import copy
import re
from pathlib import Path

from .semantic_data import normalized, parsing_sets


def load_parse_plans(path):
    """Read auditable authored text: key | entities(attrs) | s~predicate~o | questions."""
    plans = {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(),1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        columns = [c.strip() for c in line.split("|")]
        if len(columns) not in (3,4) or columns[0] in plans:
            raise ValueError(f"invalid/duplicate authored plan at line {number}")
        entities = []
        for item in columns[1].split(";"):
            head, separator, attributes = item.strip().partition("(")
            spec = [head.strip()]
            if separator:
                if not attributes.endswith(")"):
                    raise ValueError(f"unterminated attributes at line {number}")
                for attribute in attributes[:-1].split("&"):
                    name, separator, phrase = attribute.partition("=")
                    if not separator:
                        raise ValueError(f"missing attribute value at line {number}")
                    spec.append([name.strip(),phrase.strip()])
            entities.append(spec)
        relations = []
        for item in columns[2].split(";"):
            if item.strip():
                subject,predicate,obj = [s.strip() for s in item.split("~")]
                relations.append([int(subject),predicate,int(obj)])
        plans[columns[0]] = {"entities":entities,"relations":relations,
            "questions":[columns[3]] if len(columns) == 4 and columns[3] else []}
    return plans


def phrase_span(text, phrase):
    if not isinstance(phrase, str) or not phrase:
        raise ValueError("nonempty authored phrase required")
    raw, marker, number = phrase.rpartition("@")
    occurrence = int(number) if marker and number.isdigit() else None
    needle = raw if occurrence is not None else phrase
    hits = list(re.finditer(r"(?<![\w-])"+re.escape(needle)+r"(?![\w-])", text, re.I))
    if occurrence is None and len(hits) != 1:
        raise ValueError(f"authored phrase must have a unique anchor: {phrase!r}")
    if occurrence is not None and not 1 <= occurrence <= len(hits):
        raise ValueError(f"authored occurrence out of range: {phrase!r}")
    hit = hits[occurrence-1 if occurrence else 0]
    return [hit.start(),hit.end()]


def compile_parsing(text, plan):
    entities, relations = [], []
    for i, spec in enumerate(plan["entities"], 1):
        span = phrase_span(text,spec[0])
        entity = {"id":f"e{i}","head":text[slice(*span)],"span":span,"attributes":[]}
        for name, phrase in spec[1:]:
            hit = phrase_span(text,phrase)
            entity["attributes"].append({"entity_id":entity["id"],"name":name,"value":text[slice(*hit)],"span":hit})
        entities.append(entity)
    for i, (subject, predicate, obj) in enumerate(plan.get("relations", []),1):
        if type(subject) is not int or type(obj) is not int or not 1 <= subject <= len(entities) or not 1 <= obj <= len(entities):
            raise ValueError("authored relation references missing entity")
        span = phrase_span(text,predicate)
        relations.append({"id":f"r{i}","subject":f"e{subject}","object":f"e{obj}","predicate":text[slice(*span)],"span":span})
    parsing = {"entities":entities,"relations":relations}
    parsing_sets(parsing,text,"assistant authored parsing")
    return parsing


def revise_record_parsing(original, plan, plan_sha256):
    """Preserve labels/edits/reviews; publish new parses and trace every changed ID.

    An obsolete reference with no unique textual correspondence is explicitly
    scoped to sentence or the component's anchored new mentions. This never
    certifies a previously rejected candidate or inherits a human review.
    """
    if any(item["review"].get("annotator_kind") != "assistant" for item in
           [original,*original["variants"],*original["units"]]):
        raise ValueError("this assistant revision path requires assistant work, never human gold")
    row = copy.deepcopy(original)
    parsing = compile_parsing(row["text"],plan)
    old_entities = {e["id"]:e for e in row["entities"]}
    old_relations = {r["id"]:r for r in row["relations"]}
    mapping, resolutions = {}, {}
    for old_id, old in old_entities.items():
        candidates = [e for e in parsing["entities"] if e["span"] == old["span"]]
        policy = "exact_span"
        if not candidates:
            candidates = [e for e in parsing["entities"] if
                (e["span"][0] <= old["span"][0] < old["span"][1] <= e["span"][1]) or
                (old["span"][0] <= e["span"][0] < e["span"][1] <= old["span"][1])]
            policy = "unique_containment"
        if len(candidates) != 1:
            candidates = [e for e in parsing["entities"] if any(a["span"] == old["span"] for a in e["attributes"])]
            policy = "unique_attribute_owner"
        mapping[old_id] = candidates[0]["id"] if len(candidates) == 1 else None
        resolutions[old_id] = policy if mapping[old_id] else "no_unique_correspondence"
    for old_id, old in old_relations.items():
        candidates = [r for r in parsing["relations"] if r["subject"] == mapping.get(old["subject"])
            and r["object"] == mapping.get(old["object"])
            and (r["span"] == old["span"] or normalized(r["predicate"]) == normalized(old["predicate"]))]
        mapping[old_id] = candidates[0]["id"] if len(candidates) == 1 else None
        resolutions[old_id] = "same_arguments_and_predicate" if mapping[old_id] else "no_unique_correspondence"
    previous_references = {"variant_targets":{v["id"]:v["target_unit_id"] for v in row["variants"]},
                           "edit_fields":{v["id"]:v["edit"]["field"] for v in row["variants"]},
                           "unit_entities":{u["id"]:u["entity_ids"] for u in row["units"]}}
    fallbacks = []
    for variant in row["variants"]:
        old_target = variant["target_unit_id"]
        variant["target_unit_id"] = "sentence" if old_target == "sentence" else mapping.get(old_target) or "sentence"
        if variant["type"] == "minimal_edit":
            variant["edit"]["field"] = f"{variant['target_unit_id']}.{variant['phenomenon']}"
        if old_target != "sentence" and not mapping.get(old_target):
            fallbacks.append({"item_id":variant["id"],"old_reference":old_target,"new_reference":"sentence",
                              "reason":"no unique correspondence; source-negative content/validity still requires review"})
    for unit in row["units"]:
        refs = {mapping[x] for x in unit["entity_ids"] if mapping.get(x)}
        a,b = unit["span"]
        refs.update(e["id"] for e in parsing["entities"] if any(a <= at["span"][0] < at["span"][1] <= b for at in e["attributes"]))
        if not refs:
            refs = {e["id"] for e in parsing["entities"] if a <= e["span"][0] < e["span"][1] <= b}
            fallbacks.append({"item_id":unit["id"],"reason":"relinked to new mentions within the original component span"})
        if not refs:
            # An invalid old fragment is retained in historical evidence and
            # excluded from this proposal rather than given a fabricated owner.
            fallbacks.append({"item_id":unit["id"],"reason":"withheld component: no new entity in anchored fragment","previous_unit":copy.deepcopy(unit)})
        unit["entity_ids"] = sorted(refs)
    row["units"] = [u for u in row["units"] if u["entity_ids"]]
    row.update(parsing)
    row["assistant_parsing_revision"] = {"reviewer_kind":"assistant","method":"authored-text-parse-proposal",
        "plan_sha256":plan_sha256,"text_proposal_completed":True,"visual_gold_certified":False,
        "previous_parsing":{"entities":original["entities"],"relations":original["relations"]},
        "previous_references":previous_references,"old_to_new_ids":mapping,"mapping_policy":resolutions,
        "reference_fallbacks":fallbacks,"questions_for_human":plan.get("questions",[]),
        "previous_assessment":copy.deepcopy(original.get("assistant_assessment")),
        "notice":"Caption-only parsing revision. Existing visual judgments unchanged. Not an independent image review or model prediction."}
    row.setdefault("assistant_assessment",{}).update(parse_complete=True,
        parse_completion_scope="assistant-authored caption text only; image truth, attachment and coreference require human review",
        human_parse_verified=False)
    return row
