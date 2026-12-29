"""產生 src/data/words.ts。

用法：python3 scripts/build_words.py <來源資料夾>（需要 pypdf）
來源檔缺少時會自動下載到該資料夾。
"""

import csv
import json
import re
import sys
import urllib.request
from pathlib import Path

from pypdf import PdfReader

import kk
import plurals
import sublists

NGSL = "https://www.newgeneralservicelist.com/s/"
LTTC = "https://www.lttc.ntu.edu.tw/resources/GEPT/"
KYLE = "https://raw.githubusercontent.com/KyleBing/english-vocabulary/master/"
MAHA = "https://raw.githubusercontent.com/mahavivo/english-wordlists/master/"

SOURCES = {
    "words.txt": "https://raw.githubusercontent.com/dwyl/english-words/master/words.txt",
    "gept_Elementary.pdf": LTTC + "GEPT_Elementary.pdf",
    "gept_Intermediate.pdf": LTTC + "GEPT_Intermediate.pdf",
    "gept_High-Intermediate.pdf": LTTC + "GEPT_High-Intermediate.pdf",
    "ngsl.csv": NGSL + "NGSL_12_lemmatized_for_research.csv",
    "tsl.csv": NGSL + "TSL_12_lemmatized_for_research.csv",
    "sup.csv": NGSL + "SUP_lemmatized.csv",
    "sat.txt": KYLE + "7%20SAT-%E4%B9%B1%E5%BA%8F.txt",
    "toefl.txt": MAHA + "TOEFL.txt",
    "gre.txt": MAHA + "GRE_8000_Words.txt",
    "gmat.json": "https://api.github.com/gists/7635e1dcac2601f4793f5243d2b3c96b",
    "freq.txt": "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_full.txt",
    "cmudict.dict": "https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict",
    "wordnet.zip": "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip",
    "ecdict.csv": "https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv",
    "varcon.txt": "https://raw.githubusercontent.com/en-wl/wordlist/v1/varcon/varcon.txt",
}

EXAMS = ["GEPT", "SAT", "TOEIC", "TOEFL", "GMAT", "GRE"]
US = "美式"

# 非考試字的詞頻門檻（名次越小越常用）
COCA_LIMIT = 20000
BNC_LIMIT = 15000
# 變形與衍生字在影視字幕語料中至少要出現的次數
FORM_MIN_COUNT = 40
DERIVED_MIN_COUNT = 60

# 清單總筆數：不足的部分依使用頻率從 words.txt 補齊
TARGET_TOTAL = 70000
# words.ts 每段的筆數
CHUNK = 2000

# 生活用字：考試不考，標籤留空
SLANG = """
shit shits shitty shitting bullshit fuck fucks fucked fucking fucker motherfucker damn damned dammit
goddamn crap crappy ass asses asshole badass dumbass jackass bitch bitches bitchy bastard piss pissed
pissing dick dickhead prick douchebag slut whore hell heck screwed suck sucks sucked sucking wtf omg
lol dude dudes bro buddy gonna wanna gotta gimme lemme kinda sorta outta dunno ain't y'all yeah yep
yup nope nah ok okay oops ouch yikes yuck ew ugh meh wow yay huh hmm uh um selfie selfies emoji emojis
meme memes hashtag hashtags podcast podcasts livestream smartphone smartphones wifi bluetooth unfollow
unfriend texting vlog vlogger influencer ghosting binge cringe vibe vibes chill chillax nerd nerdy geek
geeky creep creepy weirdo jerk loser poop pee fart butt boobs booty hangry staycation takeout brunch
comfy veggie veggies yummy freebie newbie noob hype hyped lit salty sketchy shady lame legit
"""

# 少用但值得知道
EXTRA = """
serendipity petrichor ephemeral ubiquitous quintessential eloquent resilient nostalgia melancholy
euphoria epiphany paradox juxtaposition procrastinate procrastination wanderlust sonder limerence
mellifluous luminous ethereal solitude zenith nadir onomatopoeia palindrome oxymoron gibberish
kerfuffle shenanigans discombobulated flabbergasted bamboozle nincompoop hullabaloo
"""

# 美式用詞（英式通常改用別的字）
US_VOCAB = """
apartment elevator sidewalk flashlight gasoline diaper faucet vacation truck cookie candy garbage trash
soccer eggplant zucchini cilantro arugula drugstore pharmacy_skip mailbox zipper sneaker eraser freshman
sophomore condo downtown windshield sedan freeway restroom gotten mom mommy math cellphone crib stroller
pacifier closet takeout sweatpants turnpike carryall busboy bangs popsicle
"""

# 來源資料裡的錯字
BLOCK = {"childs", "thier"}

# VarCon 會把這些英美通用字誤判成美式拼法
NOT_US = set("""
check tire curb story meter practice license program draft disk mold ax gray jail pajama annex ton
sulfur fetus artifact inquiry ensure insure enquiry toward among while learned burned dreamed spelled
spoiled spilled dryly eviler evilest tele dependents maters balk bused fosse stele hippie groined
groining lissome updraft czar sheik cenozoic smelled leaped kneeled lighted dove snuck vise plow skeptic mustache cozy
""".split())


def fetch(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        if not (folder / name).exists():
            print("download", name)
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request) as response:
                (folder / name).write_bytes(response.read())


def is_word(word: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z'\-]*", word)) and not word.endswith("-")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def first_tokens(path: Path) -> set[str]:
    found = set()
    for line in read(path).splitlines():
        parts = line.split()
        if parts and is_word(parts[0]) and (len(parts[0]) > 1 or parts[0] in ("a", "I")):
            found.add(parts[0])
    return found


def ngsl_list(path: Path) -> tuple[set[str], dict[str, list[str]]]:
    text = path.read_bytes().decode("latin-1").removeprefix("ï»¿")
    heads, forms = set(), {}
    for line in text.splitlines():
        if line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split(",") if is_word(c.strip())]
        if cells:
            heads.add(cells[0])
            forms[cells[0]] = cells[1:]
    return heads, forms


def gept(path: Path) -> set[str]:
    pos = r"(?:noun|verb|adj\.|adv\.|prep\.|pron\.|conj\.|interj\.|det\.|aux|article|modal|number|int\.)"
    found = set()
    for page in PdfReader(path).pages:
        for line in (page.extract_text() or "").splitlines():
            match = re.match(rf"\s*([A-Za-z][A-Za-z'\-./() ]*?)\s+{pos}", line)
            if not match:
                continue
            head = re.sub(r"\(.*?\)", "", match[1])
            for word in head.split("/"):
                word = word.strip().rstrip(".")
                if is_word(word):
                    found.add(word)
    return found


def spelling(path: Path) -> tuple[set[str], set[str]]:
    """回傳（美式拼法、英式專用拼法）。"""
    american, british, us_only = set(), set(), set()
    for line in read(path).splitlines():
        if line.startswith("#"):
            continue
        entries = []
        for chunk in line.split("|")[0].split(" / "):
            if ":" not in chunk:
                continue
            codes, word = chunk.split(":", 1)
            entries.append((set(codes.split()), word.strip()))
        for codes, word in entries:
            if "A" in codes:
                american.add(word)
            if codes & {"B", "Z"}:
                british.add(word)
            if "A" in codes and "B" not in codes:
                if any("B" in other and w != word for other, w in entries):
                    us_only.add(word)
    return us_only - british - NOT_US, british - american


def derivatives(word: str) -> set[str]:
    stem_e = word[:-1] if word.endswith("e") else word
    stem_y = word[:-1] + "i" if word.endswith("y") else word
    out = {p + word for p in ("un", "dis", "in", "non", "re", "over", "under", "mis", "pre")}
    if word[0] in "mpb":
        out.add("im" + word)
    if word[0] == "l":
        out.add("il" + word)
    if word[0] == "r":
        out.add("ir" + word)
    out |= {stem_y + s for s in ("ment", "ness", "ful", "less", "ly")}
    out |= {stem_e + s for s in ("er", "or", "able", "ible", "ive", "al", "ity", "ation")}
    if word.endswith(("t", "ss")):
        out.add(word + "ion")
    if word.endswith("te"):
        out.add(stem_e + "ion")
    if word.endswith("le"):
        out.add(word[:-1] + "y")
    return out


def main() -> None:
    folder = Path(sys.argv[1])
    fetch(folder)

    base_words = {w for w in read(folder / "words.txt").split() if is_word(w)}

    used = {}
    for line in read(folder / "freq.txt").splitlines():
        word, _, count = line.rpartition(" ")
        used[word] = int(count)

    dictionary, exchange, rank = {}, {}, {}
    ecdict_tags = {"toefl": set(), "gre": set()}
    with open(folder / "ecdict.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            word = row["word"]
            if not is_word(word):
                continue
            dictionary[word] = row
            ranks = [int(row[k]) for k in ("frq", "bnc") if row[k] and int(row[k]) > 0]
            if ranks:
                rank[word] = min(ranks)
            if row["exchange"]:
                exchange[word] = row["exchange"]
            for tag in (row["tag"] or "").split():
                if tag in ecdict_tags:
                    ecdict_tags[tag].add(word)

    ngsl, ngsl_forms = ngsl_list(folder / "ngsl.csv")
    tsl, tsl_forms = ngsl_list(folder / "tsl.csv")
    sup, sup_forms = ngsl_list(folder / "sup.csv")
    elementary = gept(folder / "gept_Elementary.pdf")
    gept_all = elementary | gept(folder / "gept_Intermediate.pdf") | gept(folder / "gept_High-Intermediate.pdf")
    gre = first_tokens(folder / "gre.txt") | ecdict_tags["gre"]
    gist = json.loads(read(folder / "gmat.json"))["files"]["vocab.txt"]["content"]
    gmat = {w for w in re.findall(r"^-\s*([a-z][a-z\-]+)", gist, re.M)}

    # 基礎字掛上全部考試標籤
    basic = elementary | ngsl | sup

    exams = {
        "GEPT": gept_all | basic,
        "SAT": first_tokens(folder / "sat.txt") | basic,
        "TOEIC": ngsl | tsl | sup | basic,
        "TOEFL": first_tokens(folder / "toefl.txt") | ecdict_tags["toefl"] | basic,
        # GMAT 沒有完整字表：小型網友字表 + 常用程度高的 GRE 字
        "GMAT": gmat | {w for w in gre if rank.get(w, 10**9) <= 20000} | basic,
        "GRE": gre | basic,
    }

    # add_toefl.py 從公開托福字表收集的字
    collected = read(Path(__file__).parent / "toefl_words.txt").split()
    # 子分類字表的字：一定收，不受英式拼法與複數規則剔除
    lists = sublists.load()
    listed = set().union(*lists.values())
    exams["TOEFL"] = exams["TOEFL"] | set(collected) | listed

    slang = set(SLANG.split())
    extra = set(EXTRA.split())
    us_vocab = {w for w in US_VOCAB.split() if "_" not in w}
    us_spelling, british = spelling(folder / "varcon.txt")

    def lowercase_real(word: str) -> bool:
        return word in base_words and word == word.lower() and (len(word) > 2 or word in ("a",))

    def common(word: str) -> bool:
        row = dictionary.get(word)
        if not row or not lowercase_real(word) or used.get(word, 0) < FORM_MIN_COUNT:
            return False
        frq, bnc = int(row["frq"] or 0), int(row["bnc"] or 0)
        return 0 < frq <= COCA_LIMIT or 0 < bnc <= BNC_LIMIT

    tags: dict[str, set[str]] = {}
    for exam, words in exams.items():
        for word in words:
            tags.setdefault(word, set()).add(exam)
    for word in {w for w in dictionary if common(w)} | slang | extra | us_vocab:
        tags.setdefault(word, set())
    for word in slang:
        if word not in basic:
            tags[word] = set()

    # 固定處理順序，每次重跑結果才會一致
    lemmas = sorted(tags)

    def inflections(word: str) -> set[str]:
        forms = set(ngsl_forms.get(word, []) + tsl_forms.get(word, []) + sup_forms.get(word, []))
        for part in exchange.get(word, "").split("/"):
            key, _, value = part.partition(":")
            if key in ("p", "d", "i", "3", "s", "r", "t"):
                forms.add(value)
        return {f for f in forms if is_word(f) and used.get(f.lower(), 0) >= FORM_MIN_COUNT}

    # 衍生字：本身沒有考試標籤時沿用原形的標籤
    for word in lemmas:
        for derived in derivatives(word):
            if len(word) > 2 and lowercase_real(derived) and used.get(derived, 0) >= DERIVED_MIN_COUNT:
                if not tags.get(derived) and derived not in slang:
                    tags[derived] = set(tags[word])
        # 基礎字最常見的衍生形，難度視同原形
        if word in basic:
            for derived in ("un" + word, word + "ly", word + "ness", word + "ment"):
                if derived in tags and lowercase_real(derived) and used.get(derived, 0) >= DERIVED_MIN_COUNT:
                    tags[derived] |= tags[word]

    # 詞形變化：併入原形的標籤
    for word in sorted(tags):
        for form in sorted(inflections(word)):
            inherited = set() if form in slang else tags[word]
            tags[form] = tags.get(form, set()) | inherited

    def excluded(word: str) -> bool:
        return (
            (word in british and word not in listed)
            or word in BLOCK
            or bool(re.fullmatch(r"[ivxl]{2,}", word))
            or (len(word) == 1 and word not in ("a", "I"))
        )

    def fillable(word: str) -> bool:
        """補字條件：字典裡有詞性解釋的一般詞，排除人名、地名與所有格。"""
        row = dictionary.get(word)
        if not row or word in tags or excluded(word) or not lowercase_real(word) or word.endswith("'s"):
            return False
        meaning = row["translation"] or ""
        if not re.search(r"(?<![a-z])(n|v|vt|vi|a|adj|ad|adv|prep|conj|pron|int|interj|num|pl)\.", meaning):
            return False
        is_name = word.capitalize() in base_words and re.search("人名|姓氏|男子名|女子名|地名", meaning)
        return not is_name

    missing = TARGET_TOTAL - sum(not excluded(w) for w in tags)
    candidates = sorted((w for w in base_words if fillable(w)), key=lambda w: (-used.get(w, 0), rank.get(w, 10**9), w))
    print("candidates", len(candidates), "lowest count used", used.get(candidates[missing - 1], 0))
    for word in candidates[:missing]:
        tags[word] = set()

    entries = []
    for word in sorted(tags, key=lambda w: (w.lower(), w)):
        if excluded(word):
            continue
        labels = [exam for exam in EXAMS if exam in tags[word]]
        if (word in us_spelling and word.removesuffix("s") not in NOT_US) or word in us_vocab or (word.endswith("s") and word[:-1] in us_vocab):
            labels.append(US)
        entries.append((word, labels))

    # 補齊之後才剔除單純複數，且不再回補
    dropped = plurals.plain_plurals([w for w, _ in entries], folder / "wordnet.zip")
    entries = [(w, labels) for w, labels in entries if w not in dropped - listed]

    # 詞形變化 → 原形，用來推算字典缺少的發音
    lemma_of = {}
    for base, value in exchange.items():
        for part in value.split("/"):
            key, _, form = part.partition(":")
            if key == "0":
                lemma_of[base] = form
            elif key in ("p", "d", "i", "3", "s", "r", "t"):
                lemma_of.setdefault(form, base)
    cmu = kk.load(folder / "cmudict.dict")
    sounds = {word: kk.transcribe(word, lemma_of.get(word), cmu) for word, _ in entries}
    print("kk", sum(bool(s) for s in sounds.values()))

    marks = sublists.mark(dict(entries), lists)

    rows = []
    for word, labels in entries:
        quoted = f'"{word}"' if "'" in word else f"'{word}'"
        label_list = ", ".join(f"'{label}'" for label in labels)
        sound_list = ", ".join(f"'{sound}'" for sound in sounds[word])
        kk_field = f"kk: [{sound_list}], " if sound_list else ""
        subtags = sublists.field(marks.get(word, []))
        rows.append(f"  {{ word: {quoted}, {kk_field}tags: [{label_list}]{subtags} }},")

    # 分段輸出：單一陣列太大時 TypeScript 無法做型別檢查
    lines = ["// 由 scripts/build_words.py 產生", "import type { WordEntry } from '@/types/word'"]
    parts = []
    for start in range(0, len(rows), CHUNK):
        parts.append(f"part{len(parts)}")
        lines += ["", f"const {parts[-1]}: WordEntry[] = [", *rows[start : start + CHUNK], "]"]
    lines += ["", f"export const words: WordEntry[] = [{', '.join('...' + p for p in parts)}]"]

    out = Path(__file__).resolve().parent.parent / "src/data/words.ts"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("total", len(entries))
    for label in [*EXAMS, US]:
        print(label, sum(label in t for _, t in entries))
    print("untagged", sum(not t for _, t in entries))


if __name__ == "__main__":
    main()
