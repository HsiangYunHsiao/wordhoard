"""剔除沒有額外詞義的複數名詞（abdomens 之類）。

以 WordNet 判斷：有獨立詞義的複數（glasses、goods、customs）會被單獨收錄。
只處理加 -s / -es / -ies / -ves 的規則複數；children、mice 這類不規則複數保留。

單獨執行：python3 scripts/plurals.py <wordnet.zip>，直接處理 src/data/words.ts
"""

import re
import sys
import zipfile
from pathlib import Path

import sublists

# WordNet 沒收、但複數形有自己意思或只用複數的字，以及長得像複數的功能詞
KEEP = set("""
alas always amends arrears barracks belongings binoculars briefs brains britches clothes congratulations
contents corps credentials dues earnings environs gallows gasps genitals glasses goggles goods grassroots
greens groceries guts headquarters hers hips its jeans knickers leftovers looks means measles news nerves
oats odds ours outskirts overalls panties pants pajamas perhaps pliers premises proceeds quarters regards
remains riches savings scissors series shorts species spirits stairs sunglasses surroundings suds sucks
thanks theirs this tights tongs trousers tweezers wages whereas whites woods works yours cheers props
accommodations antics ashes balls bearings comings condolences directions dreads filings fittings forces
furnishings goings handcuffs headphones holdings lines lyrics makings misgivings particulars rapids reins
returns rights sayings scales securities shackles shortcomings smarts sorts spoils suburbs supplies
suspenders sweets trainers valuables refreshments
digs dibs kudos lodgings sweats threads wheels bangs heads tails movies manners customs arms
""".split())

def wordnet(path: Path) -> tuple[set[str], set[str]]:
    """回傳（名詞、所有詞性的詞目）。"""
    nouns, lemmas = set(), set()
    with zipfile.ZipFile(path) as archive:
        for pos in ("noun", "verb", "adj", "adv"):
            text = archive.read(f"wordnet/index.{pos}").decode("utf-8")
            found = {line.split(" ", 1)[0] for line in text.splitlines() if not line.startswith(" ")}
            lemmas |= found
            if pos == "noun":
                nouns = found
    return nouns, lemmas


def singulars(word: str) -> list[str]:
    out = []
    if word.endswith("ies"):
        out.append(word[:-3] + "y")
    if word.endswith("ves"):
        out += [word[:-3] + "f", word[:-3] + "fe"]
    if word.endswith("es"):
        out.append(word[:-2])
    if word.endswith("s") and not word.endswith("ss"):
        out.append(word[:-1])
    return out


def plain_plurals(words: list[str], path: Path) -> set[str]:
    nouns, lemmas = wordnet(path)
    have = {w.lower() for w in words}
    found = set()
    for word in words:
        lower = word.lower()
        if lower in lemmas or lower in KEEP:
            continue
        if any(len(s) > 2 and s in have and s in nouns for s in singulars(lower)):
            found.add(word)
    return found


def main() -> None:
    target = Path(__file__).resolve().parent.parent / "src/data/words.ts"
    lines = target.read_text(encoding="utf-8").splitlines()
    pattern = re.compile(r"""^  \{ word: (["'])(.*?)\1, """)
    rows = [(line, m[2] if (m := pattern.match(line)) else None) for line in lines]
    removed = plain_plurals([w for _, w in rows if w], Path(sys.argv[1]))
    # 子分類字表的字一律保留
    removed -= set().union(*sublists.load().values())
    target.write_text(
        "".join(f"{line}\n" for line, word in rows if word not in removed), encoding="utf-8"
    )
    print("removed", len(removed))


if __name__ == "__main__":
    main()
