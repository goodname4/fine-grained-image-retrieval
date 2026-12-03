"""Build a fresh, hash-verified human handoff; never include model weights."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

from fgir.data import file_digest
from fgir.files import read_json,read_jsonl,write_json


def main():
    root = Path(__file__).resolve().parents[1]
    archive = root / "dist/fgir-human-review-ready-20261030-v1.zip"
    if archive.exists() or archive.with_suffix(".zip.sha256").exists():
        raise ValueError("handoff package exists; use a new version")
    names = subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"],cwd=root).decode().split("\0")
    files = {root / name for name in names if name and (root / name).is_file()}
    folders = ["artifacts/human-review-ready-20261030-v1","artifacts/human-review-ready-20261030-v2",
        "artifacts/human-review-verification-20261030-v1","artifacts/human-review-verification-20261030-final",
        "artifacts/human-review-preflight-20261030-v1","artifacts/human-review-wheel-20261030-v2"]
    for name in ("pilot-val-assistant-reviewed-v3","train-assistant-reviewed-v3",
        "val-direction-assistant-reviewed-v1","train-direction-assistant-reviewed-v1",
        "pilot-val-candidates-v2","train-candidates-v1","pilot-val-candidates-v5","train-candidates-v4",
        "pilot-val-parsing-predictions-v4","train-parsing-predictions-v3",
        "val-human-ready-v1","train-human-ready-v1","val-direction-supplement-v1","train-direction-supplement-v1",
        "val-direction-parser-source-v1","train-direction-parser-source-v1",
        "val-direction-parser-generated-v1","train-direction-parser-generated-v1",
        "val-independent-parser-input-v1","train-independent-parser-input-v1",
        "val-independent-parsing-predictions-v1","train-independent-parsing-predictions-v1"):
        folders.append("data/semantic/"+name)
    for name in folders:
        folder = root / name
        if not folder.is_dir():
            raise ValueError(f"missing handoff directory: {name}")
        files.update(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    for name in ("human-review-tests-20261030-release.log","human-review-independent-parser-20261030-retry.log",
                 "human-review-parser-tests-20261030.log","human-review-launch-check-20261030.json",
                 "human-review-launch-refusal-20261030.log","human-review-wheel-20261030-v2.log"):
        files.add(root / "artifacts" / name)
    source = root / "data/prepared/flickr8k-v1"
    files.add(source / "dataset.json")
    files.update(source / name for name in read_json(source / "dataset.json")["files"])
    for split in ("val","train"):
        files.update(root / "data/images" / f"{r['source_image_id']}.jpg" for r in
                     read_jsonl(root / f"data/semantic/{split}-human-ready-v1/samples.work.jsonl"))
    for path in files:
        if not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError(f"invalid handoff member: {path}")
    manifest = {p.relative_to(root).as_posix():file_digest(p) for p in sorted(files)}
    archive.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files):
            z.write(path,path.relative_to(root).as_posix())
        z.writestr("human-review-manifest.json",json.dumps({"schema_version":"fgir-human-review-handoff-v1",
            "files":manifest,"human_gold_count":0,"entry":"start-human-review.cmd",
            "notice":"Assistant proposals ready for actual humans. No formal train release, frozen gold or N-series result. Model weights/features are separate local resources."},ensure_ascii=False,indent=2)+"\n")
        z.writestr("HUMAN-REVIEW-START-HERE.txt","完整解压后双击 start-human-review.cmd。无需联网或Python即可看图审核。填写真实姓名和自己的意见，逐项确认后导出JSONL；val另需不同真人独立复核。详细步骤见 docs/handoff-human-v2.md。\n")
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist())) == len(manifest)+2
        for name,sha in manifest.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == sha,name
    info = {"path":str(archive.relative_to(root)),"bytes":archive.stat().st_size,"sha256":file_digest(archive),
        "verified_manifest_members":len(manifest),"crc_ok":True,"human_gold_count":0}
    archive.with_suffix(".zip.sha256").write_text(info["sha256"]+"  "+archive.name+"\n",encoding="utf-8")
    write_json(root / "artifacts/human-review-verification-20261030-final/package.json",info)
    print(info)


if __name__ == "__main__":
    main()
