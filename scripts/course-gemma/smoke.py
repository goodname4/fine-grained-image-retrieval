"""Exercise the installed Streamlit demo against its real index with network calls blocked."""

import json
from ipaddress import ip_address
from pathlib import Path
import socket
from unittest.mock import patch

from PIL import Image
from streamlit.testing.v1 import AppTest


def loopback_only(connect):
    def guarded(sock, endpoint):
        if isinstance(endpoint, tuple) and ip_address(endpoint[0]).is_loopback:
            return connect(sock, endpoint)
        raise AssertionError(f"Unexpected non-loopback connection: {endpoint!r}")

    return guarded


def main():
    src = Path(__file__).resolve().parent
    root = src.parents[1]
    replay = json.loads((root / "gemma-preview" / "replay.json").read_text(encoding="utf-8"))
    app = AppTest.from_file(str(src / "app.py"), default_timeout=120).run()
    assert not app.exception
    assert app.metric[1].value == "82.20%" and app.metric[2].value == "81.80%"
    assert "刘明昊、赵佳中、宋福岩、刘子铭" in app.caption[0].value
    assert app.expander[0].label == "本组研究 · CLIP 文本 LoRA"
    assert app.text_input[0].label == "输入中文或英文描述"
    local_connect = loopback_only(socket.socket.connect)
    local_connect_ex = loopback_only(socket.socket.connect_ex)
    with patch.object(socket.socket, "connect", local_connect), patch.object(socket.socket, "connect_ex", local_connect_ex):
        for result in replay["results"]:
            app.text_input[0].set_value(result["query"])
            app.button[0].click().run()
            assert not app.exception and not app.error and not app.warning
            live = app.session_state["result"]
            assert live["model"] == replay["model"] and live["revision"] == replay["revision"]
            assert live["query"] == result["query"] and live["split"] == "val"
            assert [hit["image_id"] for hit in live["hits"]] == [hit["image_id"] for hit in result["hits"]]
            for hit in live["hits"]:
                assert set(hit) == {"image_id", "score"}
                with Image.open(root / "data" / "images" / (hit["image_id"] + ".jpg")) as image:
                    image.verify()
        english = next(result for result in replay["results"] if result["query"] == "a man running")
        app.text_input[0].set_value("一个男人在跑步")
        app.button[0].click().run()
        assert not app.exception and not app.error and not app.warning
        assert app.session_state["result"]["hits"][0]["image_id"] == english["hits"][0]["image_id"]
        app.text_input[0].set_value("   ")
        app.button[0].click().run()
        assert not app.exception and app.info
    print("Verified the study labels, three replay queries, a Chinese query and empty-query behavior.")


if __name__ == "__main__":
    main()
