"""Publish the nine actually viewed direction cases, with assistant identities.

The contact sheet and its source images were inspected on 2026-10-29. Explicit
decisions below are authored visual judgments, not rule-inferred truth labels.
"""
import copy
from pathlib import Path
import re
from collections import Counter

from fgir.data import file_digest
from fgir.files import new_directory, read_jsonl, write_json, write_jsonl
from fgir.semantic_data import validate_semantics
from fgir.semantic_generation import COLOR_WORDS, SIZE_WORDS, EVENT_LOCATION
from fgir.semantic_review import render_semantics


DECISIONS = {
    "2434006663_207a284cec": ("supported", "accept", "The black dog is ahead, running left toward the camera; the brown dog is behind it on the sand, facing and pursuing the black dog. The reversed pursuer assignment contradicts this visible arrangement and motion."),
    "2874984466_1aafec2c9f": ("supported", "accept", "The sheep runs behind and toward the black-and-white dog; the dog is stretched out moving away to the right. Reversing these distinct animal roles contradicts the visible pursuit."),
    "3532098999_4e07a0a17e": ("uncertain", "uncertain", "Three dogs are visible. The caption does not independently establish which dog is the little dog and which is the Chihuahua; breed/identity mapping and pursuit remain uncertain."),
    "1067790824_f3cc97239b": ("uncertain", "uncertain", "A woolly black-and-white dog follows a short-coated brown dog on sand. The second animal's exact Doberman identity is not independently confirmed here, so the whole caption and reverse remain withheld."),
    "1095590286_c654f7e5a9": ("supported", "exclude", "Two dogs run together. 'A dog chases another dog' and its swapped indefinite referents do not distinguish the two visible identities; both express the same existential proposition. This is not a direction contrast."),
    "1799188614_b5189728ba": ("supported", "accept", "A small child advances toward the gull ahead of him on the beach; his body and arms face the bird, and the bird is ahead toward the shoreline. The gull is not visibly pursuing the child in the reversed direction."),
    "2261257940_449b6e6c91": ("supported", "accept", "The black dog is in front running left through snow; the brown dog runs immediately behind, facing its hindquarters. The source color-role order is visible and the reversed pursuit is contradicted."),
    "2271890493_da441718ba": ("supported", "accept", "The large white dog is behind the small gray dog on sand, with its raised front paw near the smaller dog's back. Both face right and the smaller dog leads; reversing their size-specific chase roles contradicts the image."),
    "2309327462_82a24538d4": ("supported", "exclude", "A rear dog runs toward a leading dog, but both caption roles are only 'a dog' and 'another dog'. Swapping these unbound indefinite roles preserves the proposition; no image-specific role contrast is expressed."),
}


def main():
    evidence = Path("artifacts/assistant-repair-20261029-v1/direction-contact-sheet.jpg")
    all_decisions = []
    for split in ("val", "train"):
        source = Path(f"data/semantic/{split}-direction-supplement-v1")
        target = Path(f"data/semantic/{split}-direction-assistant-reviewed-v1")
        rows = read_jsonl(source / "samples.work.jsonl")
        screened, excluded, decisions = [], [], []
        for row in rows:
            original = copy.deepcopy(row)
            label, decision, reason = DECISIONS[row["source_image_id"]]
            sha = row["review"]["image_sha256"]
            assert file_digest(Path("data/images") / f"{row['source_image_id']}.jpg") == sha
            row["source_visual_label"] = label
            for item in [row, *row["variants"], *row["units"]]:
                item["review"] = {"status":"annotated", "annotator":"Codex visual review, 2026-10-29 (single assistant)",
                    "annotator_kind":"assistant", "image_sha256":sha, "image_evidence":reason,
                    "notes":"Supplementary assistant judgment; no independent human review.",
                    "previous_review":copy.deepcopy(item["review"]), "disputes":[]}
            for variant in row["variants"]:
                variant["visual_label"] = "contradicted" if decision == "accept" else "uncertain"
                variant["naturalness"] = "acceptable"
                variant["assistant_assessment"] = {"decision":decision, "reason":reason,
                    "actual_semantic_relation":"equivalent" if decision == "exclude" else "changed"}
            for unit in row["units"]:
                unit["assistant_assessment"] = {"decision":decision, "reason":reason,
                    "caption_word_fraction":1.0, "whole_caption_component":True,
                    "notice":"Full-caption clause; no evidence of a benefit from fine-grained supervision."}
            # Complete only this restricted simple caption parsing, visibly
            # attributed to the assistant; no retrospective changes to LM parses.
            for entity in row["entities"]:
                lo, hi = entity["span"]
                for kind, words in (("color",COLOR_WORDS), ("size",SIZE_WORDS)):
                    for word in words:
                        for match in re.finditer(r"\b"+re.escape(word)+r"\b", row["text"][lo:hi], re.I):
                            entity["attributes"].append({"entity_id":entity["id"], "name":kind,
                                "value":match[0], "span":[lo+match.start(),lo+match.end()]})
            loc = EVENT_LOCATION.search(row["text"].rstrip(" ."))
            if loc:
                end = len(row["text"].rstrip(" ."))
                start = row["text"].rfind(" ",loc.start()+1,end)+1
                row["entities"].append({"id":"e3", "head":row["text"][start:end], "span":[start,end], "attributes":[]})
                pred = re.search(r"\S+",row["text"][loc.start():end])
                p0,p1 = loc.start()+pred.start(),loc.start()+pred.end()
                for i, subject in enumerate(("e1","e2"),2):
                    row["relations"].append({"id":f"r{i}", "subject":subject, "object":"e3",
                        "predicate":row["text"][p0:p1], "span":[p0,p1]})
            row["assistant_assessment"] = {"parse_complete":decision == "accept", "reviewer_kind":"assistant",
                "parse_scope":"Only this simple two-participant caption, attributes and explicit event location checked; no independent gold certification.",
                "source_input_sha256":file_digest(source / "samples.work.jsonl")}
            record = {"sample_id":row["sample_id"], "split":split, "source_visual_label":label,
                "decision":decision, "reason":reason, "reviewer_kind":"assistant", "independent_review":False,
                "image_sha256":sha, "contact_sheet_sha256":file_digest(evidence)}
            decisions.append(record)
            if decision == "accept":
                screened.append(copy.deepcopy(row))
            else:
                excluded.append({**record, "original":original})
        with new_directory(target) as staging:
            write_jsonl(staging / "samples.work.jsonl",rows)
            write_jsonl(staging / "samples.assistant-screened.jsonl",screened)
            write_jsonl(staging / "assistant-decisions.jsonl",decisions)
            write_jsonl(staging / "exclusions.jsonl",excluded)
            audit = validate_semantics(staging / "samples.work.jsonl", "data/prepared/flickr8k-v1", "draft", "data")
            validate_semantics(staging / "samples.assistant-screened.jsonl", "data/prepared/flickr8k-v1", "draft", "data")
            write_json(staging / "review-summary.json", {"source_count":len(rows), "screened_source_count":len(screened),
                "screened_direction_count":len(screened), "human_gold_count":0, "independent_review":False,
                "decisions":dict(Counter(d["decision"] for d in decisions)), "audit":audit,
                "files":{p.name:file_digest(p) for p in staging.iterdir() if p.is_file()}})
        render_semantics(target / "samples.work.jsonl", "data/prepared/flickr8k-v1", "data",
                         f"artifacts/semantic-{split}-direction-assistant-reviewed-v1")
        all_decisions.extend(decisions)
    write_jsonl("docs/reports/assistant-review-20261029/direction-decisions-v1.jsonl",all_decisions)
    print(Counter(d["decision"] for d in all_decisions))


if __name__ == "__main__":
    main()
