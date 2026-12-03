"""Build a new Windows classroom ZIP from a verified prior bundle and fresh Gemma artifacts."""

import argparse
from html import escape
import json
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from engine import digest, encode, encode_model, index_data, read_json


ASSET_FILES = ("gallery.npz", "gallery-receipt.json", "release.json", "val-metrics.json", "test-metrics.json")
EXAMPLES = ("two dogs playing on grass", "running man", "a man running")


def create_preview(stage, source, root, model_dir):
    import numpy as np

    assets = stage / "gemma-assets"
    release = read_json(assets / "release.json")
    team = read_json(source / "team.json")
    ids, vectors = index_data(assets / "gallery.npz")
    model = encode_model(model_dir, "cpu")
    scores = encode(model, list(EXAMPLES), 3).numpy() @ vectors.T
    results = []
    options = []
    sections = []
    images = stage / "gemma-preview" / "images"
    images.mkdir(parents=True)
    for number, (query, row) in enumerate(zip(EXAMPLES, scores, strict=True)):
        section_id = f"example-{number}"
        options.append(f'<option value="{section_id}">{escape(query)}</option>')
        items = []
        hits = []
        for rank, i in enumerate(np.argsort(-row, kind="stable")[:5], 1):
            image_id = ids[i]
            name = f"{image_id}.jpg"
            shutil.copyfile(root / "data" / "images" / name, images / name)
            score = float(row[i])
            hits.append({"image_id": image_id, "score": score})
            items.append(f'<li><img src="gemma-preview/images/{escape(name)}" alt="第 {rank} 名检索结果">'
                         f'<div class="result-label"><strong>第 {rank} 名</strong><span>{score:.4f}</span></div>'
                         f'<small>{escape(image_id)}</small></li>')
        results.append({"query": query, "hits": hits})
        hidden = " hidden" if number else ""
        sections.append(f'<ol class="results" id="{section_id}"{hidden}>' + "".join(items) + "</ol>")
    evidence = {"model": release["model_id"], "revision": release["revision"], "split": "val",
                "text_device": "cpu", "results": results}
    (images.parent / "replay.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    template = (source / "preview.html").read_text(encoding="utf-8")
    values = {
        "TEAM": escape(team["group"] + " · " + "、".join(team["members"])),
        "VAL": f"{read_json(assets / 'val-metrics.json')['recall']['R@1']:.2%}",
        "TEST": f"{read_json(assets / 'test-metrics.json')['recall']['R@1']:.2%}",
        "OPTIONS": "".join(options), "RESULTS": "\n      ".join(sections),
    }
    for name, value in values.items():
        template = template.replace("{{" + name + "}}", value)
    (stage / "01-打开检索网页.html").write_text(template, encoding="utf-8")


def build(args):
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    source = Path(__file__).resolve().parent
    release = read_json(args.artifacts / "release.json")
    release_hash = digest(args.artifacts / "release.json")
    for name in ("val", "test"):
        result = read_json(args.artifacts / f"{name}-metrics.json")
        if result["split"] != name or result["release_sha256"] != release_hash or result["revision"] != release["revision"]:
            raise ValueError(f"The {name} result does not match the release.")
    with TemporaryDirectory(prefix="fgir-course-build-") as temporary:
        scratch = Path(temporary)
        with ZipFile(args.prior) as previous:
            for name in previous.namelist():
                parts = PurePosixPath(name).parts
                if not parts or parts[0] != args.prior.stem or ".." in parts or "\\" in name or ":" in name:
                    raise ValueError(f"Unexpected prior bundle member: {name}")
            previous.extractall(scratch)
        stage = scratch / args.prior.stem
        assets = stage / "gemma-assets"
        assets.mkdir()
        for filename in ASSET_FILES:
            shutil.copyfile(args.artifacts / filename, assets / filename)
        code = stage / "scripts" / "course-gemma"
        code.mkdir(parents=True, exist_ok=True)
        for filename in ("app.py", "engine.py", "evaluate.py", "install.ps1", "prepare.py", "requirements.txt",
                         "smoke.py", "team.json"):
            shutil.copyfile(source / filename, code / filename)
        shutil.copyfile(args.root / "scripts" / "prepare-course-assets.py", stage / "scripts" / "prepare-course-assets.py")
        shutil.copyfile(stage / "install.cmd", stage / "install-legacy.cmd")
        shutil.copyfile(stage / "course-validation.json", stage / "legacy-course-validation.json")
        (stage / "course-validation.json").unlink()
        for filename in ("install.cmd", "start-course-demo.cmd"):
            with (stage / filename).open("w", encoding="ascii", newline="\r\n") as stream:
                stream.write((source / filename).read_text(encoding="ascii"))
        instructions = args.root / "docs" / "course-submission-gemma-20261202.md"
        archive_instructions = instructions.read_bytes().replace(b"](reports/", b"](docs/reports/")
        (stage / "00-提交说明.md").write_bytes(archive_instructions)
        readme = stage / "README.md"
        readme.write_text("# NLP5组课程提交包\n\n[提交与使用说明](00-提交说明.md) · [模型展示网页](01-打开检索网页.html)\n\n"
                          + readme.read_text(encoding="utf-8"), encoding="utf-8")
        create_preview(stage, source, args.root, args.model)
        with (stage / "preview.cmd").open("w", encoding="ascii", newline="\r\n") as stream:
            stream.write('@echo off\ncd /d "%~dp0"\nfor %%F in (01-*.html) do start "" "%%~fF"\n')
        output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(output, "x", compression=ZIP_DEFLATED, compresslevel=6) as package:
            for path in sorted(stage.rglob("*")):
                if path.is_file():
                    package.write(path, Path(output.stem, path.relative_to(stage)).as_posix())
    with ZipFile(output) as package:
        if package.testzip() is not None:
            raise ValueError("The submitted ZIP failed its CRC check.")
    output.with_suffix(".zip.sha256").write_text(f"{digest(output)}  {output.name}\n", encoding="ascii")
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--prior", type=Path, required=True, help="Earlier verified course ZIP")
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    build(parser.parse_args())
