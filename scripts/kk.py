"""把 CMUdict（ARPAbet）轉成 KK 音標。

字典沒有的字，只用原形加規則字尾推得出來時才給音標，其餘留空。
"""

import re
from pathlib import Path

VOWELS = {
    "AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ", "EH": "ɛ", "ER": "ɝ",
    "EY": "e", "IH": "ɪ", "IY": "i", "OW": "o", "OY": "ɔɪ", "UH": "ʊ", "UW": "u",
}
CONSONANTS = {
    "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "F": "f", "G": "g", "HH": "h", "JH": "dʒ", "K": "k",
    "L": "l", "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "r", "S": "s", "SH": "ʃ", "T": "t",
    "TH": "θ", "V": "v", "W": "w", "Y": "j", "Z": "z", "ZH": "ʒ",
}
# 可以當音節開頭的子音組合，決定重音符號的位置
ONSETS = {
    tuple(cluster.split())
    for cluster in (
        "P L,P R,B L,B R,T R,D R,K L,K R,G L,G R,F L,F R,TH R,SH R,T W,D W,K W,G W,S W,S L,S M,"
        "S N,S P,S T,S K,S F,S P L,S P R,S T R,S K R,S K W,P Y,B Y,F Y,V Y,M Y,K Y,G Y,HH Y,"
        "S P Y,S K Y"
    ).split(",")
}
STRESS = {"1": "ˋ", "2": "ˏ"}

Phones = list[str]


def load(path: Path) -> dict[str, list[Phones]]:
    cmu: dict[str, list[Phones]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        word, *phones = line.split("#")[0].split()
        cmu.setdefault(re.sub(r"\(\d+\)$", "", word), []).append(phones)
    return cmu


def symbol(phone: str) -> str:
    base = phone.rstrip("012")
    if base not in VOWELS:
        return CONSONANTS[base]
    if phone[-1] == "0":
        return {"AH": "ə", "ER": "ɚ", "IY": "ɪ"}.get(base, VOWELS[base])
    return VOWELS[base]


def to_kk(phones: Phones) -> str:
    vowels = [i for i, p in enumerate(phones) if p[-1].isdigit()]
    # 少數詞條標了兩個主重音，只保留最後一個，其餘降為次重音
    primary = [i for i in vowels if phones[i].endswith("1")]
    phones = [p[:-1] + "2" if i in primary[:-1] else p for i, p in enumerate(phones)]
    marks = {}
    if len(vowels) > 1:
        previous = -1
        for vowel in vowels:
            mark = STRESS.get(phones[vowel][-1])
            if mark:
                start = vowel
                if previous < 0:
                    start = 0
                else:
                    cluster = phones[previous + 1 : vowel]
                    for size in range(len(cluster), 0, -1):
                        tail = tuple(cluster[-size:])
                        if (size == 1 and tail[0] != "NG") or tail in ONSETS:
                            start = vowel - size
                            break
                marks[start] = mark
            previous = vowel
    return "".join(marks.get(i, "") + symbol(p) for i, p in enumerate(phones))


def plural(phones: Phones) -> Phones:
    last = phones[-1]
    if last in ("S", "Z", "SH", "ZH", "CH", "JH"):
        return [*phones, "IH0", "Z"]
    return [*phones, "S" if last in ("P", "T", "K", "F", "TH") else "Z"]


def past(phones: Phones) -> Phones:
    last = phones[-1]
    if last in ("T", "D"):
        return [*phones, "IH0", "D"]
    return [*phones, "T" if last in ("P", "K", "F", "TH", "S", "SH", "CH") else "D"]


def adverb(phones: Phones) -> Phones:
    # full + ly、real + ly 之類只發一個 L
    return [*phones, "IY0"] if phones[-1] == "L" else [*phones, "L", "IY0"]


SUFFIXES = {
    "ly": adverb,
    "ness": lambda p: [*p, "N", "AH0", "S"],
    "less": lambda p: [*p, "L", "AH0", "S"],
    "ment": lambda p: [*p, "M", "AH0", "N", "T"],
    "ful": lambda p: [*p, "F", "AH0", "L"],
}


def derive(word: str, lemma: str | None, cmu: dict[str, list[Phones]]) -> list[Phones]:
    # 詞形變化：原形由字典提供，不靠拼字猜
    if lemma and lemma in cmu:
        for ending, rule in (
            ("ing", lambda p: [*p, "IH0", "NG"]),
            ("est", lambda p: [*p, "AH0", "S", "T"]),
            ("er", lambda p: [*p, "ER0"]),
            ("ed", past),
            ("s", plural),
        ):
            if word.endswith(ending) and word[:2] == lemma[:2]:
                return [rule(phones) for phones in cmu[lemma]]
    for ending, rule in SUFFIXES.items():
        base = word.removesuffix(ending)
        if base == word or len(base) < 3:
            continue
        if base.endswith("i"):
            base = base[:-1] + "y"
        if base in cmu:
            return [rule(phones) for phones in cmu[base]]
    return []


def transcribe(word: str, lemma: str | None, cmu: dict[str, list[Phones]]) -> list[str]:
    key = word.lower()
    found = cmu.get(key) or derive(key, lemma and lemma.lower(), cmu)
    return list(dict.fromkeys(to_kk(phones) for phones in found))
