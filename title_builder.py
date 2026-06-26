"""選択キーワードから40文字以内のメルカリタイトルを生成"""

from __future__ import annotations

from analyzer import KeywordSelection

MAX_TITLE_LENGTH = 40

# タイトル中間部分に入れるキーワードの優先順位（高いほど先に採用）
_KEYWORD_PRIORITY = [
    ("item", 1),
    ("design", 2),
    ("material", 3),
    ("silhouette", 4),
    ("style", 5),
    ("pattern", 6),
    ("length", 7),
    ("shape", 8),
    ("season", 9),
]


def _shorten_color(color: str) -> str:
    """カラー表記を短くする（文字数節約）"""
    shortcuts = {
        "黒（ブラック）": "黒",
        "白（ホワイト、アイボリー）": "白",
        "チェック（ギンガム、グレンチェック）": "チェック",
        "春物（春服）": "春物",
        "夏物（夏服）": "夏物",
        "秋物（秋服）": "秋物",
        "冬物（冬服）": "冬物",
    }
    return shortcuts.get(color, color)


def _collect_middle_keywords(selection: KeywordSelection) -> list[str]:
    """アイテム関連キーワードを優先順位順に収集（重複除去）"""
    data = selection.model_dump()
    ordered: list[str] = []
    seen: set[str] = set()

    for category, _ in sorted(_KEYWORD_PRIORITY, key=lambda x: x[1]):
        for word in data.get(category, []):
            if word and word not in seen:
                seen.add(word)
                ordered.append(word)
    return ordered


def build_title(
    selection: KeywordSelection,
    brand: str,
    size: str = "",
) -> tuple[str, list[str]]:
    """
    タイトルを生成する。

    フォーマット: 【特徴ワード】+ ブランド名 + アイテム別キーワード + カラー + サイズ

    Returns:
        (タイトル文字列, 採用しなかったキーワードのリスト)
    """
    brand = brand.strip()
    size = size.strip()

    feature = selection.feature[0] if selection.feature else ""
    color = _shorten_color(selection.color[0]) if selection.color else ""
    middle_keywords = _collect_middle_keywords(selection)

    prefix = f"【{feature}】" if feature else ""
    fixed = f"{prefix}{brand}"
    suffix_parts = [p for p in [color, size] if p]

    def assemble(keywords: list[str]) -> str:
        parts = [fixed, *keywords, *suffix_parts]
        return " ".join(p for p in parts if p)

    used: list[str] = []
    title = assemble([]) if suffix_parts else fixed

    for kw in middle_keywords:
        candidate = assemble(used + [kw])
        if len(candidate) <= MAX_TITLE_LENGTH:
            used.append(kw)
            title = candidate
        else:
            break

    if not used and middle_keywords:
        title = assemble([middle_keywords[0]])
        if len(title) > MAX_TITLE_LENGTH:
            title = assemble([])
            used = []

    dropped = [kw for kw in middle_keywords if kw not in used]
    for kw in dropped[:]:
        candidate = assemble(used + [kw])
        if len(candidate) <= MAX_TITLE_LENGTH:
            used.append(kw)
            dropped.remove(kw)
            title = candidate

    while len(title) > MAX_TITLE_LENGTH and used:
        used.pop()
        title = assemble(used)

    if len(title) > MAX_TITLE_LENGTH and brand:
        for length in range(len(brand) - 1, 0, -1):
            fixed_short = f"{prefix}{brand[:length]}"
            candidate = " ".join(p for p in [fixed_short, *used, *suffix_parts] if p)
            if len(candidate) <= MAX_TITLE_LENGTH:
                title = candidate
                break

    if len(title) > MAX_TITLE_LENGTH:
        title = title[:MAX_TITLE_LENGTH]

    not_used = [kw for kw in middle_keywords if kw not in used]
    return title, not_used
