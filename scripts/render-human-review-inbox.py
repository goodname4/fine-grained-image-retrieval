"""Render a new offline human inbox from prepared immutable assistant data."""
import argparse
from pathlib import Path

from fgir.data import file_digest
from fgir.files import new_directory,write_json
from fgir.semantic_review import render_semantics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True)
    args = parser.parse_args()
    previous = Path("artifacts/human-review-ready-20261030-v1")
    with new_directory(args.output) as staging:
        for name in ("summary.json","plan-bindings.jsonl","questions-for-human.jsonl","index.html"):
            (staging / name).write_bytes((previous / name).read_bytes())
        for split in ("val","train"):
            render_semantics(f"data/semantic/{split}-human-ready-v1/samples.work.jsonl",
                             "data/prepared/flickr8k-v1","data",staging / split)
        (staging / "ui-source").mkdir()
        for name in ("semantic-board.html","semantic-human-review.js","semantic_review.py"):
            path = Path("src/fgir") / name
            (staging / "ui-source" / name).write_bytes(path.read_bytes())
        write_json(staging / "ui-source/manifest.json",{p.name:file_digest(p) for p in (staging / "ui-source").iterdir()})
        write_json(staging / "ui-revision.json",{"previous_inbox":str(previous),"change":"narrow-screen wrapping, explicit dispute count and immutable disagreement history",
            "data_unchanged":True,"human_gold_count":0,"renderer_script_sha256":file_digest(__file__)})
    print(args.output)


if __name__ == "__main__":
    main()
