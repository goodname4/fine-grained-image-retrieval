"""EmbeddingGemma 2 encoder and portable exact retrieval index."""

import hashlib
import json
from pathlib import Path


def read_json(path):
    with Path(path).open(encoding="utf-8") as file:
        return json.load(file)


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode_model(directory, device):
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(min(torch.get_num_threads(), 8))
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    return SentenceTransformer(str(directory), device=device, local_files_only=True,
                               config_kwargs={"audio_config": None}, model_kwargs={"dtype": dtype})


def encode(model, inputs, batch_size):
    return model.encode(inputs, batch_size=batch_size, normalize_embeddings=True,
                        convert_to_tensor=True, show_progress_bar=False).float().cpu()


def index_data(path):
    import numpy as np

    with np.load(path, allow_pickle=False) as archive:
        ids = archive["image_ids"].tolist()
        vectors = archive["vectors"]
    if (len(ids) != 1000 or len(set(ids)) != len(ids) or vectors.shape != (1000, 768)
            or not np.isfinite(vectors).all()):
        raise ValueError("Invalid EmbeddingGemma 2 gallery index.")
    return ids, vectors


class Retrieval:
    def __init__(self, root):
        self.root = Path(root)
        assets = self.root / "gemma-assets"
        receipt = read_json(assets / "gallery-receipt.json")
        self.release = read_json(assets / "release.json")
        index = assets / "gallery.npz"
        if receipt["revision"] != self.release["revision"] or digest(index) != receipt["index_sha256"]:
            raise ValueError("Model and gallery index do not match the submission receipt.")
        self.ids, self.vectors = index_data(index)
        self.model = encode_model(self.root / "models" / "embeddinggemma-2", "cpu")

    def search(self, query, top_k):
        import numpy as np

        query = query.strip()
        if not query:
            raise ValueError("请输入要检索的文字。")
        if not 1 <= top_k <= len(self.ids):
            raise ValueError("Top-K 超出图库范围。")
        scores = encode(self.model, [query], 1).numpy()[0] @ self.vectors.T
        order = np.argsort(-scores, kind="stable")[:top_k]
        return [{"image_id": self.ids[i], "score": float(scores[i])} for i in order]
