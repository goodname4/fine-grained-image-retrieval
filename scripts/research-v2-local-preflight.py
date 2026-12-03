"""Check human-ready inputs, token budgets and actual local training resources.

Optional heavy imports stay inside --resources. This never marks assistant
labels human, runs an optimizer, freezes data or performs formal test scoring.
"""
import argparse
from pathlib import Path
from collections import Counter

from fgir.data import file_digest
from fgir.files import read_json,read_jsonl,write_json
from fgir.semantic_data import validate_semantics,freeze_semantics
from fgir.semantic_train import export_semantic_train
from fgir.semantic_review_intake import audit_semantic_review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True)
    parser.add_argument("--resources",action="store_true")
    args = parser.parse_args()
    output = Path(args.output)
    output.mkdir(parents=True,exist_ok=False)
    source = "data/prepared/flickr8k-v1"
    result = {"human_gold_count":0,"optimizer_steps_run":0,"formal_test_scored":False,"splits":{}}
    for split in ("val","train"):
        folder = Path(f"data/semantic/{split}-human-ready-v1")
        rows = read_jsonl(folder / "samples.work.jsonl")
        result["splits"][split] = validate_semantics(folder / "samples.work.jsonl",source,"draft","data")
        assert all(r["assistant_parsing_revision"]["text_proposal_completed"] for r in rows)
        assert all(r["review"]["annotator_kind"] == "assistant" for r in rows)
        if split == "train":
            gate = export_semantic_train(folder / "samples.assistant-screened.jsonl",source,"data",output / "must-not-release",check_only=True)
            assert gate["accepted_count"] == 0
            result["train_gate"] = gate
        else:
            result["val_coverage"] = audit_semantic_review(folder / "samples.work.jsonl",source,"data",output / "val-coverage",30)
            try:
                freeze_semantics(folder / "samples.work.jsonl",source,"data",output / "must-not-freeze","real",
                                 "Historical test contact disclosed; assistant data is not gold.")
            except ValueError as exc:
                result["val_gate"] = {"status":"BLOCKED","reason":str(exc)}
            else:
                raise AssertionError("assistant unexpectedly passed formal gate")
    if args.resources:
        import os
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        import torch
        torch.set_num_threads(4)
        from fgir.text_lora import load_text_lora,trainable_audit
        from fgir.text_training_data import ImageFeaturePool
        from fgir.features import FeatureIndex
        from fgir.text_artifacts import check_raw_index
        from fgir.evaluation import load_protocol
        from fgir.run_semantic_experiments import run_text_experiments
        model = "models/clip-vit-base-patch32"
        checkpoint = "artifacts/c-v2/n0-smoke-seed42-local-20261029-v1/best.pt"
        features = "data/features/clip-local-rebuild-20261029-v1/train.d-v2-deterministic-v1.images.npz"
        encoder, receipt = load_text_lora(checkpoint,model,"cpu")
        pool = ImageFeaturePool(source,features,encoder.metadata)
        index_path = "artifacts/d-v2-local-rebuild-20261029-v1/e0-val/index.npz"
        protocol,candidates,_,_ = load_protocol(Path(source) / "val/protocol.json")
        check_raw_index(FeatureIndex.load(index_path),encoder.metadata,candidates,"val")
        token_audit = {}
        for split in ("val","train"):
            path = Path(f"data/semantic/{split}-human-ready-v1/samples.assistant-screened.jsonl")
            rows = read_jsonl(path)
            entries = []
            for row in rows:
                entries.append((row["sample_id"],"original",row["text"]))
                entries.extend((row["sample_id"],v["id"],v["text"]) for v in row["variants"])
                entries.extend((row["sample_id"],u["id"]+suffix,u[key]) for u in row["units"] for suffix,key in ((":right","text"),(":foil","foil")))
            ids = encoder.token_ids([e[2] for e in entries])
            failures = [{"sample_id":sid,"item_id":item,"tokens":len(tokens)} for (sid,item,_),tokens in zip(entries,ids) if len(tokens) > encoder.max_length]
            token_audit[split] = {"source_count":len(rows),"texts_checked":len(entries),"token_limit":encoder.max_length,
                "maximum_tokens":max(map(len,ids)),"over_limit":failures,"silent_truncation":False,
                "minimal_edit_phenomena":dict(Counter(v["phenomenon"] for r in rows for v in r["variants"] if v["type"] == "minimal_edit")),
                "samples_sha256":file_digest(path)}
            assert not failures
        preflight = run_text_experiments(source,model,features,"data/semantic/train-verified-v1/samples.jsonl",
            "data/semantic/frozen-val-v1/protocol.json",output / "must-not-run-experiments",check_only=True)
        assert preflight["status"] == "BLOCKED"
        result.update(resources={"model":encoder.metadata,"checkpoint_sha256":receipt["text_lora_sha256"],
            "checkpoint_purpose":"existing real two-step development checkpoint reload only",
            "parameter_audit":trainable_audit(encoder.model),"raw_train_images":len(pool.ids),
            "raw_train_features_sha256":file_digest(features),"raw_val_index_sha256":file_digest(index_path),
            "raw_val_images":len(candidates),"torch_version":torch.__version__,"cuda_available":torch.cuda.is_available(),
            "device_used":"cpu","token_audit":token_audit},formal_experiment_preflight=preflight)
        result["proposed_configs_sha256"] = {name:file_digest(Path("configs/training") / name) for name in
            ("n0.json","n1.json","n2.json","n3.json","n2-no-relation.json")}
    for name in ("must-not-release","must-not-freeze","must-not-run-experiments"):
        assert not (output / name).exists()
    write_json(output / "preflight.json",result)
    print({"source_groups":{s:v["sample_count"] for s,v in result["splits"].items()},
        "resources_checked":args.resources,"formal_experiment_preflight":result.get("formal_experiment_preflight"),
        "human_gold_count":0,"optimizer_steps_run":0})


if __name__ == "__main__":
    main()
