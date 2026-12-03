"""Download and verify the exact EmbeddingGemma 2 files used by the demo."""

from pathlib import Path

from engine import digest, read_json


def main():
    from huggingface_hub import snapshot_download

    root = Path(__file__).resolve().parents[2]
    release = read_json(root / "gemma-assets" / "release.json")
    model_dir = root / "models" / "embeddinggemma-2"
    manifest = release["model_files"]
    needed = [name for name, expected in manifest.items()
              if not (model_dir / name).is_file() or digest(model_dir / name) != expected]
    if needed:
        print(f"Downloading {len(needed)} pinned model files (up to 1.5 GB)...", flush=True)
        snapshot_download(release["model_id"], revision=release["revision"], local_dir=model_dir,
                          allow_patterns=needed, force_download=any((model_dir / name).exists() for name in needed))
    for name, expected in manifest.items():
        if digest(model_dir / name) != expected:
            raise ValueError(f"Model file failed the SHA-256 check: {name}")
    print("EmbeddingGemma 2 model files verified.", flush=True)


if __name__ == "__main__":
    main()
