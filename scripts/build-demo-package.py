"""Build a demo ZIP and library wheel, optionally including local v2 demo assets."""
import hashlib
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tomllib
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-v2-assets", action="store_true",
                        help="include local CLIP, val images and checked development exports")
    parser.add_argument("--config", default="configs/demo-v2.json")
    parser.add_argument("--output", help="new ZIP path; existing archives are never overwritten")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "dist"
    package_version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    output.mkdir(exist_ok=True)
    archive = Path(args.output) if args.output else output / ("fgir-d-v2-ready-windows.zip" if args.include_v2_assets else "fgir-d-demo-windows.zip")
    if not archive.is_absolute():
        archive = root / archive
    if archive.exists() or archive.with_suffix(".zip.sha256").exists():
        raise ValueError("package output exists; choose a new --output")
    archive.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "pip", "wheel", ".", "--no-deps", "-w", str(output)],
                   cwd=root, check=True)
    files = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root).decode().split("\0")
    assets = set()
    if args.include_v2_assets:
        from fgir.service import RetrievalService
        service = RetrievalService(root, root / args.config, device="cpu")
        ready, unavailable = service.available_models()
        if set(ready) != {"E0", "N0-development"} or unavailable:
            raise ValueError(f"v2 resources are not ready: {unavailable}")
        from fgir.files import read_json
        for settings in ready.values():
            assets.update(p for p in service._path(settings["encoder"]).rglob("*") if p.is_file())
            for key in ("index", "checkpoint", "receipt"):
                if key in settings:
                    path = service._path(settings[key])
                    assets.add(path)
                    if key == "index":
                        assets.add(Path(str(path) + ".meta.json"))
                    if key == "receipt":
                        assets.update(path.parent / ref["path"] for ref in read_json(path)["artifacts"].values())
        source_bundle = service._path(service.config["bundle"])
        assets.update(p for p in source_bundle.rglob("*") if p.is_file())
        assets.add(root / args.config)
        rows = (source_bundle / "val/images.jsonl").read_text(encoding="utf-8").splitlines()
        assets.update(service._path(service.config["data_root"]) / json.loads(row)["path"] for row in rows if row.strip())
        for path in assets:
            if not path.resolve().is_relative_to(root) or not path.is_file():
                raise ValueError(f"invalid or missing package asset: {path}")
    source_names = set(filter(None, files))
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as bundle:
        for name in sorted(source_names):
            bundle.write(root / name, "fgir-d-demo/" + name)
        for wheel in output.glob(f"fine_grained_image_retrieval-{package_version}-*.whl"):
            bundle.write(wheel, "fgir-d-demo/wheels/" + wheel.name)
        for path in sorted(assets):
            if path.relative_to(root).as_posix() in source_names:
                continue
            bundle.write(path, "fgir-d-demo/" + path.relative_to(root).as_posix())
        if args.include_v2_assets:
            bundle.writestr("fgir-d-demo/V2-START-HERE.txt",
                            "Python 3.11+ required. Run install.cmd once (internet required for dependencies), "
                            "then start-local-v2.cmd for configs/demo-local-v2.json, or start-v2.cmd for the default configuration. "
                            "Includes local CLIP, 1000 real val images and a two-step "
                            "N0-development checkpoint. Not a formal N0 result. "
                            "No training images or formal N1-N3 weights are included.\n")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    archive.with_suffix(".zip.sha256").write_text(digest + "  " + archive.name + "\n", encoding="utf-8")
    print(archive)
    print("SHA256:", digest)


if __name__ == "__main__":
    main()
