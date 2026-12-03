"""B's generation pipeline tests: scripted backend, no model weights needed."""

import hashlib
import random
from pathlib import Path
import tempfile
import unittest

from fgir.data import file_digest
from fgir.files import read_json, read_jsonl, write_json, write_jsonl
from fgir.semantic_data import validate_semantics
from fgir.semantic_generation import GenerationBackend, LocalLmBackend, generate_semantics, parse_lines, build_variants, lexicon_attributes, _find_entity
from fgir.semantic_train import prepare_semantic_train, export_semantic_train
from fgir.semantic_parsing import export_generation_parsing, load_parsing_predictions

CAPTION = "A man in a red shirt walks a black dog."
PROMPTS = {"schema_version": "fgir-semantic-generation-prompts-v1",
           "parse": {"system": "Parse this caption.", "examples": [], "max_new_tokens": 200},
           "paraphrase": {"system": "Rewrite this caption.", "examples": [], "max_new_tokens": 96}}


class ScriptedBackend:
    name = "scripted-test-backend"

    def __init__(self):
        self.weights_sha256 = hashlib.sha256(b"scripted test backend, no real weights").hexdigest()
        self.parses = {}
        self.paraphrases = {}

    def generate(self, messages, max_new_tokens, seed):
        caption = messages[-1]["content"]
        if "Rewrite" in messages[0]["content"]:
            return self.paraphrases.get(caption, "")
        return self.parses.get(caption, "NOTHING")

    def provenance(self):
        return {"name": self.name, "weights_sha256": self.weights_sha256, "prompt_sha256": None}

    def describe(self):
        return {}


class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bundle = self.root / "source"
        self.data = self.root / "data"
        self._make_fixture()
        self.prompts_path = self.root / "prompts.json"
        write_json(self.prompts_path, PROMPTS)

    def _make_fixture(self):
        bundle, data = self.bundle, self.data
        bundle.mkdir(parents=True)
        (data / "images").mkdir(parents=True)
        captions = {"val-b": ["A black dog runs in a park."]}
        manifest = []
        for image_id, split in (("train-a", "train"), ("train-b", "train"), ("train-c", "train"),
                                ("val-a", "val"), ("val-b", "val"), ("test-a", "test")):
            image = data / "images" / f"{image_id}.ppm"
            image.write_bytes(b"P6\n2 1\n255\n\xff\x00\x00\x00\x00\xff")
            manifest.append({"image_id": image_id, "split": split, "path": f"images/{image_id}.ppm",
                             "captions": captions.get(image_id, [CAPTION])})
        write_jsonl(bundle / "manifest.jsonl", manifest)
        write_jsonl(bundle / "inventory.jsonl", [{"image_id": r["image_id"], "path": r["path"], "split": r["split"],
                    "file_sha256": file_digest(data / r["path"])} for r in manifest])
        write_json(bundle / "duplicate-review.json", {"pairs": []})
        names = ["manifest.jsonl", "inventory.jsonl", "duplicate-review.json"]
        for split in ("train", "val", "test"):
            (bundle / split).mkdir()
            name = f"{split}/pairs.jsonl"
            names.append(name)
            write_jsonl(bundle / name, [{"query_id": f"{r['image_id']}#0", "image_id": r["image_id"], "path": r["path"],
                                        "text": r["captions"][0], "split": split}
                                       for r in manifest if r["split"] == split])
        write_json(bundle / "dataset.json", {"schema_version": "fgir-dataset-v1", "data_kind": "synthetic",
                   "image_inventory_sha256": file_digest(bundle / "inventory.jsonl"),
                   "files": {n: file_digest(bundle / n) for n in names}})

    def _pilot_row(self, sample_id="semantic:val-a#0", image_id="val-a", query_id="val-a#0"):
        return {"schema_version": "fgir-semantic-v1", "sample_id": sample_id, "group_id": image_id,
                "scene_group_id": image_id, "source_image_id": image_id, "source_query_id": query_id, "split": "val",
                "text": CAPTION, "source_visual_label": "uncertain", "entities": [], "relations": [],
                "variants": [], "units": [], "assigned_to": "B", "independent_reviewer": "A",
                "provenance": {"source_manifest_sha256": file_digest(self.bundle / "manifest.jsonl"),
                               "generator": {"name": "source-only", "weights_sha256": None, "prompt_sha256": None},
                               "seed": 42, "code_revision": "pilot-fixture"},
                "review": {"status": "draft", "image_sha256": file_digest(self.data / "images/val-a.ppm"),
                           "disputes": []}}

    def _run(self, backend, rows=None, limit=None, seed=42):
        self._run_counter = getattr(self, "_run_counter", 0) + 1
        samples = self.root / "pilot.jsonl"
        write_jsonl(samples, rows if rows is not None else [self._pilot_row()])
        output = self.root / f"candidates-{self._run_counter}"
        result = generate_semantics(samples, self.bundle, self.data, output, backend, self.prompts_path,
                                    seed=seed, code_revision="test-revision", limit=limit)
        return samples, output, result

    def _good_backend(self):
        backend = ScriptedBackend()
        backend.parses[CAPTION] = ("ENTITY: man\nENTITY: dog\nATTRIBUTE: man | shirt_color | red\n"
                                   "ATTRIBUTE: dog | color | black\nRELATION: man | walks | dog")
        backend.paraphrases[CAPTION] = "A black dog is walked by a man in a red shirt."
        return backend

    def test_full_pipeline_yields_valid_draft_records(self):
        samples, output, result = self._run(self._good_backend())
        self.assertEqual(result["records"], 1)
        self.assertEqual((result["entities"], result["relations"], result["variants"], result["units"]), (2, 1, 5, 2))
        validate_semantics(output / "samples.work.jsonl", self.bundle, "draft", self.data)
        row = read_jsonl(output / "samples.work.jsonl")[0]
        self.assertEqual(row["assigned_to"], "B")
        self.assertEqual(row["review"]["status"], "draft")
        self.assertEqual(row["entities"][0], {"id": "e1", "head": "man", "span": [2, 5], "attributes": [
            {"name": "shirt_color", "value": "red", "span": [11, 14], "entity_id": "e1"}]})
        self.assertEqual(row["relations"][0], {"id": "r1", "subject": "e1", "object": "e2",
                                               "predicate": "walks", "span": [21, 26]})
        by_id = {v["id"]: v for v in row["variants"]}
        self.assertEqual(by_id["v-binding"]["text"], "A man in a black shirt walks a red dog.")
        self.assertEqual(by_id["v-direction"]["text"], "A black dog walks a man in a red shirt.")
        self.assertEqual(by_id["v-paraphrase"]["semantic_relation"], "equivalent")
        self.assertEqual(by_id["v-add-true"]["control_pair_id"], by_id["v-add-false"]["control_pair_id"])
        provenance = row["provenance"]["generator"]
        self.assertEqual(provenance["name"], ScriptedBackend.name)
        self.assertTrue(all(isinstance(provenance[k], str) and len(provenance[k]) == 64 for k in ("weights_sha256", "prompt_sha256")))

    def test_each_foil_corresponds_to_the_linked_single_edit(self):
        _, output, _ = self._run(self._good_backend())
        row = read_jsonl(output / "samples.work.jsonl")[0]
        variants = {v["id"]: v for v in row["variants"]}
        for unit in row["units"]:
            variant = variants[unit["variant_id"]]
            a, b = unit["span"]
            c, d = variant["edit"]["span"]
            self.assertLessEqual(a, c)
            self.assertLessEqual(d, b)
            self.assertEqual(CAPTION[a:c] + variant["edit"]["after"] + CAPTION[d:b], unit["foil"])
            self.assertEqual(CAPTION[:c] + variant["edit"]["after"] + CAPTION[d:], variant["text"])

    def test_garbage_ambiguous_and_missing_anchors_are_excluded_with_reasons(self):
        backend = ScriptedBackend()
        backend.parses[CAPTION] = ("ENTITY: man\nENTITY: dog\nENTITY: the\nENTITY: man\n"
                                   "ATTRIBUTE: man | shirt_color | green\nATTRIBUTE: unknown | color | red\n"
                                   "RELATION: man | sits | dog\nRELATION: with leaves | covers | lawn\n"
                                   "RELATION: man | walks | dog\nRELATION: red | dances | shirt")
        backend.paraphrases[CAPTION] = CAPTION  # identical: must be excluded
        _, output, result = self._run(backend)
        self.assertEqual(result["rejected_items"] > 0, True)
        rejects = read_jsonl(output / "rejections.jsonl")[0]["items"]
        reasons = " | ".join(f"{item['item']}: {item['reason']}" for item in rejects)
        self.assertIn("green", reasons)
        self.assertIn("unknown", reasons)
        self.assertIn("function word", reasons)
        self.assertIn("dances", reasons)
        self.assertIn("identical to the original caption", reasons)
        row = read_jsonl(output / "samples.work.jsonl")[0]
        self.assertNotIn("v-paraphrase", {v["id"] for v in row["variants"]})
        # The hallucinated predicate 'sits' is dropped, but the actual verb
        # 'walks' is recovered deterministically from the gap between the
        # anchored arguments; duplicate relations collapse to one record.
        self.assertEqual([r["predicate"] for r in row["relations"]], ["walks"])
        validate_semantics(output / "samples.work.jsonl", self.bundle, "draft", self.data)

    def test_lexicon_supplements_attributes_the_model_missed(self):
        caption = "A black dog runs in a park."
        row = dict(self._pilot_row(image_id="val-b", query_id="val-b#0"))
        row.update(text=caption)
        backend = ScriptedBackend()
        backend.parses[caption] = "ENTITY: dog\nENTITY: park\nRELATION: dog | runs | park"
        backend.paraphrases[caption] = "In a park, a black dog runs."
        samples = self.root / "pilot.jsonl"
        write_jsonl(samples, [row])
        output = self.root / "candidates-lexicon"
        generate_semantics(samples, self.bundle, self.data, output, backend, self.prompts_path,
                           seed=42, code_revision="test-revision")
        record = read_jsonl(output / "samples.work.jsonl")[0]
        dog = next(e for e in record["entities"] if e["head"] == "dog")
        attrs = {(a["name"], a["value"], a["span"][0]) for a in dog["attributes"]}
        self.assertIn(("dog_color", "black", caption.index("black")), attrs)
        validate_semantics(output / "samples.work.jsonl", self.bundle, "draft", self.data)

    def test_assistant_review_and_assignment_fields_survive_generation(self):
        row = self._pilot_row()
        row["source_visual_label"] = "supported"
        row["review"] = {"status": "annotated", "annotator": "A-assisted (scripted test)", "annotator_kind": "assistant",
                         "image_evidence": "scripted precheck", "image_sha256": file_digest(self.data / "images/val-a.ppm"),
                         "notes": "source precheck only", "disputes": []}
        _, output, _ = self._run(self._good_backend(), rows=[row])
        record = read_jsonl(output / "samples.work.jsonl")[0]
        self.assertEqual(record["review"]["annotator_kind"], "assistant")
        self.assertEqual(record["source_visual_label"], "supported")
        self.assertEqual(record["independent_reviewer"], "A")

    def test_same_seed_is_deterministic(self):
        first = self._run(self._good_backend(), seed=42)[2]
        second = self._run(self._good_backend(), seed=42)[2]
        self.assertEqual(first["samples_sha256"], second["samples_sha256"])

    def test_source_mismatch_rejects_whole_output(self):
        row = self._pilot_row(query_id="val-b#0")
        output = self.root / "bad-output"
        samples = self.root / "bad-pilot.jsonl"
        write_jsonl(samples, [row])
        with self.assertRaises(ValueError):
            generate_semantics(samples, self.bundle, self.data, output, self._good_backend(), self.prompts_path,
                               seed=42, code_revision="test-revision")
        self.assertFalse(output.exists())

    def test_missing_weights_reports_next_steps_without_fabrication(self):
        with self.assertRaises(ValueError) as caught:
            LocalLmBackend("org/definitely-not-a-real-model-xyz", allow_download=False)
        message = str(caught.exception)
        self.assertIn("org/definitely-not-a-real-model-xyz", message)
        self.assertIn("Next steps", message)
        self.assertIn("No model call", message)

    def test_backend_weight_digest_must_be_real_sha256(self):
        with self.assertRaises(ValueError):
            GenerationBackend("fake", "not-a-sha256")
        with self.assertRaises(ValueError):
            GenerationBackend("fake", "z" * 64)

    def test_additions_are_paired_and_always_present(self):
        backend = ScriptedBackend()
        backend.parses[CAPTION] = "NOTHING"
        backend.paraphrases[CAPTION] = ""
        _, output, _ = self._run(backend)
        row = read_jsonl(output / "samples.work.jsonl")[0]
        additions = [v for v in row["variants"] if v["type"].endswith("addition")]
        self.assertEqual({v["type"] for v in additions}, {"true_addition", "false_addition"})
        self.assertEqual(len({v["control_pair_id"] for v in additions}), 1)
        self.assertEqual(len({v["edit"]["span"][0] for v in additions}), 1)
        validate_semantics(output / "samples.work.jsonl", self.bundle, "draft", self.data)

    def test_empty_relation_fields_are_rejected_without_losing_later_valid_rows(self):
        bad = ["RELATION: | walks | dog", "RELATION: man | walks |", "RELATION: man | walks || dog",
               "RELATION: man | | dog", "RELATION: | |"]
        for line in bad:
            with self.subTest(line=line):
                _, _, relations, rejects = parse_lines(line + "\nRELATION: man | walks | dog", CAPTION)
                self.assertEqual(len(relations), 1)
                self.assertEqual(rejects[0]["item"], line)
                self.assertIn("nonempty", rejects[0]["reason"])
        backend = self._good_backend()
        backend.parses[CAPTION] = "\n".join(bad) + "\n" + backend.parses[CAPTION]
        other = self._pilot_row(sample_id="semantic:val-b#0", image_id="val-b", query_id="val-b#0")
        other["text"] = "A black dog runs in a park."
        _, output, result = self._run(backend, rows=[self._pilot_row(), other])
        self.assertEqual(result["records"], 2)
        rejects = read_jsonl(output / "rejections.jsonl")[0]["items"]
        self.assertTrue(set(bad) <= {r["item"] for r in rejects})

    def test_generation_carries_verifiable_source_snapshot(self):
        _, output, _ = self._run(self._good_backend())
        manifest = read_json(output / "source-manifest.json")
        for name, expected in manifest["files"].items():
            self.assertEqual(file_digest(output / "source" / name), expected)
        self.assertEqual(read_jsonl(output / "samples.work.jsonl")[0]["provenance"]["source_snapshot_sha256"],
                         manifest["sha256"])
        self.assertEqual(read_json(output / "generation.json")["source_manifest_sha256"],
                         file_digest(output / "source-manifest.json"))

    def test_rejection_summary_counts_actual_items_per_source_and_in_total(self):
        other = self._pilot_row(sample_id="semantic:val-b#0", image_id="val-b", query_id="val-b#0")
        other["text"] = "A black dog runs in a park."
        backend = self._good_backend()
        backend.parses[CAPTION] += "\nRELATION: | |\nENTITY: missing phrase\nENTITY: absent entity\nRELATION: dog | | man"
        _, output, result = self._run(backend, rows=[self._pilot_row(), other])
        details = {r["sample_id"]: len(r["items"]) for r in read_jsonl(output / "rejections.jsonl")}
        summary = read_json(output / "generation.json")["summary"]
        self.assertGreater(len(set(details.values())), 1)
        self.assertEqual({r["sample_id"]: r["rejections"] for r in summary}, details)
        self.assertEqual(sum(r["rejections"] for r in summary), result["rejected_items"])

    def test_binding_rejects_same_owner_conjunctions_and_cross_class_swaps(self):
        for caption, specifications in (
            ("A blue and white dog.", [("dog", [("blue", "color"), ("white", "color")])]),
            ("A young boy holds a red ball.", [("boy", [("young", "size")]), ("ball", [("red", "color")])]),
        ):
            entities = []
            for i, (head, attrs) in enumerate(specifications):
                entities.append({"id": f"e{i}", "head": head, "span": [caption.index(head), caption.index(head)+len(head)],
                    "attributes": [{"name": name, "value": value, "span": [caption.index(value), caption.index(value)+len(value)]} for value, name in attrs]})
            variants, units, rejects = build_variants(caption, entities, [], "", random.Random(42))
            self.assertNotIn("v-binding", {v["id"] for v in variants})
            self.assertTrue(any("same-class" in r["reason"] for r in rejects))

    def test_direction_requires_reversible_animate_roles_and_preserves_progressive(self):
        for subject, predicate, obj, expected in (
            ("A brown dog", "is chasing", "a black dog", True),
            ("A dog", "chases", "a toy", False),
            ("A woman", "climbs", "a cliff", False),
            ("A dog", "is near", "a cat", False),
            ("A dog", "chases", "another dog", False),
            ("Two dogs", "chase", "a cat", False),
            ("A boy", "follows", "a girl while she runs", False),
        ):
            caption = f"{subject} {predicate} {obj}."
            p0 = len(subject)+1
            entities = [{"id": "e1", "head": subject, "span": [0,len(subject)], "attributes": []},
                        {"id": "e2", "head": obj, "span": [p0+len(predicate)+1,len(caption)-1], "attributes": []}]
            relations = [{"id": "r1", "subject": "e1", "object": "e2", "predicate": predicate, "span": [p0,p0+len(predicate)]}]
            variants, units, _ = build_variants(caption, entities, relations, "", random.Random(42))
            direction = [v for v in variants if v["id"] == "v-direction"]
            self.assertEqual(bool(direction), expected, caption)
            if expected:
                self.assertEqual(direction[0]["text"], "A black dog is chasing a brown dog.")
                self.assertEqual(direction[0]["visual_label"], "uncertain")
                self.assertEqual(units[0]["foil"], direction[0]["text"])

    def test_parser_filters_nonentities_and_out_of_gap_predicates(self):
        entities, _, relations, rejects = parse_lines(
            "ENTITY: red\nENTITY: in\nENTITY: walks\nENTITY: man\nENTITY: dog\nRELATION: man | red | dog", CAPTION)
        self.assertEqual([e["head"] for e in entities], ["man", "dog"])
        self.assertEqual(len(rejects), 3)
        self.assertEqual(CAPTION[relations[0][2][0]:relations[0][2][1]], "walks")
        # A predicate outside the argument gap cannot be silently borrowed.
        _, _, relations, _ = parse_lines("RELATION: man | chases | dog", "A man with a dog chases a cat.")
        self.assertEqual(relations, [])

    def test_entity_resolution_does_not_choose_first_shared_noun(self):
        entities = [{"head":"brown dog", "id":"e1"}, {"head":"black dog", "id":"e2"}]
        self.assertIsNone(_find_entity(entities,"dog"))
        self.assertIsNone(_find_entity(entities,"white dog"))
        self.assertEqual(_find_entity(entities,"black dog")["id"],"e2")

    def test_direction_preserves_event_location_without_moving_clothing(self):
        caption = "A brown dog is chasing a black dog on the sand ."
        entities = [{"id": "e1", "head": "brown dog", "span": [2,11], "attributes": []},
                    {"id": "e2", "head": "black dog", "span": [25,34], "attributes": []}]
        relation = {"id": "r1", "subject": "e1", "object": "e2", "predicate": "is chasing", "span": [12,22]}
        variants, units, _ = build_variants(caption, entities, [relation], "", random.Random(42))
        direction = next(v for v in variants if v["id"] == "v-direction")
        self.assertEqual(direction["text"], "A black dog is chasing a brown dog on the sand .")
        self.assertEqual(units[0]["foil"], direction["text"])
        self.assertEqual(direction["visual_label"], "uncertain")

    def test_lexicon_does_not_attach_unowned_color_to_nearby_person(self):
        caption = "A woman in red is standing."
        entities = [{"id": "e1", "head": "woman", "span": [2, 7], "attributes": []}]
        lexicon_attributes(caption, entities)
        self.assertEqual(entities[0]["attributes"], [])

    def test_addition_starts_a_sentence_for_unpunctuated_sources(self):
        caption = "A brown dog"
        variants, _, _ = build_variants(caption, [], [], "", random.Random(42))
        self.assertTrue(all(v["text"].startswith(caption + ". ") for v in variants))

    def test_parser_predictions_bind_uncorrected_model_output_not_gold(self):
        _, generated, _ = self._run(self._good_backend())
        path = generated / "samples.work.jsonl"
        rows = read_jsonl(path)
        output = self.root / "parser"
        export_generation_parsing(path, output)
        prediction_path = output / "predictions.json"
        selected, provenance = load_parsing_predictions(prediction_path, rows,
            file_digest(self.bundle / "manifest.jsonl"), "synthetic")
        self.assertEqual(selected[rows[0]["sample_id"]]["entities"], rows[0]["entities"])
        self.assertEqual(provenance["file_sha256"], file_digest(prediction_path))
        payload = read_json(prediction_path)
        payload["predictions"][0]["text_sha256"] = "0" * 64
        write_json(prediction_path, payload)
        with self.assertRaisesRegex(ValueError, "bind"):
            load_parsing_predictions(prediction_path, rows, file_digest(self.bundle / "manifest.jsonl"), "synthetic")
        rows[0]["generation_notes"] = ["human corrected work"]
        write_jsonl(path, rows)
        with self.assertRaisesRegex(ValueError, "untouched"):
            export_generation_parsing(path, self.root / "must-not-copy-gold")

    def test_composite_parser_checks_component_bytes_and_keeps_provenance(self):
        _,generated,_ = self._run(self._good_backend())
        rows = read_jsonl(generated / "samples.work.jsonl")
        metadata = read_json(generated / "generation.json")
        component = {"directory":str(generated),"generator":metadata["generator"],
            "sample_ids":[r["sample_id"] for r in rows],
            **{key:file_digest(generated / name) for name,key in (("samples.work.jsonl","samples_sha256"),
                ("generation.json","generation_sha256"),("receipt.json","receipt_sha256"),("raw-outputs.jsonl","raw_outputs_sha256"))}}
        composite = self.root / "composite"
        composite.mkdir()
        for name in ("samples.work.jsonl","raw-outputs.jsonl","receipt.json"):
            (composite / name).write_bytes((generated / name).read_bytes())
        metadata["components"] = [component]
        write_json(composite / "generation.json",metadata)
        output = self.root / "composite-predictions"
        export_generation_parsing(composite / "samples.work.jsonl",output)
        prediction = read_json(output / "predictions.json")
        self.assertEqual(prediction["generation_components"],[component])
        self.assertEqual(prediction["predictions"][0]["parsing"]["entities"],rows[0]["entities"])
        metadata["components"][0]["samples_sha256"] = "0"*64
        write_json(composite / "generation.json",metadata)
        with self.assertRaisesRegex(ValueError,"component digest mismatch"):
            export_generation_parsing(composite / "samples.work.jsonl",self.root / "invalid-composite")

    def test_independent_train_sampling_is_repeatable_and_never_selects_val_test(self):
        first, second = self.root / "train-one", self.root / "train-two"
        for output in (first, second):
            prepare_semantic_train(self.bundle, self.data, output, count=3)
        rows = read_jsonl(first / "samples.work.jsonl")
        self.assertEqual(file_digest(first / "samples.work.jsonl"), file_digest(second / "samples.work.jsonl"))
        self.assertEqual({r["split"] for r in rows}, {"train"})
        self.assertEqual({r["source_image_id"] for r in rows}, {"train-a", "train-b", "train-c"})
        self.assertTrue(all(r["review"]["status"] == "draft" for r in rows))
        with self.assertRaisesRegex(ValueError, "exceeds"):
            prepare_semantic_train(self.bundle, self.data, self.root / "too-large", count=4)
        with self.assertRaisesRegex(ValueError, "already exists"):
            prepare_semantic_train(self.bundle, self.data, first, count=3)

    def _train_candidates(self, verified=False):
        source = self.root / "train-source"
        prepare_semantic_train(self.bundle, self.data, source, count=3)
        self._run_counter = getattr(self, "_run_counter", 0) + 1
        output = self.root / f"train-generated-{self._run_counter}"
        generate_semantics(source / "samples.work.jsonl", self.bundle, self.data, output, self._good_backend(),
                           self.prompts_path, code_revision="synthetic-training-fixture")
        path = output / "samples.work.jsonl"
        rows = read_jsonl(path)
        if verified:
            for row in rows:
                row["source_visual_label"] = "supported"
                for item in [row, *row["variants"], *row["units"]]:
                    item["review"] = {"status": "annotated", "annotator_kind": "human", "annotator": "synthetic-fixture-person",
                        "notes": "Synthetic fixture only, not real human evidence", "image_evidence": "Synthetic PPM fixture",
                        "image_sha256": row["review"]["image_sha256"], "disputes": []}
                for variant in row["variants"]:
                    variant["visual_label"] = "supported" if variant["type"] in ("paraphrase", "true_addition") else "contradicted"
                    variant["naturalness"] = "acceptable"
            write_jsonl(path, rows)
        return path, rows

    def test_train_release_refuses_drafts_and_cross_split_before_writing(self):
        path, rows = self._train_candidates()
        output = self.root / "must-not-release"
        report = export_semantic_train(path, self.bundle, self.data, output, check_only=True)
        self.assertEqual((report["status"], report["accepted_count"], report["excluded_count"]), ("BLOCKED", 0, 3))
        with self.assertRaisesRegex(ValueError, "blocked"):
            export_semantic_train(path, self.bundle, self.data, output)
        self.assertFalse(output.exists())
        write_jsonl(path, [self._pilot_row()])
        with self.assertRaisesRegex(ValueError, "val/test"):
            export_semantic_train(path, self.bundle, self.data, output)
        self.assertFalse(output.exists())

    def test_train_release_binds_exact_samples_and_preserves_excluded_work(self):
        path, rows = self._train_candidates(verified=True)
        rows[-1]["review"] = {"status": "draft", "image_sha256": rows[-1]["review"]["image_sha256"]}
        write_jsonl(path, rows)
        output = self.root / "verified-release"
        report = export_semantic_train(path, self.bundle, self.data, output)
        self.assertEqual((report["status"], report["accepted_count"], report["excluded_count"]), ("RELEASED", 2, 1))
        self.assertEqual(report["semantic_dataset_sha256"], file_digest(output / "samples.jsonl"))
        self.assertEqual(read_jsonl(output / "excluded.jsonl")[0]["record"], rows[-1])
        self.assertEqual(read_jsonl(output / "samples.jsonl"), rows[:-1])
        validate_semantics(output / "samples.jsonl", self.bundle, "train", self.data)

    def test_automatic_train_release_requires_exactly_bound_human_spotcheck(self):
        path, rows = self._train_candidates(verified=True)
        for row in rows:
            for item in [row, *row["variants"], *row["units"]]:
                item["review"].update(status="auto_verified", annotator_kind="automatic", annotator="synthetic-automatic")
        write_jsonl(path, rows)
        output = self.root / "automatic-release"
        with self.assertRaisesRegex(ValueError, "human spot-check"):
            export_semantic_train(path, self.bundle, self.data, output)
        self.assertFalse(output.exists())
        audit = self.root / "spotcheck.json"
        content = {"schema_version": "fgir-semantic-training-audit-v1", "samples_sha256": "0" * 64,
                   "reviewer_kind": "human", "reviewer": "synthetic-fixture-reviewer", "notes": "Synthetic fixture only",
                   "sampled_sample_ids": [rows[0]["sample_id"]], "unresolved_disputes": []}
        write_json(audit, content)
        with self.assertRaisesRegex(ValueError, "unbound"):
            export_semantic_train(path, self.bundle, self.data, output, audit)
        self.assertFalse(output.exists())
        write_json(audit, content | {"samples_sha256": file_digest(path)})
        result = export_semantic_train(path, self.bundle, self.data, output, audit)
        self.assertEqual(result["training_spotcheck"]["checked_samples"], 1)
        self.assertEqual(result["semantic_dataset_sha256"], file_digest(path))

    def test_train_release_rejects_assistant_and_unusable_controlled_cohort(self):
        path, rows = self._train_candidates(verified=True)
        for row in rows:
            row["review"]["annotator_kind"] = "assistant"
        write_jsonl(path, rows)
        report = export_semantic_train(path, self.bundle, self.data, self.root / "no-assistant", check_only=True)
        self.assertEqual(report["accepted_count"], 0)
        self.assertTrue(all("assistant" in e["reason"] for e in report["exclusions"]))
        for row in rows:
            row["review"]["annotator_kind"] = "human"
            row["variants"], row["units"] = [], []
        write_jsonl(path, rows)
        with self.assertRaisesRegex(ValueError, "minimal edits"):
            export_semantic_train(path, self.bundle, self.data, self.root / "no-edits")


if __name__ == "__main__":
    unittest.main()
