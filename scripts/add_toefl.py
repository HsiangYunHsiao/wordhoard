"""從公開的托福字表補字，並掛上 TOEFL 標籤。

python3 scripts/add_toefl.py <字表資料夾> <參考資料夾>
  只改了子分類字表時，字表資料夾填 -，沿用現有的 toefl_words.txt
  字表資料夾：tpo.tsv、hf2026.tsv、terms2026.json、disc.json、t1791.txt、t1925.txt、
              kyle.txt、wt.csv、youdao.zip、xdf.zip
  參考資料夾：words.txt、varcon.txt、cmudict.dict、wordnet.zip
來源網址見 SOURCES。收集到的字存成 scripts/toefl_words.txt，再併入 src/data/words.ts。
子分類字表（見 sublists.py）也會一併併入並掛上子分類。
"""

import csv
import json
import re
import sys
import zipfile
from pathlib import Path

import kk
import plurals
import sublists

KIM = "https://raw.githubusercontent.com/KimRasak/toefl-vocab/HEAD/workspace/data/"
KAJ = "https://raw.githubusercontent.com/kajweb/dict/HEAD/book/"
SOURCES = {
    "tpo.tsv": KIM + "vocabulary/tpo_listening_vocab.tsv",
    "t1791.txt": KIM + "vocabulary/my-tofel-1791words-words.txt",
    "t1925.txt": KIM + "vocabulary/my-tofel-1925words-words.txt",
    "hf2026.tsv": KIM + "vocabulary/toefl-2026-high-freq-vocab.tsv",
    "disc.json": KIM + "analysis/high_frequency_discipline_words.json",
    "terms2026.json": KIM + "analysis/toefl2026_exam_terms.json",
    "youdao.zip": KAJ + "1521164640451_TOEFL_2.zip",
    "xdf.zip": KAJ + "1521164667985_TOEFL_3.zip",
    "wt.csv": "https://raw.githubusercontent.com/wutao667/english-vocab-lists/HEAD/toefl/"
    "TOEFL%E5%8D%95%E8%AF%8D%E8%A1%A8_5072%E8%AF%8D.csv",
    "kyle.txt": "https://raw.githubusercontent.com/KyleBing/english-vocabulary/HEAD/"
    "6%20%E6%89%98%E7%A6%8F-%E4%B9%B1%E5%BA%8F.txt",
}

ROOT = Path(__file__).resolve().parent.parent
CHUNK = 2000
ORDER = ["GEPT", "SAT", "TOEIC", "TOEFL", "GMAT", "GRE", "美式"]

# 來源寫成小寫的專有名詞
CAPITALIZE = set("""
appalachian carboniferous caucasian columbian cretaceous egyptian everest freudian gibraltar gondwanaland
holocene jurassic keplerian londoner mesopotamian micronesian miocene mormon neptune nile oxfordshire
permian persian peruvian pluto puritan quaker scandinavia scandinavian sumerian triassic uranus venus
viennese virgo
""".split())
# 來源裡的錯字
BLOCK = {"Lowa", "lowa"}


def collect(folder: Path) -> set[str]:
    def text(name: str) -> str:
        return (folder / name).read_text(encoding="utf-8-sig", errors="replace")

    found: list[str] = []
    for name in ("t1791.txt", "t1925.txt", "kyle.txt", "hf2026.tsv"):
        found += [line.split("\t")[0] for line in text(name).splitlines() if not line.startswith("#")]
    found += [row["word"] for row in csv.DictReader(text("tpo.tsv").splitlines(), delimiter="\t")]
    found += [row["单词"] for row in csv.DictReader(text("wt.csv").splitlines())]
    found += list(json.loads(text("disc.json"))["words"])
    for group in json.loads(text("terms2026.json"))["groups"]:
        found += list(group["words"])
    for name in ("youdao.zip", "xdf.zip"):
        with zipfile.ZipFile(folder / name) as archive:
            for member in archive.namelist():
                lines = archive.read(member).decode("utf-8").splitlines()
                found += [json.loads(line)["headWord"] for line in lines if line.strip()]

    # 只收單一詞（片語不算），至少三個字母
    words = {w for w in (x.strip() for x in found) if re.fullmatch(r"[A-Za-z][A-Za-z'\-]+[A-Za-z]", w)}
    return {w.capitalize() if w in CAPITALIZE else w for w in words - BLOCK}


def british_only(path: Path) -> set[str]:
    american, british = set(), set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            continue
        for chunk in line.split("|")[0].split(" / "):
            if ":" in chunk:
                codes, word = chunk.split(":", 1)
                if "A" in codes.split():
                    american.add(word.strip())
                if {"B", "Z"} & set(codes.split()):
                    british.add(word.strip())
    return british - american


def main() -> None:
    folder, reference = Path(sys.argv[1]), Path(sys.argv[2])
    cmu = kk.load(reference / "cmudict.dict")
    spellings = {w.lower() for w in (reference / "words.txt").read_text(encoding="utf-8").split()}
    british = british_only(reference / "varcon.txt")

    # 拼字要能在原始字表或發音字典查到，避免把來源的錯字收進來
    saved = ROOT / "scripts/toefl_words.txt"
    if str(folder) == "-":
        collected = saved.read_text(encoding="utf-8").split()
    else:
        collected = sorted(
            (
                w
                for w in collect(folder)
                if w.lower() not in british and (w.lower() in spellings or w.lower() in cmu)
            ),
            key=lambda w: (w.lower(), w),
        )
        saved.write_text("\n".join(collected) + "\n", encoding="utf-8")

    target = ROOT / "src/data/words.ts"
    row = re.compile(r"""^  \{ word: (["'])(.*?)\1, (?:kk: \[(.*?)\], )?tags: \[(.*?)\](?:, subtags: \[.*?\])? \},$""")
    entries = {}
    for line in target.read_text(encoding="utf-8").splitlines():
        if match := row.match(line):
            entries[match[2]] = [match[3], re.findall(r"'(.*?)'", match[4])]
    by_lower = {w.lower(): w for w in entries}

    lists = sublists.load()
    listed = set().union(*lists.values())

    tagged, added = 0, []
    for word in sorted({*collected, *listed}, key=lambda w: (w.lower(), w)):
        # 大小寫完全相同的優先
        existing = word if word in entries else by_lower.get(word.lower())
        if existing is None:
            added.append(word)
            by_lower[word.lower()] = word
        elif existing in entries and "TOEFL" not in entries[existing][1]:
            entries[existing][1] = sorted([*entries[existing][1], "TOEFL"], key=ORDER.index)
            tagged += 1

    # 新字同樣套用「單純複數不收」
    dropped = plurals.plain_plurals([*entries, *added], reference / "wordnet.zip")
    added = [w for w in added if w not in dropped - listed]
    for word in added:
        sounds = ", ".join(f"'{s}'" for s in kk.transcribe(word, None, cmu))
        entries[word] = [sounds or None, ["TOEFL"]]

    # 子分類一律依書的字表重新標記
    marks = sublists.mark(entries, lists)

    rows = []
    for word in sorted(entries, key=lambda w: (w.lower(), w)):
        sounds, tags = entries[word]
        quoted = f'"{word}"' if "'" in word else f"'{word}'"
        kk_field = f"kk: [{sounds}], " if sounds else ""
        labels = ", ".join(f"'{t}'" for t in tags)
        subtags = sublists.field(marks.get(word, []))
        rows.append(f"  {{ word: {quoted}, {kk_field}tags: [{labels}]{subtags} }},")

    lines = ["// 由 scripts/build_words.py 產生", "import type { WordEntry } from '@/types/word'"]
    parts = []
    for start in range(0, len(rows), CHUNK):
        parts.append(f"part{len(parts)}")
        lines += ["", f"const {parts[-1]}: WordEntry[] = [", *rows[start : start + CHUNK], "]"]
    lines += ["", f"export const words: WordEntry[] = [{', '.join('...' + p for p in parts)}]"]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("collected", len(collected), "newly tagged", tagged, "added", len(added), "total", len(rows))
    print(" ".join(added))


if __name__ == "__main__":
    main()
