"""Synthetic review exports verify conflicts and gates, not real human work."""
import copy
from pathlib import Path
import tempfile
import unittest

from fgir.files import read_jsonl, write_jsonl
from fgir.semantic_data import validate_semantics
from fgir.semantic_review_intake import audit_semantic_review, merge_semantic_reviews
from test_semantics import make_fixture


class ReviewIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bundle, self.data, self.base, self.row, _, _, _ = make_fixture(self.root)
        self.other = copy.deepcopy(self.row)
        self.other.update(sample_id="sample-val-b", source_image_id="val-b", group_id="val-b",
                          scene_group_id="val-b", source_query_id="val-b#0")
        write_jsonl(self.base, [self.row, self.other])

    def export(self, name, rows):
        path = self.root / f"{name}.jsonl"
        write_jsonl(path, rows)
        return path

    def test_unchanged_exports_do_not_overwrite_disjoint_changes(self):
        first, second = copy.deepcopy(self.row), copy.deepcopy(self.other)
        first["review"]["notes"] = "Synthetic first review update"
        second["review"]["notes"] = "Synthetic second review update"
        a = self.export("a", [first, self.other])
        b = self.export("b", [self.row, second])
        output = self.root / "merged"
        result = merge_semantic_reviews(self.base, [a, b, a], self.bundle, self.data, output)
        self.assertEqual(result["status"], "MERGED")
        self.assertEqual(read_jsonl(output / "samples.work.jsonl"), [first, second])
        self.assertEqual(set(result["changed_sample_ids"]), {first["sample_id"], second["sample_id"]})

    def test_conflicts_retain_all_proposals_and_block_freeze_and_train(self):
        first, second = copy.deepcopy(self.row), copy.deepcopy(self.row)
        first["review"]["notes"], second["review"]["notes"] = "Synthetic version A", "Synthetic version B"
        paths = [self.export("a", [first]), self.export("b", [second])]
        output = self.root / "conflicted"
        result = merge_semantic_reviews(self.base, paths, self.bundle, self.data, output)
        self.assertEqual(result["status"], "CONFLICTS")
        conflicts = read_jsonl(output / "conflicts.jsonl")
        self.assertEqual([p["record"] for p in conflicts[0]["proposals"]], [first, second])
        self.assertEqual(conflicts[0]["base_record"], self.row)
        with self.assertRaisesRegex(ValueError, "unresolved disputes"):
            validate_semantics(output / "samples.work.jsonl", self.bundle, "eval", self.data)
        self.assertEqual(read_jsonl(self.base), [self.row, self.other])

    def test_unknown_sources_and_changed_provenance_fail_atomically(self):
        row = copy.deepcopy(self.row)
        row.update(sample_id="unknown")
        path = self.export("unknown", [row])
        output = self.root / "bad-merge"
        with self.assertRaisesRegex(ValueError, "unknown sample"):
            merge_semantic_reviews(self.base, [path], self.bundle, self.data, output)
        row = copy.deepcopy(self.row)
        row["provenance"]["code_revision"] = "different-generator"
        path = self.export("changed", [row])
        with self.assertRaisesRegex(ValueError, "immutable"):
            merge_semantic_reviews(self.base, [path], self.bundle, self.data, output)
        self.assertFalse(output.exists())

    def test_drafts_are_pending_without_converting_assistant_to_human(self):
        row = copy.deepcopy(self.row)
        row["review"] = {"status": "draft", "image_sha256": row["review"]["image_sha256"]}
        path = self.export("draft", [row])
        output = self.root / "coverage"
        result = audit_semantic_review(path, self.bundle, self.data, output, expected_source_count=30)
        self.assertEqual(result["status"], "WAITING_HUMAN")
        self.assertEqual(result["independently_reviewed_record_count"], 0)
        self.assertEqual(read_jsonl(output / "pending.jsonl")[0]["record"], row)
        self.assertTrue(any("below expected" in x for x in result["gaps"]))

    def test_reviewed_coverage_still_needs_human_signoff(self):
        result = audit_semantic_review(self.base, self.bundle, self.data, self.root / "coverage", expected_source_count=2)
        self.assertEqual(result["status"], "READY_FOR_HUMAN_COVERAGE_SIGNOFF")
        self.assertEqual(result["independently_reviewed_record_count"], 2)
        self.assertEqual(result["phenomena"]["attribute_binding"]["source_image_count"], 2)
        self.assertTrue(result["human_coverage_signoff_required"])

    def test_empty_reviewed_sources_do_not_pass_as_complete_diagnostics(self):
        row = copy.deepcopy(self.row)
        row["variants"], row["units"] = [], []
        path = self.export("empty", [row])
        result = audit_semantic_review(path, self.bundle, self.data, self.root / "coverage", expected_source_count=1)
        self.assertEqual(result["status"], "WAITING_HUMAN")
        self.assertEqual(result["pending_record_count"], 1)

    def test_global_addition_types_cannot_pair_across_sources_or_pair_ids(self):
        for cross_source in (True, False):
            with self.subTest(cross_source=cross_source):
                rows = copy.deepcopy([self.row, self.other])
                if cross_source:
                    rows[0]["variants"] = [v for v in rows[0]["variants"] if v["type"] != "false_addition"]
                    rows[1]["variants"] = [v for v in rows[1]["variants"] if v["type"] != "true_addition"]
                else:
                    for row in rows:
                        next(v for v in row["variants"] if v["type"] == "false_addition")["control_pair_id"] = "other-pair"
                path = self.export(f"unpaired-{cross_source}", rows)
                result = audit_semantic_review(path, self.bundle, self.data, self.root / f"unpaired-{cross_source}", 2)
                self.assertEqual(result["status"], "WAITING_HUMAN")
                self.assertEqual(result["addition_controls"]["complete_pair_count"], 0)
                self.assertGreater(result["addition_controls"]["incomplete_pair_count"], 0)
                self.assertTrue(any("addition controls incomplete" in x for x in result["gaps"]))

    def test_duplicate_and_not_applicable_members_are_reported(self):
        for mode in ("duplicate", "not_applicable"):
            row = copy.deepcopy(self.row)
            member = next(v for v in row["variants"] if v["type"] == "true_addition")
            if mode == "duplicate":
                duplicate = copy.deepcopy(member)
                duplicate["id"] = "extra-true"
                row["variants"].append(duplicate)
            else:
                member["visual_label"] = "not_applicable"
            path = self.export(mode, [row])
            result = audit_semantic_review(path, self.bundle, self.data, self.root / mode, 1)
            self.assertEqual(result["addition_controls"]["complete_pair_count"], 0)
            pair = result["addition_controls"]["pairs"][0]
            self.assertEqual(pair["status"], "INCOMPLETE")
            self.assertIn("expected 1, found 2" if mode == "duplicate" else "not_applicable", " ".join(pair["issues"]))

    def test_same_pair_id_is_independent_in_each_source(self):
        result = audit_semantic_review(self.base, self.bundle, self.data, self.root / "paired", 2)
        self.assertEqual(result["addition_controls"]["complete_pair_count"], 2)
        self.assertEqual(result["addition_controls"]["incomplete_pair_count"], 0)
        self.assertEqual(len({p["sample_id"] for p in result["addition_controls"]["pairs"]}), 2)

    def test_missing_or_invalid_draft_pair_ids_report_gaps_without_crashing(self):
        for i, value in enumerate((None, "", [], {})):
            row = copy.deepcopy(self.row)
            for member in row["variants"]:
                if member["type"].endswith("addition"):
                    member["control_pair_id"] = value
            path = self.export(f"invalid-pair-{i}", [row])
            result = audit_semantic_review(path, self.bundle, self.data, self.root / f"invalid-pair-{i}", 1)
            self.assertEqual(result["addition_controls"]["complete_pair_count"], 0)
            self.assertIn("missing or invalid control_pair_id", result["addition_controls"]["pairs"][0]["issues"])


if __name__ == "__main__":
    unittest.main()
