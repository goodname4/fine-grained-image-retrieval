"""Streamlit entry point for the EmbeddingGemma 2 course submission."""

import json
from pathlib import Path

import streamlit as st

from engine import Retrieval, read_json


ROOT = Path(__file__).resolve().parents[2]


@st.cache_resource(show_spinner=False)
def get_retrieval():
    return Retrieval(ROOT)


def main():
    team = read_json(Path(__file__).with_name("team.json"))
    val = read_json(ROOT / "gemma-assets" / "val-metrics.json")
    test = read_json(ROOT / "gemma-assets" / "test-metrics.json")
    st.set_page_config(page_title="细粒度图文检索 · NLP5组", layout="wide")
    st.title("细粒度图文检索")
    st.caption(team["group"] + " · " + "、".join(team["members"]))
    with st.expander("本组研究 · CLIP 文本 LoRA"):
        st.write("N0–N3 比较全句对齐、全句负例、组件监督和同义一致性。缩减范围的测试中，"
                 "四组首图命中率约为 53.84%，未检出稳定提升。")
    st.write("公开模型演示 · EmbeddingGemma 2 · Flickr8k 验证图库")
    st.caption("使用 Google DeepMind 发布的预训练权重。以下指标来自英文查询。")
    left, middle, right = st.columns(3)
    left.metric("图库图片", val["gallery_count"])
    middle.metric("验证集首图命中率", f"{val['recall']['R@1']:.2%}")
    right.metric("测试集首图命中率", f"{test['recall']['R@1']:.2%}")
    with st.form("search"):
        query = st.text_input("输入中文或英文描述", "a man running", max_chars=1024)
        top_k = st.slider("返回图片数", 1, 20, 5)
        submitted = st.form_submit_button("检索", type="primary")
    if submitted:
        st.session_state.pop("result", None)
        if not query.strip():
            st.info("请输入要检索的文字。")
            return
        try:
            with st.spinner("正在本地检索…"):
                retrieval = get_retrieval()
                hits = retrieval.search(query, top_k)
            st.session_state["result"] = {"query": query.strip(), "model": retrieval.release["model_id"],
                                          "revision": retrieval.release["revision"], "split": "val", "hits": hits}
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            st.error(f"检索启动失败。请重新运行 install.cmd。\n\n{exc}")
            return
    result = st.session_state.get("result")
    if result:
        st.text(f"本次查询  {result['query']}")
        st.download_button("导出结果 JSON", json.dumps(result, ensure_ascii=False, indent=2),
                           file_name="retrieval-results.json", mime="application/json")
        st.caption("相似度用于排列图片。")
        columns = st.columns(min(5, len(result["hits"])))
        for rank, hit in enumerate(result["hits"], 1):
            image = ROOT / "data" / "images" / f"{hit['image_id']}.jpg"
            with columns[(rank - 1) % len(columns)]:
                st.markdown(f"**第 {rank} 名** · {hit['score']:.4f}")
                if image.is_file():
                    st.image(str(image), width="stretch")
                else:
                    st.warning("缺少本地图片，请重新运行 install.cmd。")
                st.caption(hit["image_id"])


if __name__ == "__main__":
    main()
