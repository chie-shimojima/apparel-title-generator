"""画像認識AIによるキーワード抽出"""

from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from keywords import KEYWORDS


class KeywordSelection(BaseModel):
    """AIが選択したキーワード（各カテゴリ1〜2個）"""

    material: list[str] = Field(default_factory=list, max_length=2)
    design: list[str] = Field(default_factory=list, max_length=2)
    item: list[str] = Field(default_factory=list, max_length=2)
    length: list[str] = Field(default_factory=list, max_length=2)
    silhouette: list[str] = Field(default_factory=list, max_length=2)
    style: list[str] = Field(default_factory=list, max_length=2)
    color: list[str] = Field(default_factory=list, max_length=2)
    shape: list[str] = Field(default_factory=list, max_length=2)
    season: list[str] = Field(default_factory=list, max_length=2)
    feature: list[str] = Field(default_factory=list, max_length=2)
    pattern: list[str] = Field(default_factory=list, max_length=2)


def _build_prompt() -> str:
    """キーワード選択用プロンプトを生成"""
    lines = [
        "あなたはアパレル商品の画像分析の専門家です。",
        "アップロードされた商品画像を分析し、以下のキーワードリストから、",
        "画像に合致するワードを各カテゴリから1〜2個ずつ選択してください。",
        "",
        "【重要ルール】",
        "- リストにないワードは絶対に使用しないでください",
        "- 該当するものがないカテゴリは空配列 [] にしてください",
        "- 各カテゴリは最大2個まで",
        "- 色・素材・デザイン・アイテム種類を特に注意深く分析してください",
        "",
        "【キーワードリスト】",
    ]
    for key, words in KEYWORDS.items():
        lines.append(f"- {key}: {', '.join(words)}")
    return "\n".join(lines)


def _validate_selection(selection: KeywordSelection) -> KeywordSelection:
    """選択されたキーワードがリスト内にあるか検証し、無効なものを除外"""
    validated: dict[str, list[str]] = {}
    for category, selected in selection.model_dump().items():
        allowed = set(KEYWORDS[category])
        validated[category] = [w for w in selected if w in allowed][:2]
    return KeywordSelection(**validated)


class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, image_bytes: bytes, mime_type: str) -> KeywordSelection:
        ...


class GeminiAnalyzer(BaseAnalyzer):
    """Google Gemini API による画像分析"""

    def __init__(self, api_key: str | None = None, model: str = "gemini-2.5-flash"):
        from google import genai

        self._client = genai.Client(api_key=api_key or os.environ.get("GEMINI_API_KEY"))
        self._model = model

    def analyze(self, image_bytes: bytes, mime_type: str) -> KeywordSelection:
        from google.genai import types

        response = self._client.models.generate_content(
            model=self._model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                _build_prompt(),
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=KeywordSelection,
                temperature=0.2,
            ),
        )
        raw = json.loads(response.text)
        return _validate_selection(KeywordSelection(**raw))


class OpenAIAnalyzer(BaseAnalyzer):
    """OpenAI API による画像分析"""

    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"))
        self._model = model

    def analyze(self, image_bytes: bytes, mime_type: str) -> KeywordSelection:
        import base64

        b64 = base64.b64encode(image_bytes).decode("utf-8")
        schema = KeywordSelection.model_json_schema()

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime_type};base64,{b64}"},
                        },
                        {"type": "text", "text": _build_prompt()},
                    ],
                }
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "keyword_selection",
                    "schema": schema,
                    "strict": True,
                },
            },
            temperature=0.2,
        )
        raw = json.loads(response.choices[0].message.content)
        return _validate_selection(KeywordSelection(**raw))


def create_analyzer(provider: str, api_key: str | None = None, **kwargs: Any) -> BaseAnalyzer:
    """プロバイダー名からアナライザーを生成"""
    if provider == "gemini":
        return GeminiAnalyzer(api_key=api_key, **kwargs)
    if provider == "openai":
        return OpenAIAnalyzer(api_key=api_key, **kwargs)
    raise ValueError(f"未対応のプロバイダー: {provider}")
