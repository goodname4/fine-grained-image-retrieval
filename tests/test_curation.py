"""Author-plan compiler tests use synthetic records, never human evidence."""
import copy
import tempfile
from pathlib import Path
import unittest
import shutil
import subprocess

from fgir.files import write_jsonl
from fgir.semantic_curation import phrase_span, compile_parsing, revise_record_parsing, load_parse_plans
from fgir.semantic_data import validate_semantics
from test_semantics import make_fixture


class CurationTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"),"Node.js unavailable for browser transformation tests")
    def test_offline_review_transformations_require_real_user_actions(self):
        script = Path(__file__).with_name("test_semantic_review_controls.js")
        result = subprocess.run([shutil.which("node"),str(script)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
    def test_repeated_phrases_require_an_explicit_in_range_occurrence(self):
        text = "A dog chases another dog."
        with self.assertRaisesRegex(ValueError,"unique anchor"):
            phrase_span(text,"dog")
        self.assertEqual(phrase_span(text,"dog@2"),[21,24])
        for phrase in ("dog@0","dog@3","cat"):
            with self.subTest(phrase=phrase), self.assertRaises(ValueError):
                phrase_span(text,phrase)

    def test_invalid_references_and_duplicate_attributes_fail(self):
        plan = {"entities":[["dog",["color","black"]]],"relations":[[1,"chases",2]]}
        with self.assertRaisesRegex(ValueError,"missing entity"):
            compile_parsing("A black dog chases a cat.",plan)
        plan = {"entities":[["dog",["color","black"],["color","black"]]]}
        with self.assertRaisesRegex(ValueError,"duplicate attribute"):
            compile_parsing("A black dog.",plan)

    def test_source_visual_labels_edits_and_history_survive_reference_migration(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bundle,data,path,row,*_ = make_fixture(root)
            for item in [row,*row["variants"],*row["units"]]:
                item["review"].update(annotator_kind="assistant",status="annotated")
            original = copy.deepcopy(row)
            plan = {"entities":[["dog",["color","black"]],["man"],["shirt",["color","red"]]],
                    "relations":[[2,"walks",1],[2,"in",3]],"questions":["Synthetic question"]}
            revised = revise_record_parsing(row,plan,"0"*64)
            self.assertEqual(row,original)
            for field in ("text","source_image_id","source_query_id","split","source_visual_label","review","provenance"):
                self.assertEqual(revised[field],original[field])
            self.assertEqual(revised["assistant_parsing_revision"]["old_to_new_ids"]["e1"],"e2")
            self.assertEqual(revised["assistant_parsing_revision"]["previous_parsing"]["entities"],row["entities"])
            for before,after in zip(row["variants"],revised["variants"]):
                for field in ("text","visual_label","review"):
                    self.assertEqual(before[field],after[field])
                for field in ("before","after","span"):
                    self.assertEqual(before["edit"][field],after["edit"][field])
            write_jsonl(path,[revised])
            validate_semantics(path,bundle,"draft",data)
            with self.assertRaises(ValueError):
                validate_semantics(path,bundle,"eval",data)

    def test_human_or_mixed_review_cannot_be_inherited_by_assistant_revision(self):
        with tempfile.TemporaryDirectory() as temp:
            _,_,_,row,*_ = make_fixture(temp)
            plan = {"entities":[["man"],["dog"]]}
            with self.assertRaisesRegex(ValueError,"never human gold"):
                revise_record_parsing(row,plan,"0"*64)
            row["review"]["annotator_kind"] = "assistant"
            with self.assertRaisesRegex(ValueError,"never human gold"):
                revise_record_parsing(row,plan,"0"*64)

    def test_plan_loader_rejects_duplicate_keys_and_malformed_annotations(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"plans.txt"
            for content in ("A|dog||\nA|cat||\n","A|dog(color=black||\n","A|dog(color)||\n"):
                path.write_text(content,encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_parse_plans(path)


if __name__ == "__main__":
    unittest.main()
