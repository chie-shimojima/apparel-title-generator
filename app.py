"""アパレル商品画像からメルカリ出品タイトルを自動生成する Streamlit アプリ"""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from analyzer import create_analyzer
from keywords import CATEGORY_LABELS, KEYWORDS
from title_builder import MAX_TITLE_LENGTH, build_title

load_dotenv()

st.set_page_config(
    page_title="メルカリタイトル自動生成",
    page_icon="👗",
    layout="centered",
)

st.title("👗 メルカリ出品タイトル自動生成")
st.caption("アパレル商品画像をアップロードすると、AIがキーワードを分析して40文字以内のタイトルを生成します。")

with st.sidebar:
    st.header("⚙️ 設定")
    provider = st.selectbox(
        "AIプロバイダー",
        options=["gemini", "openai"],
        format_func=lambda x: "Google Gemini（推奨）" if x == "gemini" else "OpenAI GPT-4o",
    )

    if provider == "gemini":
        api_key = st.text_input(
            "Gemini APIキー",
            value=os.environ.get("GEMINI_API_KEY", ""),
            type="password",
            help="https://aistudio.google.com/apikey で取得",
        )
        model = st.selectbox("モデル", ["gemini-2.5-flash", "gemini-2.0-flash"])
    else:
        api_key = st.text_input(
            "OpenAI APIキー",
            value=os.environ.get("OPENAI_API_KEY", ""),
            type="password",
            help="https://platform.openai.com/api-keys で取得",
        )
        model = st.selectbox("モデル", ["gpt-4o-mini", "gpt-4o"])

    st.divider()
    with st.expander("キーワードリストを確認"):
        for key, words in KEYWORDS.items():
            st.markdown(f"**{CATEGORY_LABELS[key]}**")
            st.caption("、".join(words))

col1, col2 = st.columns([1, 1])

with col1:
    uploaded = st.file_uploader(
        "商品画像をアップロード",
        type=["jpg", "jpeg", "png", "webp"],
        help="アパレル商品の正面または全体が写った画像を推奨",
    )
    if uploaded:
        st.image(uploaded, caption="アップロード画像", use_container_width=True)

with col2:
    brand = st.text_input("ブランド名 *", placeholder="例: ザラ、ユニクロ")
    feature_override = st.selectbox(
        "特徴ワード（商品状態）",
        ["AIに任せる"] + KEYWORDS["feature"],
        help="新品・美品などは画像から判断できないため、手動指定を推奨します",
    )
    size = st.selectbox(
        "サイズ",
        ["", "XS", "S", "M", "L", "XL", "XXL", "FREE", "36", "38", "40"],
        index=0,
    )
    custom_size = st.text_input("サイズ（自由入力）", placeholder="上記以外の場合")
    if custom_size:
        size = custom_size

generate = st.button("🚀 タイトルを生成", type="primary", use_container_width=True)

if generate:
    if not uploaded:
        st.error("商品画像をアップロードしてください。")
    elif not brand.strip():
        st.error("ブランド名を入力してください。")
    elif not api_key.strip():
        st.error("APIキーをサイドバーに入力してください。")
    else:
        with st.spinner("AIが画像を分析中..."):
            try:
                image_bytes = uploaded.read()
                mime_type = uploaded.type or "image/jpeg"

                analyzer = create_analyzer(provider, api_key=api_key.strip(), model=model)
                selection = analyzer.analyze(image_bytes, mime_type)

                if feature_override != "AIに任せる":
                    selection.feature = [feature_override]

                title, dropped = build_title(selection, brand.strip(), size)

                st.success("タイトル生成完了！")

                st.subheader("📝 生成タイトル")
                char_count = len(title)
                color = "green" if char_count <= MAX_TITLE_LENGTH else "red"
                st.markdown(f"### `{title}`")
                st.markdown(
                    f"文字数: :{color}[**{char_count}** / {MAX_TITLE_LENGTH}文字]"
                )

                st.code(title, language=None)

                st.subheader("🏷️ 選択されたキーワード")
                data = selection.model_dump()
                cols = st.columns(2)
                for i, (key, words) in enumerate(data.items()):
                    label = CATEGORY_LABELS[key]
                    display = "、".join(words) if words else "（該当なし）"
                    cols[i % 2].markdown(f"**{label}**: {display}")

                if dropped:
                    st.info(
                        f"文字数制限のため未採用: {', '.join(dropped)}"
                    )

            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
                st.caption("APIキー・ネットワーク接続・画像形式をご確認ください。")

st.divider()
st.markdown(
    """
**出力フォーマット**
`【目を引く特徴ワード】` + ブランド名 + アイテム別キーワード + カラー + サイズ

例: `【極美品】ザラ ボウタイ ボリューム袖 ブラウス ピンク M`
"""
)
