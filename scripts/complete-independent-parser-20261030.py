"""Generate supplemental local LM predictions, then bind complete 33/106 coverage.

Model input consists only of original captions from source-only supplemental
work. No authored parsing plan, screened label or human gold is read here.
The original 30/100 model outputs remain byte-identical component artifacts.
"""
import copy
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory,read_json,read_jsonl,write_json,write_jsonl
from fgir.semantic_generation import LocalLmBackend,generate_semantics
from fgir.semantic_parsing import export_generation_parsing,load_parsing_predictions
from fgir.semantic_data import validate_semantics


def main():
    base = Path("data/semantic")
    model = "Qwen/Qwen2.5-0.5B-Instruct"
    backend = LocalLmBackend(model,allow_download=False,threads=4)
    for split,old in (("val","pilot-val-candidates-v5"),("train","train-candidates-v4")):
        source = base / f"{split}-direction-parser-source-v1"
        rows = read_jsonl(base / f"{split}-direction-supplement-v1/samples.work.jsonl")
        for row in rows:
            row["entities"],row["relations"],row["variants"],row["units"] = [],[],[],[]
            assert row["review"]["status"] == "draft"
        with new_directory(source) as target:
            write_jsonl(target / "samples.work.jsonl",rows)
            write_json(target / "selection.json",{"origin":"source-only supplemental caption identity; all parses/variants cleared",
                "source_sha256":file_digest(base / f"{split}-direction-supplement-v1/samples.work.jsonl")})
        generated = base / f"{split}-direction-parser-generated-v1"
        generate_semantics(source / "samples.work.jsonl","data/prepared/flickr8k-v1","data",generated,backend,
            "configs/semantic/b-generation-prompts-v1.json",seed=42,code_revision="20261030-independent-supplemental-local-inference")
        inputs = (base / old,generated)
        combined = base / f"{split}-independent-parser-input-v1"
        work,raw,components = [],[],[]
        identities = []
        for directory in inputs:
            metadata = read_json(directory / "generation.json")
            receipt = read_json(directory / "receipt.json")
            assert metadata["samples_sha256"] == receipt["samples_sha256"] == file_digest(directory / "samples.work.jsonl")
            members = read_jsonl(directory / "samples.work.jsonl")
            work.extend(members)
            raw.extend(read_jsonl(directory / "raw-outputs.jsonl"))
            identity = metadata["generator"]
            identities.append((identity["weights_sha256"],identity["prompt_sha256"]))
            components.append({"directory":str(directory),"samples_sha256":metadata["samples_sha256"],
                "generation_sha256":file_digest(directory / "generation.json"),"receipt_sha256":file_digest(directory / "receipt.json"),
                "raw_outputs_sha256":file_digest(directory / "raw-outputs.jsonl"),"generator":identity,
                "sample_ids":[r["sample_id"] for r in members]})
        assert identities[0] == identities[1],"composite must not disguise mixed model weights/prompts"
        assert len({r["sample_id"] for r in work}) == len(work)
        assert [r["sample_id"] for r in raw] == [r["sample_id"] for r in work]
        with new_directory(combined) as target:
            write_jsonl(target / "samples.work.jsonl",work)
            write_jsonl(target / "raw-outputs.jsonl",raw)
            audit = validate_semantics(target / "samples.work.jsonl","data/prepared/flickr8k-v1","draft","data")
            generator = {"name":"composite-independent-local-generation", "weights_sha256":identities[0][0],"prompt_sha256":identities[0][1]}
            write_json(target / "generation.json",{"schema_version":"fgir-composite-semantic-generation-v1",
                "generator":generator,"samples_sha256":file_digest(target / "samples.work.jsonl"),"components":components,
                "notice":"Concatenation of immutable pre-review generation components. Not one new 139-record inference run, not assistant/human corrected parsing."})
            write_json(target / "receipt.json",{"schema_version":"fgir-composite-generation-receipt-v1",
                "samples_sha256":file_digest(target / "samples.work.jsonl"),"raw_outputs_sha256":file_digest(target / "raw-outputs.jsonl"),
                "generation_sha256":file_digest(target / "generation.json"),"audit":audit})
        destination = base / f"{split}-independent-parsing-predictions-v1"
        result = export_generation_parsing(combined / "samples.work.jsonl",destination)
        # Use only source identity/text binding, not any corrected entity labels.
        selected,_ = load_parsing_predictions(destination / "predictions.json",work,work[0]["provenance"]["source_manifest_sha256"],"real")
        assert len(selected) == len(work)
        print(result,flush=True)


if __name__ == "__main__":
    main()
