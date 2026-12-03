"""Check (default) or explicitly launch the gated 15 paired formal experiments.

This wrapper never exports, filters or fabricates human reviews. --run requires
the actual verified train release and frozen val protocol to pass existing gates.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples",default="data/semantic/train-verified-v1/samples.jsonl")
    parser.add_argument("--val-protocol",default="data/semantic/frozen-val-v1/protocol.json")
    parser.add_argument("--training-audit")
    parser.add_argument("--output",default="artifacts/research-v2-formal-after-human-v1")
    parser.add_argument("--run",action="store_true",help="launch only after successful real-data validation")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    command = [sys.executable,"-m","fgir","run-text-experiments","--model-dir","models/clip-vit-base-patch32",
        "--image-features","data/features/clip-local-rebuild-20261029-v1/train.d-v2-deterministic-v1.images.npz",
        "--samples",args.samples,"--val-protocol",args.val_protocol,"--output",args.output,"--seeds","42","43","44"]
    if args.training_audit:
        command.extend(["--training-audit",args.training_audit])
    checked = subprocess.run(command+["--check-only"],cwd=root,capture_output=True,text=True)
    if checked.returncode:
        sys.stderr.write(checked.stderr)
        raise SystemExit(checked.returncode)
    result = json.loads(checked.stdout)
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    if args.run:
        if result["status"] != "READY":
            parser.error("formal experiments blocked by real data gates; no optimizer started")
        subprocess.run(command,cwd=root,check=True)


if __name__ == "__main__":
    main()
