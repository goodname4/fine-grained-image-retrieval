"""Package the repaired assistant work with byte-verified source and images.

No model weights, frozen protocols or training releases are manufactured.
Existing archives are refused. Run from the repository root.
"""
from pathlib import Path
import zipfile
import json
import hashlib

from fgir.data import file_digest
from fgir.files import read_json, read_jsonl, write_json


def main():
    archive = Path("dist/fgir-assistant-reviewed-20261029-v3.zip")
    if archive.exists() or archive.with_suffix(".zip.sha256").exists():
        raise ValueError("package exists; use a new version")
    directories = [Path(p) for p in (
        "src/fgir", "tests", "scripts", "docs", "configs/semantic",
        "data/semantic/pilot-val-assisted-v1", "data/semantic/train-source-v1",
        "data/semantic/pilot-val-candidates-v2", "data/semantic/train-candidates-v1",
        "data/semantic/pilot-val-candidates-v5", "data/semantic/train-candidates-v4",
        "data/semantic/pilot-val-parsing-predictions-v4", "data/semantic/train-parsing-predictions-v3",
        "data/semantic/pilot-val-assistant-reviewed-v3", "data/semantic/train-assistant-reviewed-v2",
        "data/semantic/train-assistant-reviewed-v3",
        "data/semantic/val-direction-supplement-v1", "data/semantic/train-direction-supplement-v1",
        "data/semantic/val-direction-assistant-reviewed-v1", "data/semantic/train-direction-assistant-reviewed-v1",
        "artifacts/semantic-pilot-val-assistant-reviewed-v3", "artifacts/semantic-train-assistant-reviewed-v3",
        "artifacts/semantic-val-direction-supplement-v1", "artifacts/semantic-train-direction-supplement-v1",
        "artifacts/semantic-val-direction-assistant-reviewed-v1", "artifacts/semantic-train-direction-assistant-reviewed-v1",
        "artifacts/assistant-repair-20261029-v1", "artifacts/assistant-repair-verification-20261029-v1",
    )]
    files = {p for folder in directories for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    source = Path("data/prepared/flickr8k-v1")
    files.add(source / "dataset.json")
    files.update(source / name for name in read_json(source / "dataset.json")["files"])
    # Required source context and reproducible decision provenance.
    files.update(Path(p) for p in ("pyproject.toml", "AGENTS.md", "artifacts/assistant-review-20261029-v2/inputs.json"))
    files.update(Path("artifacts/assistant-review-20261029-v2/sheets").glob("*.jpg"))
    for folder in ("pilot-val-candidates-v2", "train-candidates-v1", "val-direction-supplement-v1", "train-direction-supplement-v1"):
        files.update(Path("data/images") / f"{r['source_image_id']}.jpg"
            for r in read_jsonl(Path("data/semantic") / folder / "samples.work.jsonl"))
    manifest = {p.as_posix():file_digest(p) for p in sorted(files)}
    archive.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files):
            z.write(path,path.as_posix())
        z.writestr("assistant-review-manifest.json",json.dumps({"schema_version":"fgir-assistant-review-package-v1",
            "reviewer_kind":"assistant", "human_gold_count":0, "files":manifest,
            "notice":"Latest entry: docs/reports/assistant-repair-20261029.md. Original evidence retained; no formal training release or eval gold."},ensure_ascii=False,indent=2)+"\n")
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist())) == len(manifest)+1
        for name, sha in manifest.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == sha, name
    digest = file_digest(archive)
    archive.with_suffix(".zip.sha256").write_text(digest+"  "+archive.name+"\n",encoding="utf-8")
    info = {"path":str(archive),"bytes":archive.stat().st_size,"sha256":digest,
            "verified_manifest_members":len(manifest),"crc_ok":True,"reviewer_kind":"assistant","human_gold_count":0}
    write_json("artifacts/assistant-repair-20261029-v1/package.json",info)
    print(info)


if __name__ == "__main__":
    main()
