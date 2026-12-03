"""Fetch and verify only the Flickr8k validation gallery and its CLIP encoder."""
import argparse
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fgir.data import file_digest
from fgir.download import download_archive
from fgir.encoding import prepare_model, weights_digest
from fgir.files import read_json, write_json
from fgir.handoff import load_split
from fgir.semantic_data import source_context, verify_source_image


CLIP_SOURCE = "openai/clip-vit-base-patch32"
CLIP_REVISION = "3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268"
CLIP_FILES = (
    "config.json", "preprocessor_config.json", "pytorch_model.bin",
    "merges.txt", "special_tokens_map.json", "tokenizer.json", "tokenizer_config.json", "vocab.json",
)
DEMO_CONFIG = "artifacts/c-v2/released-pilot-20261201-v1/demo-val/config.json"


def prepare_clip(encoder, expected_digest, offline):
    if encoder.exists():
        if weights_digest(encoder) != expected_digest:
            raise ValueError(f"Existing CLIP weights differ from the demo index: {encoder}")
        return

    from huggingface_hub import snapshot_download
    print("Preparing the pinned CLIP base model...", flush=True)
    snapshot = snapshot_download(CLIP_SOURCE, revision=CLIP_REVISION, allow_patterns=CLIP_FILES,
                                 local_files_only=offline)
    encoder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".clip-course-", dir=encoder.parent) as temporary:
        verified = Path(temporary) / "encoder"
        receipt = prepare_model(snapshot, verified)
        if receipt["weights_sha256"] != expected_digest:
            raise ValueError("Downloaded CLIP weights do not match the prepared index.")
        receipt["source"] = CLIP_SOURCE
        receipt["source_revision"] = CLIP_REVISION
        receipt.pop("model_dir", None)
        write_json(verified / "receipt.json", receipt)
        verified.rename(encoder)


def prepare_gallery(root, bundle, data_root, offline):
    context = source_context(bundle)
    rows = load_split(bundle, "val")
    pending = []
    for row in rows:
        path = Path(row["path"])
        if path.parent != Path("images"):
            raise ValueError(f"Unexpected gallery image location: {path}")
        if (data_root / path).is_file():
            verify_source_image(context, row["image_id"], data_root)
        else:
            pending.append(row)

    if pending:
        name = "Flickr8k_Dataset.zip"
        source = read_json(root / "configs/data/flickr8k-source.json")["archives"][name]
        archive = data_root / "downloads" / name
        archive.parent.mkdir(parents=True, exist_ok=True)
        if offline and not archive.is_file():
            raise FileNotFoundError(f"Copy the verified source archive to {archive} for offline setup.")
        print(f"Preparing {len(pending)} missing validation images from the Flickr8k archive...", flush=True)
        download_archive(source["url"], archive, source["bytes"])
        if file_digest(archive) != source["sha256"]:
            raise ValueError("Flickr8k source archive does not match the recorded digest.")
        destination = data_root / "images"
        destination.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive) as attachments, TemporaryDirectory(prefix=".gallery-", dir=destination) as scratch:
            for row in pending:
                basename = Path(row["path"]).name
                staged = Path(scratch) / basename
                with attachments.open(f"Flicker8k_Dataset/{basename}") as source_file, staged.open("xb") as file:
                    shutil.copyfileobj(source_file, file)
                if file_digest(staged) != context["inventory"][row["image_id"]]["file_sha256"]:
                    raise ValueError(f"Gallery image differs from the fixed inventory: {basename}")
                staged.rename(destination / basename)

    print(f"Verified {len(rows)} validation gallery images.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--offline", action="store_true", help="Use locally cached source assets only")
    parser.add_argument("--gallery-only", action="store_true", help="Prepare the validation images without CLIP")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.gallery_only:
        prepare_gallery(root, root / "data/prepared/flickr8k-v1", root / "data", args.offline)
        return
    settings = read_json(root / DEMO_CONFIG)
    model = settings["models"]["E0"]
    e0 = read_json(root / (model["index"] + ".meta.json"))
    prepare_gallery(root, root / settings["bundle"], root / settings["data_root"], args.offline)
    prepare_clip(root / model["encoder"], e0["weights_sha256"], args.offline)
    print("Ready. Run start-course-demo.cmd to start the live demo.", flush=True)


if __name__ == "__main__":
    main()
