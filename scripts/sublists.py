"""TOEFL 子分類的字表。表內的字一律收錄並掛 TOEFL，不受英式拼法與複數規則剔除。

字表一行一個字。新增子分類時，這裡與 src/types/word.ts 的 SUB_TAGS 都要加。
"""

from pathlib import Path

FILES = {"紅寶書": "toefl_book_words.txt", "聖經": "toefl_bible_words.txt"}


def load() -> dict[str, set[str]]:
    folder = Path(__file__).parent
    return {
        name: {w.strip() for w in (folder / file).read_text(encoding="utf-8").splitlines() if w.strip()}
        for name, file in FILES.items()
    }


def mark(words, lists: dict[str, set[str]]) -> dict[str, list[str]]:
    """回傳單字 → 子分類。大小寫完全相同的優先，否則不分大小寫比對。"""
    by_lower = {w.lower(): w for w in words}
    marks: dict[str, list[str]] = {}
    for name, listed in lists.items():
        for word in {w if w in words else by_lower.get(w.lower()) for w in listed}:
            marks.setdefault(word, []).append(name)
    return marks


def field(names: list[str]) -> str:
    """words.ts 裡的 subtags 欄位。"""
    return f", subtags: [{', '.join(repr(n) for n in names)}]" if names else ""
