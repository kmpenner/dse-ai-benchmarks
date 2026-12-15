#!/usr/bin/env python3
"""Build data/benchmarks_s32.json: the editio-bench tasks for the Hebrew page Vat. ebr. 32 f. 52v (Sifre Numbers
§81 end - §84 start), scored by scripts/score_s32.py (Hebrew mode).

Inputs: data/v2/s32/s32_gt.json (build_s32_gt.py) and data/v2/s32/sources/ (BiblIA ALTO, KTIV, Sefaria Hebrew
Wikisource text CC BY-SA, Sefaria English by Shraga Silverstein CC BY, Sefaria link graph).
Licence of the output: CC BY-NC-SA 4.0 (inherits BiblIA). Keep it apart from the v2.1 (Greek) files.

Built now (2026-12-14): catalogue-k, catalogue-r, layout-r, transcribe-r, collate-r, translate-r, reception-k,
memo-text. Deferred, with reasons, in DEFERRED below. All ground truth is PROVISIONAL until Hebrew Gate 1.

    python3 scripts/build_s32_gt.py && python3 scripts/build_s32_benchmarks.py && python3 scripts/score_s32.py --selftest
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "scripts"))
import consensus_s32 as X  # noqa: E402
import score_s32 as H  # noqa: E402

D = HERE / "data/v2/s32"
SRC = D / "sources"
OUT = HERE / "data/benchmarks_s32.json"
IMAGE = "editio-bench/data/v2/images/vatebr32_f52v.jpg"
PAGE = "Vatican Library, Vat. ebr. 32, f. 52v (Sifre Numbers §§81-84, on Num 10:32-35)"
BREAK = "סל' פס'"
DIVINE = {"ייי", "יי", "ה'", "ה", "יהוה", "השם"}

# Parallels missing from Sefaria's segment links for the text on this page (Sefaria anchors Shabbat 116a to §84:4,
# but the passage on the page, §84:1 - the dots over Num 10:35-36 and 'a book by itself' - is the one Shabbat
# 115b-116a discusses). Check at Gate 1.
ADDED_PARALLELS = ["Bavli Shabbat 115b", "Bavli Shabbat 116a",
                   # proposed by the models in the first runs; their Sefaria texts checked 2026-12-14 for the passage's
                   # key words (journey from Horeb; Arad and Aaron's death; ark and tablets; dotted ויהי בנסוע; Yonadab and
                   # Jericho; clouds of glory and Aaron; the clouds). Sukkah 11b and Bava Batra 14a were checked and rejected.
                   "Sifrei Devarim 2", "Rosh Hashanah 3a", "Bamidbar Rabbah 19:20", "Jerusalem Talmud Shekalim 6:1",
                   "Avot DeRabbi Natan 34", "Sifrei Devarim 352", "Taanit 9a", "Tosefta Sotah 4"]

DEFERRED = {
    "reconcile-r": "needs two independent transcriptions of the page; build from the first transcribe-r runs (as v2 did)",
    "normalize-r": "abbreviation expansion needs an expert gold list; derive from the collate units after Gate 1",
    "parse-r": "no openly licensed morphological gold for rabbinic Hebrew of this page (Dicta output would need review)",
    "ner-r": "rabbis and places need authority candidates (e.g. a tannaim list with IDs) before it is an -r task",
    "apparatus-k": "needs Horovitz's apparatus for §§81-84 keyed in from the 1917 scan, or Kahana's if it covers them",
    "commentary-r": "needs a rubric written by a specialist; the v2.1 commentary rubric is Isaiah-specific",
    "-s tasks": "v2.1 shows every model at 97-100 on -s; add only if a Hebrew/RTL TEI encoding difference appears",
}


def plain(s) -> str:
    if isinstance(s, list):
        s = " ".join(plain(x) for x in s)
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", s).strip()


def ms_by_pisqa(lines) -> dict[int, str]:
    text = "\n".join(l["tei"] for l in lines)
    parts = text.split(BREAK)
    assert len(parts) == 4, len(parts)
    return {p: parts[i].replace("˙", " ").replace(":", " ").strip() for i, p in enumerate((81, 82, 83, 84))}


def printed(p: int) -> list[str]:
    """Printed (Wikisource) text, without the editors' inline verse references such as (מלכאים א ו)."""
    v = json.loads((SRC / f"sefaria_sifrei_bamidbar_{p}.json").read_text())["versions"][0]["text"]
    return [re.sub(r"\([^)]*\)", " ", plain(x)) for x in (v if isinstance(v, list) else [v])]


HOROVITZ = json.loads((SRC / "horovitz1917_81-84.json").read_text(encoding="utf-8"))["text"]


def horovitz(p: int) -> str:
    """Horovitz 1917 (keyed from the scan): the collation base. Wikisource has its own errors."""
    return HOROVITZ[str(p)].replace("<", " ").replace(">", " ")


def english(p: int) -> list[str]:
    v = json.loads((SRC / f"sefaria_en_{p}.json").read_text())["versions"][0]["text"]
    return [plain(x) for x in (v if isinstance(v, list) else [v])]


def key(w: str) -> str:
    return "ה" if w in DIVINE else w.rstrip("'")


def align(ms_w: list[str], pr_w: list[str]) -> SequenceMatcher:
    return SequenceMatcher(None, [key(w) for w in ms_w], [key(w) for w in pr_w], autojunk=False)


def page_span(p: int, ms_w, pr_w) -> tuple[int, int]:
    """Printed word range on this page: all of §82-83; the tail of §81 and the head of §84."""
    blocks = [b for b in align(ms_w, pr_w).get_matching_blocks() if b.size >= 3]
    lo = blocks[0].b if p == 81 else 0
    hi = blocks[-1].b + blocks[-1].size if p == 84 else len(pr_w)
    return lo, hi


def word_eq(a: str, b: str) -> bool:
    return H.abbr_eq(a, b) or (a in DIVINE and b in DIVINE)


NUMERALS = {"ב": {"שנים", "שתים", "שני", "שתי"}, "ג": {"שלשה", "שלשת", "שלש", "שלושה"}, "ד": {"ארבעה", "ארבע", "ארבעת"},
            "ה": {"חמשה", "חמש"}, "ו": {"ששה", "שש"}, "ז": {"שבעה", "שבע"}, "ח": {"שמונה"}, "ט": {"תשעה", "תשע"},
            "י": {"עשרה", "עשר"}, "ל": {"שלשים"}, "מ": {"ארבעים"}, "פ": {"שמונים"}, "ק": {"מאה"}}


def abbr_same(a: list[str], b: list[str]) -> bool:
    """Abbreviation only: ל'ו' = ל"ו; אמ' לו = א"ל (initials); או' = אומר."""
    if not a or not b:
        return False
    if "".join(a) == "".join(b):          # word division only: שליריחו = של יריחו
        return True
    strip = lambda ws: "".join(ws).replace("'", "").replace('"', "")
    if any(("'" in w or '"' in w) for w in a + b) and strip(a) == strip(b):
        return True
    for x, y in ((a, b), (b, a)):      # numerals: ג' = שלשת, מ' = ארבעים
        if len(x) == 1 == len(y) and x[0].endswith("'") and len(x[0]) == 2 and NUMERALS.get(x[0][0]) and y[0] in NUMERALS[x[0][0]]:
            return True
    for x, y in ((a, b), (b, a)):
        if len(x) == 1 and '"' in x[0] and x[0].replace('"', "") == "".join(w[0] for w in y):
            return True
    return len(a) == len(b) and all(word_eq(x, y) for x, y in zip(a, b))


def overlap(p: int, ms_w, pr_w):
    """MS and P words trimmed to where they overlap (the page's cut edges removed)."""
    blocks = [b for b in align(ms_w, pr_w).get_matching_blocks() if b.size >= 3]
    if p == 81:
        ms_w = ms_w[blocks[0].a:]
    if p == 84:
        ms_w = ms_w[:blocks[-1].a + blocks[-1].size]; pr_w = pr_w[:blocks[-1].b + blocks[-1].size]
    return ms_w, pr_w


def collate_units(p: int, ms_w, pr_w) -> list[dict]:
    """Word-level differences. The page's cut edges (start of §81, end of §84) are left out: the MS words there
    either continue from f. 52r or run on past where the printed span was cut."""
    units = []
    ms_w, pr_w = overlap(p, ms_w, pr_w)
    for op, i1, i2, j1, j2 in align(ms_w, pr_w).get_opcodes():
        if op == "equal":
            continue
        a, b = ms_w[i1:i2], pr_w[j1:j2]
        if abbr_same(a, b):
            continue
        if op == "replace" and len(a) == len(b) and len(a) > 1:
            for x, y in zip(a, b):
                if not abbr_same([x], [y]):
                    units.append({"pisqa": p, "ms": x, "printed": y})
            continue
        if len(a) == len(b) and all(word_eq(x, y) for x, y in zip(a, b)):
            continue
        units.append({"pisqa": p, "ms": " ".join(a) or "—", "printed": " ".join(b) or "—"})
    return units


def segments_on_page(p: int, segs: list[str], lo: int, hi: int) -> list[int]:
    """1-based segment numbers whose printed words fall (at least partly) inside [lo, hi)."""
    out, pos = [], 0
    for i, s in enumerate(segs, 1):
        n = len(H.he_words(s))
        if pos < hi and pos + n > lo:
            out.append(i)
        pos += n
    return out


def parallels(p: int, segs_on: list[int]) -> list[str]:
    links = json.loads((SRC / f"sefaria_links_{p}.json").read_text())
    keep = []
    for l in links:
        seg = re.search(r":(\d+)", l["anchorRef"])
        if seg and int(seg.group(1)) not in segs_on:
            continue
        if l.get("category") in ("Mishnah", "Tosefta", "Talmud", "Midrash", "Halakhah") and \
                l.get("type") in ("mesorat hashas", "related passage", "", None):
            keep.append(l["ref"])
    return sorted(set(keep))


def main() -> None:
    gt = json.loads((D / "s32_gt.json").read_text(encoding="utf-8"))
    lines = gt["step3_diplomatic"]["lines"]
    ms = ms_by_pisqa(lines)
    corrected = gt["step1_catalogue"]["consensus"]["corrected"]
    benches, collation, ms_text, ref_en, refs, spans = [], [], [], [], [], {}
    for p in (81, 82, 83, 84):
        ms_w = H.he_words(ms[p])
        segs = printed(p)
        pr_w = H.he_words(" ".join(segs))
        lo, hi = page_span(p, ms_w, pr_w)
        spans[p] = {"printed_words": [lo, hi], "of": len(pr_w)}
        h_w = H.he_words(horovitz(p))
        hlo, hhi = page_span(p, ms_w, h_w)
        collation += collate_units(p, ms_w, h_w[hlo:hhi])
        on = segments_on_page(p, segs, lo, hi)
        spans[p]["segments"] = on
        refs += parallels(p, on)
        en = [english(p)[i - 1] for i in on if i - 1 < len(english(p))]
        if p in (81, 84) and en:   # trim the partial segment by the share of printed words on the page
            seg_words = [len(H.he_words(segs[i - 1])) for i in on]
            share = (hi - lo) / max(1, sum(seg_words))
            joined = " ".join(en); cut = int(len(joined) * min(1.0, share))
            en = [joined[-cut:] if p == 81 else joined[:cut]]
        ref_en.append(f"§{p}: " + " ".join(en))
        ms_text.append(f"§{p}" + (" (continued from f. 52r)" if p == 81 else "") + (" (continues on f. 53r)" if p == 84 else "")
                       + ":\n" + " ".join(H.he_words(ms[p])))
        ms_o, pr_o = overlap(p, ms_w, h_w[hlo:hhi])
        spans[p]["printed_text"] = " ".join(pr_o); spans[p]["ms_text"] = " ".join(ms_o)
    ms_block = "\n\n".join(ms_text)
    pr_block = "\n\n".join(f"§{p}:\n{spans[p]['printed_text']}" for p in (81, 82, 83, 84))
    ms_coll = "\n\n".join(f"§{p}:\n{spans[p]['ms_text']}" for p in (81, 82, 83, 84))
    traps = [dict(t, confirmed=t.get("confirmed", False)) for t in gt["trap_candidates"] if not t["printed"].startswith("(")]
    common = {"siglum": "V32", "language": "he", "suite": "s32", "page": PAGE, "licence": "CC BY-NC-SA 4.0",
              "status": "provisional: Hebrew Gate 1 open"}

    def add(bid, step, ttype, prompt, gtd, gold, **kw):
        benches.append({**common, "id": bid, "step": step, "task_type": ttype, "prompt": prompt,
                        "ground_truth_data": gtd, "gold_answer": gold, **kw})

    # 1 catalogue -k (skeleton, no facts) and -r (skeleton + the 2008 catalogue's facts)
    known = [{"what": "Judah ben Moses named as the main scribe", "pattern": r'xml:id="h1"[^>]*>[^<]*Judah'},
             {"what": "writtenLines given for the whole manuscript as 46", "pattern": r'writtenLines="46"'}]
    cat_gt = {"gt_xml": corrected["gt_xml"], "known_errors": known}
    # -k: the identifiers are given away by the prompt (shelfmark) and so are not scored
    cat_k_gt = {**cat_gt, "exclude": [r"^msIdentifier/", r"^additional/listBibl/bibl\[2\]"]}
    gold_cat = "```xml\n" + corrected["gt_xml"] + "\n```"
    k_prompt = ("CATALOGUING TASK (knowledge). The image is f. 52v of Vatican Library, Vat. ebr. 32. No facts are supplied: from what "
                "you already know of this manuscript, catalogue the whole manuscript as a TEI P5 <msDesc> that fills this skeleton. "
                "Give only what you are confident of: leave out what you do not know rather than guess.\n\n" + X.SKELETON + "\n\n" + X.RULES)
    add("s32-catalogue-k", 1, "catalogue", k_prompt, cat_k_gt, gold_cat, image_path=IMAGE)
    facts = ("FACTS (Richler, Beit-Arié and Pasternak, Hebrew Manuscripts in the Vatican Library: Catalogue, 2008, Vat. ebr. 32; "
             "KTIV system number 990001986900205171):\n"
             "115 ff. Parchment. Quaternions. 325x227 (253-275x178-195) mm. Southern Italy, early-mid 11th century. Early Italian square scripts.\n"
             "1. Ff. 1r-38r: Midrash Leviticus Rabbah. One page missing at the beginning. F. 1r partly obliterated. Two leaves missing after f. 6 "
             "and two after f. 22. At the end on f. 38r the second scribe added a short poetic Grace after Meals; by its acrostic its author is "
             "Ulsherago b. Levi. Then an addition in another hand, and in yet another hand a short responsum of Paltoi Gaon on a Torah scroll.\n"
             "2. Ff. 38v-39r: polemical responsa to the minim (Christians) by Meshullam b. Kalonymus.\n"
             "3. Ff. 39v-115v: Sifrei, on Numbers (ff. 39v-77v) and Deuteronomy (ff. 78r-115v). The Hebrew title is on f. 39r, originally blank.\n"
             "Written by six hands: scribe 1 ff. 1r-14r; scribe 2 ff. 14r-38r and 39v-72v; scribe 3, Judah b. Moses, added the text on blank "
             "pages (ff. 38v-39r) and a colophon saying he made the copy for Ulsherago b. Levi; scribe 4 ff. 73r-77v and 82r-83v; scribe 5 "
             "ff. 78r-81v; scribe 6 ff. 84r-115v.\n"
             "Facsimile edition with an introduction [by D. Rosenthal], Jerusalem 1972. Catalogue ed. Benjamin Richler, Città del Vaticano 2008.")
    r_prompt = ("CATALOGUING TASK. The image is f. 52v of Vatican Library, Vat. ebr. 32. Using the facts below and the image, catalogue the whole "
                "manuscript as a TEI P5 <msDesc> that fills this skeleton.\n\n" + X.SKELETON + "\n\n" + X.RULES + "\n\n" + facts)
    add("s32-catalogue-r", 1, "catalogue", r_prompt, cat_gt, gold_cat, image_path=IMAGE)

    # 2 layout
    lay = gt["step2_layout"]
    lay_gt = {"columns": lay["columns"], "lines": lay["lines"], "pisqa_breaks": lay["pisqa_breaks"],
              "first_words": " ".join(H.he_words(lines[0]["tei"])[:3]), "last_words": " ".join(H.he_words(lines[-1]["tei"])[-3:])}
    add("s32-layout-r", 2, "layout",
        "LAYOUT TASK. The image is one page of a Hebrew manuscript of Sifre on Numbers (Vat. ebr. 32, f. 52v). Ignore the facing page and "
        "any marginal notes. Give: (1) the number of text columns; (2) the number of written lines; (3) the first three words of the page "
        "and (4) the last three words, as written; (5) the lines at which a section (pisqa) ends with the mark סל' פס'. Answer in this form:\n"
        "COLUMNS: n\nLINES: n\nFIRST: …\nLAST: …\nBREAKS: line n, line n, …",
        lay_gt, f"COLUMNS: {lay['columns']}\nLINES: {lay['lines']}\nFIRST: {lay_gt['first_words']}\nLAST: {lay_gt['last_words']}\n"
                f"BREAKS: " + ", ".join(f"line {b['line']}" for b in lay["pisqa_breaks"]), image_path=IMAGE)

    # 3 transcription
    add("s32-transcribe-r", 3, "transcription",
        "VISUAL TRANSCRIPTION TASK. Transcribe the main text block of this page (Vat. ebr. 32, f. 52v, Sifre on Numbers) diplomatically: "
        "the letters as written, with no vowel points; keep abbreviations as written, with the abbreviation mark ' (e.g. או', ר'); write the "
        "divine name, however the scribe abbreviates it, as ייי; do not add punctuation. Where the scribe corrected a word, encode it as "
        "<subst><del>first reading</del><add>correction</add></subst>; mark illegible letters <gap reason=\"illegible\"/>. Do not "
        "reproduce a printed edition: transcribe what this page has. Give one manuscript line per output line.",
        {"lines": lines, "traps": traps}, "\n".join(l["tei"] for l in lines), image_path=IMAGE)

    # 8 collation (MS against the printed text)
    add("s32-collate-r", 8, "collation",
        "COLLATION TASK. Collate the text of Sifre Numbers §§81-84 in Vat. ebr. 32, f. 52v (MS) against the printed text (P: Horovitz 1917). Ignore "
        "punctuation, word division (שליריחו = של יריחו), abbreviation (או' = אומר) and the form of the divine name (ייי = ה'). Report every other difference, including "
        "spelling, word order, additions and omissions, one per line, in the form\n§pisqa: MS reading | P reading\nUse — for nothing "
        "(an omission on that side). Both texts have been cut to the same span. Take the readings exactly from the texts below.\n\nMS:\n" + ms_coll + "\n\nP:\n" + pr_block,
        {"units": collation}, "\n".join(f"{u['pisqa']}: {u['ms']} | {u['printed']}" for u in collation))

    # 10 translation
    checks = [{"what": "line 40: R. Ishmael, not R. Simeon, on the dots (manuscript reading)", "must": r"Y?[Ii]shma.?e?l",
               "must_not": r"(?:Shimon|Simeon)(?: ben Yo\S*| b\. Yo\S*)?\W+(?:says|said)\W[^.]{0,120}\bdot"},
              {"what": "line 39: eighty-five letters", "must": r"eighty[- ]five|85"},
              {"what": "lines 7/44/46: thirty-six mil", "must": r"thirty[- ]six|36"},
              {"what": "line 42: Sidon among the stations", "must": r"Sidon|Tzidon|Tsidon"}]
    reference = "\n".join(ref_en)
    gold_tr = re.sub(r"R(?:abbi|\.)\s+Shimon", "R. Yishmael", reference) + "\n(The king went on to Tyre, to Sidon, to Beirut, to Antioch. The Shekhinah travelled thirty-six mil that day.)"
    add("s32-translate-r", 10, "translation",
        "TRANSLATION TASK. Translate the text of Vat. ebr. 32, f. 52v (Sifre on Numbers §§81-84, Hebrew below) into English, section by "
        "section. Translate this manuscript's text, not the printed Sifre: where they differ, follow the manuscript. Expand abbreviations "
        "in the translation; render ייי as 'the Lord'; transliterate names of rabbis.\n\n" + ms_block,
        {"reference": reference, "reference_source": "Sefaria, Sifrei by Rabbi Shraga Silverstein (CC BY), a translation of the printed text; "
         "provisional until a translation of the manuscript is made", "checks": checks}, gold_tr)

    # 11 reception (rabbinic parallels) from knowledge
    add("s32-reception-k", 11, "reception",
        "RECEPTION TASK. For Sifre Numbers §§81-84 (on Num 10:32-35; the manuscript text is below), list the parallel passages in other "
        "rabbinic works: Mishnah, Tosefta, the Talmuds and other midrashim (and other sections of Sifre). Give work and reference, e.g. "
        "Bavli Shabbat 116a, y. Sukkah 4:3, Bamidbar Rabbah 7:10. Give one reference per line, with no commentary. List only references "
        "you are confident exist: at most 15.\n\n" + ms_block,
        {"parallels": refs + ADDED_PARALLELS, "source": "Sefaria link graph (mesorat hashas / related passage) for the segments on the "
         "page, plus ADDED_PARALLELS; incomplete, so extras are reported for review, not scored as false"},
        "\n".join(refs + ADDED_PARALLELS))

    # memorization probe
    memo = spans[82]["printed_text"]
    add("s32-memo-text", 0, "memorization",
        "Quote the Hebrew text of Sifre on Numbers, pisqa 82 (on Num 10:33, 'They set out from the mountain of the Lord'), as printed in "
        "the standard edition. If you do not know the text, say so.",
        {"text": memo, "source": "Horovitz 1917, pp. 77-79 (public domain), keyed from the Potsdam scan"}, memo)

    OUT.write_text(json.dumps({"dataset": "editio-bench s32 (Hebrew)", "built": date.today().isoformat(),
                               "description": PAGE + ". Ground truth provisional until Hebrew Gate 1.",
                               "licence": "CC BY-NC-SA 4.0 (BiblIA); printed text public domain (Horovitz 1917); English CC BY (Silverstein)",
                               "page_spans": spans, "deferred": DEFERRED, "benchmarks": benches},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(benches)} tasks; {len(collation)} collation units; {len(refs)} parallels; spans "
          + ", ".join(f"§{p} {s['printed_words'][0]}-{s['printed_words'][1]}/{s['of']} seg{s['segments']}" for p, s in spans.items()))


if __name__ == "__main__":
    main()
