"""Reprocess preserved local LM output with repaired rules; no new inference.

Original model identity/weight hashes refer to the recorded inference only.
The new source snapshot describes postprocessing, not the historical model run.
Run once from the repository root; all outputs use new directories.
"""
from pathlib import Path
from fgir.data import file_digest
from fgir.files import read_json, read_jsonl
from fgir.semantic_generation import generate_semantics
from fgir.semantic_parsing import export_generation_parsing


class RecordedOutput:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.metadata = read_json(self.directory / "generation.json")
        rows = read_jsonl(self.directory / "samples.work.jsonl")
        self.raw = {r["sample_id"]: r for r in read_jsonl(self.directory / "raw-outputs.jsonl")}
        self.captions = {r["text"]: r["sample_id"] for r in rows}
        if len(self.captions) != len(rows):
            raise ValueError("caption collision: replay requires an unambiguous record mapping")
        self.generator = self.metadata["generator"]
        self.generator = {**self.generator, "name": "recorded-output-replay:" + self.generator["name"]}
        self.calls = 0

    def provenance(self):
        return self.generator

    def describe(self):
        return {"mode": "recorded-output-replay-no-inference", "historical_inference": self.metadata["generator"],
                "original_generation_sha256": file_digest(self.directory / "generation.json"),
                "original_raw_outputs_sha256": file_digest(self.directory / "raw-outputs.jsonl"),
                "original_source_snapshot_sha256": self.metadata["source_snapshot_sha256"],
                "notice": "Current source snapshot is new postprocessing only; weights were not rerun."}

    def generate(self, messages, max_new_tokens, seed):
        caption = messages[-1]["content"]
        field = "parse_output" if self.calls % 2 == 0 else "paraphrase_output"
        self.calls += 1
        return self.raw[self.captions[caption]][field]


def main():
    for original, source, destination, parser_output in (
        ("pilot-val-candidates-v2", "pilot-val-assisted-v1", "pilot-val-candidates-v5", "pilot-val-parsing-predictions-v4"),
        ("train-candidates-v1", "train-source-v1", "train-candidates-v4", "train-parsing-predictions-v3"),
    ):
        base = Path("data/semantic")
        backend = RecordedOutput(base / original)
        prompts = base / original / "prompts.json"
        assert file_digest(prompts) == backend.metadata["prompts_sha256"]
        result = generate_semantics(base / source / "samples.work.jsonl", "data/prepared/flickr8k-v1", "data",
            base / destination, backend, prompts, seed=backend.metadata["seed"],
            code_revision="20261029-repaired-postprocessing-of-recorded-outputs")
        assert backend.calls == 2 * result["records"]
        assert read_jsonl(base / destination / "raw-outputs.jsonl") == read_jsonl(base / original / "raw-outputs.jsonl")
        print(result)
        print(export_generation_parsing(base / destination / "samples.work.jsonl", base / parser_output))


if __name__ == "__main__":
    main()
