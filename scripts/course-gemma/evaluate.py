"""Build the demo gallery and evaluate the frozen val/test retrieval protocol."""

import argparse
import json
from pathlib import Path
from time import monotonic

from engine import digest, encode, encode_model, read_json


def jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def evaluate(args):
    import numpy as np
    import torch
    from PIL import Image

    release = read_json(args.output / "release.json")
    if any(digest(args.model / name) != expected for name, expected in release["model_files"].items()):
        raise ValueError("Model files differ from the frozen release.")
    for filename, expected in release["code_sha256"].items():
        if digest(Path(__file__).with_name(filename)) != expected:
            raise ValueError(f"Evaluation code changed since freeze: {filename}")
    bundle = args.root / "data" / "prepared" / "flickr8k-v1"
    model = encode_model(args.model, release["evaluation_device"])
    for split in args.splits:
        start = monotonic()
        source = bundle / split
        for filename, expected in release["protocol_sha256"][split].items():
            if digest(source / filename) != expected:
                raise ValueError(f"Frozen {split} file changed: {filename}")
        ids = read_json(source / "candidates.json")
        queries = jsonl(source / "queries.jsonl")
        qrels = read_json(source / "qrels.json")
        paths = {row["image_id"]: row["path"] for row in jsonl(source / "images.jsonl")}
        inventory = {row["image_id"]: row["file_sha256"] for row in jsonl(bundle / "inventory.jsonl")}
        positions = {name: i for i, name in enumerate(ids)}
        if len(positions) != 1000 or len(ids) != 1000 or len(queries) != 5000:
            raise ValueError("Unexpected gallery or query size.")
        expected = torch.tensor([positions[qrels[q["query_id"]][0]] for q in queries])
        gallery = []
        for offset in range(0, len(ids), 8):
            images = []
            for name in ids[offset:offset + 8]:
                path = args.root / "data" / paths[name]
                if digest(path) != inventory[name]:
                    raise ValueError(f"Image integrity check failed: {name}")
                with Image.open(path) as image:
                    images.append(image.convert("RGB"))
            gallery.append(encode(model, images, 8))
            if offset % 256 == 0:
                print(f"{split}: {offset + len(images)}/{len(ids)} images", flush=True)
        gallery = torch.cat(gallery)
        texts = [query["text"] for query in queries]
        query_vectors = encode(model, texts, 64)
        scores = query_vectors @ gallery.T
        if not torch.isfinite(scores).all():
            raise ValueError("Non-finite retrieval score.")
        order = scores.argsort(descending=True, dim=1, stable=True)
        hits = {f"R@{k}": int(order[:, :k].eq(expected[:, None]).any(dim=1).sum()) for k in (1, 5, 10)}
        result = {
            "split": split, "model_id": release["model_id"], "revision": release["revision"],
            "release_sha256": digest(args.output / "release.json"),
            "query_count": len(queries), "gallery_count": len(ids), "hits": hits,
            "recall": {metric: count / len(queries) for metric, count in hits.items()},
            "torch": str(torch.__version__), "elapsed_seconds": round(monotonic() - start, 2),
        }
        write_json(args.output / f"{split}-metrics.json", result)
        if split == "val":
            index = args.output / "gallery.npz"
            np.savez_compressed(index, image_ids=np.asarray(ids), vectors=gallery.numpy())
            write_json(args.output / "gallery-receipt.json", {
                "revision": release["revision"], "index_sha256": digest(index),
                "candidates_sha256": release["protocol_sha256"]["val"]["candidates.json"],
                "gallery_count": len(ids), "dimension": gallery.shape[1],
            })
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("splits", nargs="+", choices=("val", "test"))
    evaluate(parser.parse_args())
