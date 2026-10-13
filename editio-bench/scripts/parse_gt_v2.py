#!/usr/bin/env python3
"""Ground truth for v2 step 6 (lemma + morphology) from eliranwong/LXX-Rahlfs-1935.

The repository gives Rahlfs's text word by word with a lexeme id and a CATSS
morphology code (CCAT data; Ken sent the CCAT user declaration, 2026-10-13).
The raw files are CC BY-NC-SA 4.0 and stay out of git
(data/v2/sources/lxx_rahlfs_1935/, gitignored). This script writes only the
p. 175 slice, aligned to Q's normalized text, to data/v2/step6_parse.json
under the same licence.

Two kinds of change to the raw data, each recorded per word:
  - Q differs from Rahlfs (1:23 εὖ for οὐ, χήρας for χηρῶν): Q's word is
    parsed by hand.
  - The raw lemma or code is wrong: corrected by hand (AUDIT below).
Both need Demarquis's Gate 1 review before any step-6 score is cited.

    python3 -I scripts/parse_gt_v2.py data/v2/sources/lxx_rahlfs_1935
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FIRST, LAST = 507089, 507245                       # Rahlfs word numbers of Isa 1:16-24
VERSE_START = {507089: "1:16", 507108: "1:17", 507120: "1:18", 507145: "1:19", 507156: "1:20",
               507172: "1:21", 507189: "1:22", 507200: "1:23", 507218: "1:24"}

# Corrections to the raw data: word number -> (lemma, CATSS code, reason).
# None keeps the raw value. Audited 2026-10-13 by Claude, cross-checked against Logos (RVI:LELXX2); Gate 1: Demarquis.
AUDIT = {
    507098: ("σύ", None, "personal pronoun lemmatized as its form"),
    507102: ("ἐγώ", None, "personal pronoun lemmatized as its form"),
    507107: ("σύ", None, "personal pronoun lemmatized as its form"),
    507109: (None, "A.ASN", "καλὸν ποιεῖν: neuter object 'to do good', not masculine"),
    507113: (None, "V.AMD2P", "ῥύομαι is middle; ῥύσασθε is aorist middle, not passive"),
    507123: (None, "V.APS1P", "διελεγχθῶμεν is aorist passive (-θῶμεν), not active"),
    507128: (None, "V.PAS3P", "ὦσιν is present: εἰμί has no aorist (cf. 507139, tagged right)"),
    507131: ("σύ", None, "personal pronoun lemmatized as its form"),
    507132: ("ὡς", None, "lemma is the conjunction ὡς, not ὥς 'thus'"),
    507134: ("ὡς", None, "lemma is the conjunction ὡς, not ὥς 'thus'"),
    507135: ("χιών", "N.ASF", "χιόνα is the accusative of the noun χιών 'snow'"),
    507140: ("ὡς", None, "lemma is the conjunction ὡς, not ὥς 'thus'"),
    507141: (None, "A.NSN", "ἐὰν ὦσιν ὡς κόκκινον: predicate nominative neuter, like φοινικοῦν"),
    507142: ("ὡς", None, "lemma is the conjunction ὡς, not ὥς 'thus'"),
    507150: ("ἐγώ", None, "personal pronoun lemmatized as its form"),
    507162: ("ἐγώ", None, "personal pronoun lemmatized as its form"),
    507164: ("σύ", None, "personal pronoun lemmatized as its form"),
    507166: (None, "RA.NSN", "τὸ στόμα is the subject of ἐλάλησεν (στόμα is tagged NSN)"),
    507178: (None, "A.NSF", "πλήρης agrees with πόλις (feminine)"),
    507189: (None, "RA.NSN", "τὸ ἀργύριον is nominative (ἀργύριον is tagged NSN)"),
    507191: ("σύ", None, "personal pronoun lemmatized as its form"),
    507192: (None, "A.NSN", "ἀδόκιμον agrees with ἀργύριον (neuter)"),
    507195: ("σύ", None, "personal pronoun lemmatized as its form"),
    507202: ("σύ", None, "personal pronoun lemmatized as its form"),
    507233: ("ἐγώ", None, "personal pronoun lemmatized as its form"),
    507244: ("ἐγώ", None, "personal pronoun lemmatized as its form"),
}

# Other lemmas the scorer accepts: word number -> alternatives.
ALT_LEMMAS = {507196: ["μείγνυμι", "μίγνυμι"]}   # μίσγω is a by-form; LSJ, Logos lemmatize otherwise

# Indeclinable words (Ken ruling 2026-10-13): "indeclinable" or the contextual genitive both score as right.
INDECLINABLE = {507225, 507229}                    # Σαβαώθ, Ἰσραήλ (1:24)

# Q's words where Q is not Rahlfs: (verse, Q word) -> (lemma, CATSS code).
Q_ONLY = {
    ("1:23", "εὖ"): ("εὖ", "D", "Q's singular reading (Rahlfs οὐ)"),
    ("1:23", "χήρας"): ("χήρα", "N.GSF", "Q χήρας, genitive singular (Rahlfs χηρῶν)"),
}

ATTRIBUTION = ("Lemmas and CATSS morphology from eliranwong/LXX-Rahlfs-1935 "
               "(https://github.com/eliranwong/LXX-Rahlfs-1935), CCAT data, CC BY-NC-SA 4.0; "
               "this slice, aligned to Q and corrected, is under the same licence.")


def bare(w: str) -> str:
    w = unicodedata.normalize("NFD", w)
    return "".join(c for c in w if not unicodedata.combining(c)).lower().replace("ς", "σ")


def rows(path: Path) -> dict[int, list[str]]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0].isdigit() and FIRST <= int(f[0]) <= LAST:
            out[int(f[0])] = f[1:]
    return out


def lexicon(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        i, _, html = line.partition("\t")
        m = re.search(r"href='S:([^']+)'", html)
        if m:
            out[i] = unicodedata.normalize("NFC", m.group(1))
    return out


def tokens(verse: str) -> list[str]:
    return re.findall(r"[^\W\d_]+", verse)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raw", type=Path, help="data/v2/sources/lxx_rahlfs_1935")
    args = ap.parse_args()
    R = args.raw
    words = rows(R / "01_wordlist_unicode/text_accented.csv")
    lex = rows(R / "02_lexemes/Lex_LXXno.csv")
    desc = rows(R / "03b_descriptions_on_morphology_codes/morphology_623693_with_description.csv")
    lemmas = lexicon(R / "09a_LXX_lexicon/01-04.csv")
    assert len(words) == LAST - FIRST + 1

    rahlfs: dict[str, list[dict]] = {}
    verse = None
    for n in range(FIRST, LAST + 1):
        verse = VERSE_START.get(n, verse)
        rahlfs.setdefault(verse, []).append({
            "n": n, "form": unicodedata.normalize("NFC", words[n][-1]),
            "lemma": lemmas[lex[n][0]], "catss": desc[n][0]})

    gt = json.loads((HERE / "data/v2/p175_gt.json").read_text(encoding="utf-8"))
    qtext = gt["step5_normalized"]["gold"]
    out, used = {}, set()
    for v, q in qtext.items():
        qw, rw = tokens(q), rahlfs[v]
        sm = difflib.SequenceMatcher(a=[bare(w) for w in qw], b=[bare(r["form"]) for r in rw], autojunk=False)
        rec = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                for qi, rj in zip(range(i1, i2), range(j1, j2)):
                    r = rw[rj]
                    lemma, code, why = r["lemma"], r["catss"], None
                    if r["n"] in AUDIT:
                        al, ac, why = AUDIT[r["n"]]
                        used.add(r["n"])
                        lemma, code = al or lemma, ac or code
                    rec.append({"word": qw[qi], "lemma": lemma, "catss": code, "rahlfs_n": r["n"],
                                **({"lemma_alt": ALT_LEMMAS[r["n"]]} if r["n"] in ALT_LEMMAS else {}),
                                **({"indeclinable": True} if r["n"] in INDECLINABLE else {}),
                                **({"corrected": {"raw_lemma": r["lemma"], "raw_catss": r["catss"], "reason": why}}
                                   if why else {})})
            else:
                assert op == "replace" and i2 - i1 == j2 - j1 == 1, (v, op, qw[i1:i2], [r["form"] for r in rw[j1:j2]])
                lemma, code, why = Q_ONLY[(v, qw[i1])]
                rec.append({"word": qw[i1], "lemma": lemma, "catss": code, "rahlfs_n": rw[j1]["n"],
                            "q_not_rahlfs": {"rahlfs": rw[j1]["form"], "reason": why}})
        out[v] = rec
    assert {w["word"] for r in out.values() for w in r if w.get("indeclinable")} == {"Σαβαώθ", "Ἰσραήλ"}
    assert used == set(AUDIT), set(AUDIT) - used
    n_words = sum(len(r) for r in out.values())
    doc = {"attribution": ATTRIBUTION, "licence": "CC BY-NC-SA 4.0",
           "status": "DERIVED_GT_GATE1: audited corrections and Q-only words need Demarquis's review",
           "codes": "CATSS (CCAT) morphology: e.g. V.AMD2P = verb, aorist middle imperative, 2nd plural",
           "words": n_words, "corrected": len(AUDIT), "q_not_rahlfs": len(Q_ONLY), "verses": out}
    (HERE / "data/v2/step6_parse.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"step6_parse.json: {n_words} words, {len(AUDIT)} corrected, {len(Q_ONLY)} Q-only")


if __name__ == "__main__":
    main()
