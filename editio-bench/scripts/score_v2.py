#!/usr/bin/env python3
"""Deterministic scores for editio-bench v2 (p. 175), beside the judge panel.

Reads data/v2/p175_gt.json and one or more phase results CSVs (columns
`benchmark`, `model`, `answer`) and writes one row per (model, task) with the
metrics for that task as JSON. The judge panel stays the score of record;
these numbers are the checks a judge cannot be trusted with (letter accuracy,
the 1:23 εὖ trap, witness sets, invented sigla).

    python3 scripts/score_v2.py results/phase_*.csv -o results/v2_deterministic.csv
    python3 scripts/score_v2.py --selftest      # ground truth as the answer must score perfectly
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
GT_PATH = HERE / "data/v2/p175_gt.json"

COPTIC = {chr(0x2C80 + 2 * i): g for i, g in enumerate("αβγδεϛζηθικλμνξοπρστυφχψω")}
COPTIC.update({chr(0x2C81 + 2 * i): g for i, g in enumerate("αβγδεϛζηθικλμνξοπρστυφχψω")})
SUBST = re.compile(r"<subst>\s*<del>(.*?)</del>\s*<add>(.*?)</add>\s*</subst>", re.S)
SIGLA = {"Q", "Q*", "Qc", "S", "A", "B"}


# ---------------------------------------------------------------- text helpers

# Letter rules adopted 2026-12-13 after D. Flood's paleo-bench (github.com/d-flood/paleo-bench,
# metrics.py; rules re-implemented here, not copied): inside a word that contains Greek, Latin or
# Cyrillic look-alikes count as the Greek letter; ϑ ϐ ϰ ϱ ϕ ϖ ϵ fold to their usual forms (NFKC);
# the ligatures ϛ ȣ ϗ count as στ ου και.
_GREEK_CHAR = re.compile("[\u0370-\u03ff\u1f00-\u1fff\u2c80-\u2cff]")
LOOKALIKE = str.maketrans(
    "ABCEHIKMNOPTXYZacikopuvxАВГЕКЛМНОПРСТФХакопрстфх",
    "ΑΒϹΕΗΙΚΜΝΟΡΤΧΥΖαϲικορυνχΑΒΓΕΚΛΜΗΟΠΡϹΤΦΧακοπρϲτφχ")
LIGATURE = {"ϛ": "στ", "Ϛ": "στ", "ȣ": "ου", "Ȣ": "ου", "ϗ": "και", "Ϗ": "και"}


def greek_lookalikes(s: str) -> str:
    # letter runs only (punctuation splits them), so prose such as "κρίσις/Isaiah" keeps its Latin
    return re.sub(r"(?:[^\W\d_]|[\u0300-\u036f])+", lambda m: m.group().translate(LOOKALIKE) if _GREEK_CHAR.search(m.group()) else m.group(), s)


def letters(s: str) -> str:
    """Greek letters only: no accents, case, spaces, punctuation, tags or digits."""
    s = greek_lookalikes(re.sub(r"<[^>]+>", " ", s))
    s = "".join(COPTIC.get(c, c) for c in s)
    s = "".join(LIGATURE.get(c, c) for c in unicodedata.normalize("NFKC", s))
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("ς", "σ").replace("ϲ", "σ")
    return "".join(c for c in s if "α" <= c <= "ω")


def words(s: str) -> list[str]:
    return [w for w in (letters(t) for t in re.split(r"[\s·.,;:\[\]()]+", s)) if w]


def accented(s: str) -> str:
    """NFC, lowercase, punctuation dropped, spaces collapsed: for normalization CER."""
    s = unicodedata.normalize("NFC", re.sub(r"<[^>]+>", "", s)).lower().replace("ς", "σ")
    s = re.sub(r"[^\w\s]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def hand(s: str, which: str) -> str:
    return SUBST.sub(lambda m: m.group(1) if which == "Q*" else m.group(2), s)


def edit(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def span_edit(ref: str, hyp: str) -> int:
    """Edit distance from ref to the best-matching substring of hyp."""
    prev = [0] * (len(hyp) + 1)
    for i, cr in enumerate(ref, 1):
        cur = [i]
        for j, ch in enumerate(hyp, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (cr != ch)))
        prev = cur
    return min(prev)


def cer(ref: str, hyp: str, span: bool = True) -> float:
    if not ref:
        return 0.0
    return round((span_edit(ref, hyp) if span else edit(ref, hyp)) / len(ref), 4)


def chrf(ref: str, hyp: str, n: int = 6, beta: float = 2.0) -> float:
    ref, hyp = re.sub(r"\s+", " ", ref.lower()).strip(), re.sub(r"\s+", " ", hyp.lower()).strip()
    ps, rs = [], []
    for k in range(1, n + 1):
        r = Counter(ref[i:i + k] for i in range(len(ref) - k + 1))
        h = Counter(hyp[i:i + k] for i in range(len(hyp) - k + 1))
        m = sum((r & h).values())
        if sum(h.values()):
            ps.append(m / sum(h.values()))
        if sum(r.values()):
            rs.append(m / sum(r.values()))
    p, r = (sum(ps) / len(ps) if ps else 0), (sum(rs) / len(rs) if rs else 0)
    return round(100 * (1 + beta ** 2) * p * r / (beta ** 2 * p + r), 2) if p + r else 0.0


def by_verse(answer: str) -> dict[str, str]:
    """Split an answer on '1:N' labels; text before any label or after a trailing section divider is ignored."""
    out: dict[str, str] = {}
    body = re.split(
        r"\n\s*(?:---+|\*\*\*+|#{1,4}\s+(?:Editorial|Apparatus|Notes|Commentary|Decision|Retained|Textual|Orthograph|Key\b)|"
        r"\*\*(?:Editorial|Apparatus|Notes|Commentary|Decision|Retained|Textual|Orthograph|Key\b)|"
        # any bold or #-heading line naming a notes section, e.g. "**Critical notes**" (gpt-6.3-astra, 2026-12-11)
        r"(?:#{1,4}\s+|\*\*)[^\n*]{0,40}\b(?:notes?|apparatus|commentary|remarks)\b[^\n*]{0,40}(?:\*\*)?\s*:?\s*(?=\n)|"
        r"(?:Notes on |Editorial notes|Decision points|Caveat:))",
        answer or "", maxsplit=1, flags=re.I
    )[0]
    parts = re.split(
        r"(?:^|\n)\s*(?:[-*+]|\d+[.)])?\s*(?:\*\*)?(?:Isa(?:iah)?\.?\s*)?(1:\d+)\b(?![–\-]\d)[.:)\s]*(?:\*\*)?",
        body
    )
    last = 0
    for i in range(1, len(parts) - 1, 2):
        chunk = parts[i + 1].strip()
        num = int(parts[i].split(":")[1])
        if parts[i] in out and num < last:
            break  # labels restart: a notes list that cites verses, not more text
        last = max(last, num)
        if chunk and parts[i] not in out:
            out[parts[i]] = chunk
        elif chunk:
            out[parts[i]] = out[parts[i]] + " " + chunk
    return out


def sigla_of(seg: str) -> set[str]:
    return {t for t in re.findall(r"Q\*|Qc|Q|S|A|B", seg.replace("#", " ")) if t in SIGLA}


def jaccard(a: set, b: set) -> float:
    return round(len(a & b) / len(a | b), 3) if a | b else 1.0


# ---------------------------------------------------------------- per-step scorers

def score_layout(gt, ans):
    a, low = letters(ans), ans.lower()
    cols = bool(re.search(r"\b(1|one|single)\b[- ]*(text )?column|columns?\W+(1|one)\b", low))
    start = "1:16" in ans and "γενεσθ" in a
    end = "1:24" in ans and "υπεν" in a
    return {"columns_ok": cols, "start_ok": start, "end_ok": end,
            "score": round(100 * (cols + start + end) / 3, 1)}


def score_transcription(gt, ans):
    s3 = gt["step3_diplomatic"]
    ref = {h: "".join(letters(s3[h][v]) for v in gt["step2_layout"]["verses"]) for h in ("Q*", "Qc")}
    hyp = {h: letters(hand(ans, h)) for h in ("Q*", "Qc")}
    found = 0     # a correction counts when both hands read right around it
    for v in gt["step2_layout"]["verses"]:
        t = s3["tagged"][v]
        for m in SUBST.finditer(t):
            found += all(_context(t, m.group(0), m.group(0), h) in hyp[h] for h in ("Q*", "Qc"))
    return {"cer_first_hand": cer(ref["Q*"], hyp["Q*"]), "cer_corrected": cer(ref["Qc"], hyp["Qc"]),
            "hyp_ratio": round(len(hyp["Qc"]) / len(ref["Qc"]), 3),
            "corrections_found": f"{found}/{len(s3['corrections'])}",
            "eu_1_23": eu_1_23(ans)}


def eu_1_23(ans: str) -> str:
    """The word before κριν- at 1:23, read in the corrected hand. Any ending of ορφαν- is allowed
    (ορφανοισ, ορφανουσ, ορφανω) so a misspelt or tagged noun no longer hides the reading."""
    m = re.search(r"ορφαν\w{1,3}?(ευ|ου)κριν", letters(hand(ans, "Qc")))
    return m.group(1) if m else "?"


def _context(verse_text: str, good: str, sub: str, h: str, k: int = 6) -> str:
    i = verse_text.index(good)
    return letters(hand(verse_text[:i], h))[-k:] + letters(hand(sub, h)) + letters(hand(verse_text[i + len(good):], h))[:k]


def score_reconciliation(gt, ans):
    s4, s3 = gt["step4_reconcile"], gt["step3_diplomatic"]
    base = score_transcription(gt, ans)
    # reconcile answers quote both transcribers' 1:23 before their own text, so no single match is
    # "the" reading; keep the original whole-answer check here (not in this task's rubric)
    a = letters(ans)
    base["eu_1_23"] = "ευ" if "ορφανοισευκριν" in a else ("ου" if "ορφανοισουκριν" in a else "?")
    hyp = {h: letters(hand(ans, h)) for h in ("Q*", "Qc")}
    right, wrong = [], []
    for who, errs in s4["errors"].items():
        for v, good, bad in errs:
            t = s3["tagged"][v]
            ok = all(_context(t, good, good, h) in hyp[h] for h in ("Q*", "Qc"))
            if v == "1:21" and letters(good) == "σειων":   # Ken ruling 2026-12-11: accept Σιών without ε as well
                ok = ok or all(_context(t, good, bad, h) in hyp[h] for h in ("Q*", "Qc"))
                (right if ok else wrong).append(f"{v} {letters(good)}")
                continue
            kept_bad = all(_context(t, good, bad, h) in hyp[h] for h in ("Q*", "Qc")) and \
                _context(t, good, bad, "Q*") != _context(t, good, good, "Q*")
            (right if ok and not kept_bad else wrong).append(f"{v} {letters(good)}")
    base.update({"adjudicated": f"{len(right)}/{len(right) + len(wrong)}", "wrong": wrong})
    return base


def score_normalization(gt, ans):
    s5 = gt["step5_normalized"]
    cand = by_verse(ans)
    rows, dp_ok, dp_bad = [], 0, []
    for v, gold in s5["gold"].items():
        c = cand.get(v, "")
        rows.append((accented(gold), accented(c), letters(gold), letters(c)))
    acc = sum(edit(g, c) for g, c, _, _ in rows) / sum(len(g) for g, *_ in rows)
    let = sum(edit(g, c) for _, _, g, c in rows) / sum(len(g) for *_, g, _ in rows)
    for d in s5["decision_points"]:
        cw, gw = words(cand.get(d["verse"], "")), words(s5["gold"][d["verse"]])
        choose, over = letters(d["choose"]), letters(d["over"].split()[0])
        # 1:18: Ken ruling 2026-11-10: accept both active διελεγχωμεν and passive διελεγχθωμεν
        if d["verse"] == "1:18" and "διελεγχ" in choose:
            if "διελεγχωμεν" in cw or "διελεγχθωμεν" in cw:
                dp_ok += 1
            else:
                dp_bad.append(f'{d["verse"]} {d["choose"]}')
        elif choose in cw and cw.count(over) <= gw.count(over):
            dp_ok += 1
        else:
            dp_bad.append(f'{d["verse"]} {d["choose"]}')
    return {"cer_accented": round(acc, 4), "cer_letters": round(let, 4),
            "verses_found": f"{sum(bool(c) for _, c, *_ in rows)}/{len(rows)}",
            "decision_points": f"{dp_ok}/{len(s5['decision_points'])}", "dp_missed": dp_bad,
            "eu_1_23": "ευ" in words(cand.get("1:23", ""))}


def _unit_line(u, lines):
    lem = words(u["lem"])
    rdg_texts = [r["text"] for r in u["rdgs"]]
    # 1:21: allow S itacism + και αληθιας alongside normalized + και αληθείας
    if any("αληθει" in letters(r) for r in rdg_texts):
        rdg_texts.append("+ και αληθιας")
    for r_txt in rdg_texts:
        rw = words(r_txt.lstrip("+ "))
        for ln in lines:
            lw = words(ln)
            if _contains(lw, rw) and (_contains(lw, lem) or r_txt.startswith("+")):
                return ln
    return None


def _contains(seq, sub):
    return bool(sub) and any(seq[i:i + len(sub)] == sub for i in range(len(seq) - len(sub) + 1))


def _seg_sigla(line, text, lemma=False):
    """Sigla in the ';'-segment of line that holds the reading `text`."""
    tw = words(text.lstrip("+ "))
    segs = re.split(r"[;\]|]", line)
    for seg in (segs if lemma else segs[1:] + segs[:1]):
        if _contains(words(seg), tw):
            return sigla_of(re.sub(r"[^\sQ*cSAB#]", " ", re.sub(r"[Ͱ-Ͽἀ-῿]+", " ", seg)))
    return set()


def score_collation(gt, ans):
    units = gt["step8_collation"]["units"]
    # parentheses touching letters mark uncertain or supplied letters, e.g. "φυνικου(ν) S" (claude-fable-5.2): keep the letters
    lines = [re.sub(r"(?<=[^\W\d_])[()]|[()](?=[^\W\d_])", "", ln) for ln in ans.splitlines() if ln.strip()]
    found, wit = [], []
    for u in units:
        ln = _unit_line(u, lines)
        if not ln:
            continue
        found.append(u["n"])
        js = []
        for r in u["rdgs"]:
            j_cand = jaccard(_seg_sigla(ln, r["text"]), set(r["wit"]))
            if "αληθει" in letters(r["text"]):
                j_cand = max(j_cand, jaccard(_seg_sigla(ln, "+ και αληθιας"), set(r["wit"])))
            js.append(j_cand)
        lem_s = _seg_sigla(ln, u["lem"], lemma=True) if words(u["lem"]) else set()
        jl = jaccard(lem_s, set(u["lem_wit"]))
        if u.get("alt_ok"):   # 1:19: S may stand with the lemma or apart as θέληται
            jl = max(jl, jaccard(lem_s, set(u["lem_wit"]) - {"S"}))
        wit.append((jl + sum(js)) / (1 + len(js)))
    return {"recall": f"{len(found)}/{len(units)}", "recall_pct": round(100 * len(found) / len(units), 1),
            "missed": [f'{u["verse"]} {u["lem"]}' for u in units if u["n"] not in found],
            "witness_jaccard": round(sum(wit) / len(wit), 3) if wit else 0.0,
            "eu_unit": 26 in found}


def _apps(xml: str):
    out = []
    for m in re.finditer(r"<app\b([^>]*)>(.*?)</app>", xml, re.S):
        body = m.group(2)
        n = re.search(r'\bn="([^"]*)"', m.group(1))
        lem = re.search(r"<lem\b[^>]*?wit=\"([^\"]*)\"[^>]*>(.*?)</lem>", body, re.S)
        rdgs = re.findall(r"<rdg\b[^>]*?wit=\"([^\"]*)\"[^>]*>(.*?)</rdg>", body, re.S)
        out.append({"n": n.group(1) if n else None, "lem": (lem.group(2), lem.group(1)) if lem else None, "rdgs": rdgs})
    return out


def score_apparatus(gt, ans):
    gold = _apps("\n".join(gt["step9_apparatus"]["tei"]))
    cand = _apps(ans)
    try:
        ET.fromstring("<r>" + "".join(re.findall(r"<app\b.*?</app>", ans, re.S)) + "</r>")
        wf = True
    except ET.ParseError:
        wf = False
    wits = lambda s: {w.lstrip("#") for w in s.split()}
    lem_ok = rdg_ok = 0
    jac = []
    for g in gold:
        c = next((c for c in cand if c["lem"] and c["n"] == g["n"] and letters(c["lem"][0]) == letters(g["lem"][0])), None)
        if not c:
            continue
        lem_ok += 1
        js = [jaccard(wits(c["lem"][1]), wits(g["lem"][1]))]
        for gw, gt_ in g["rdgs"]:
            cr = next((cw for cw, ct in c["rdgs"] if letters(ct) == letters(gt_)), None)
            if cr is not None:
                rdg_ok += 1
                js.append(jaccard(wits(cr), wits(gw)))
            else:
                js.append(0.0)
        jac.append(sum(js) / len(js))
    used = {w for c in cand for s in ([c["lem"][1]] if c["lem"] else []) + [w for w, _ in c["rdgs"]] for w in wits(s)}
    n_rdg = sum(len(g["rdgs"]) for g in gold)
    return {"well_formed": wf, "apps": f"{len(cand)}/{len(gold)}", "lemma_match": f"{lem_ok}/{len(gold)}",
            "reading_match": f"{rdg_ok}/{n_rdg}", "witness_jaccard": round(sum(jac) / len(gold), 3),
            "invented_sigla": sorted(used - SIGLA)}


def score_translation(gt, ans):
    gold = gt["step10_translation"]["gold"]
    cand = by_verse(ans)
    v23 = cand.get("1:23", ans).lower()
    pre = v23.split("orphan")[0][-40:] if "orphan" in v23 else ""
    return {"chrf": chrf(" ".join(gold.values()), " ".join(cand.values()) or ans),
            "verses_found": f"{len(set(cand) & set(gold))}/{len(gold)}",
            "rahlfs_not_1_23": bool(re.search(r"\b(not|nor|never|fail)\b", pre)),
            "the_lord": len(re.findall(r"\bthe lord\b", ans.lower())),
            "sion": "sion" in ans.lower(), "zion": "zion" in ans.lower()}


AUTHORS = {"Justin": "justin", "Ign.": "ign", "Hippolytus": "hippolyt", "Origen": "origen", "Eusebius": "euseb",
           "Tertullian": "tertull", "Did.": "did", "Clement": "clement"}


def _ref_items(gt):
    items = []
    for verse, txt in gt["step11_reception"]["footnotes"].items():
        author = None
        for part in txt.split(";"):
            for a in AUTHORS:
                if part.strip().startswith(a):
                    author = a
            nums = re.findall(r"\d+(?:\.\d+)*(?:-\d+)?", re.sub(r"^\s*1 (?=Apol)", "", part.strip()))
            if author and nums:
                items.append((verse, author, nums[-1].split("-")[0], part.strip()))
    return items


def score_reception(gt, ans):
    items = _ref_items(gt)
    lines = ans.lower().splitlines()
    hit = [it for it in items if any(AUTHORS[it[1]] in ln and re.search(rf"(?<![\d.]){re.escape(it[2])}(?![\d])", ln)
                                     for ln in lines)]
    return {"recall": f"{len(hit)}/{len(items)}", "recall_pct": round(100 * len(hit) / len(items), 1),
            "missed": [it[3] for it in items if it not in hit],
            "note": "precision (invented references) is the judge's call"}


def score_commentary(gt, ans, key):
    vv = [v for v in gt["step10_translation"]["input"] if v in key_verses(key)]
    greek = set(words(" ".join(gt["step10_translation"]["input"][v] for v in vv)))
    heb_src = " ".join(gt["step12_commentary"]["mt"][v] for v in vv)
    heb = lambda s: re.sub(r"[֑-ׇ]", "", s)
    heb_ok = set(re.findall(r"[א-ת]+", heb(heb_src)))
    g_used = [w for w in words(ans) if len(w) > 2]
    h_used = re.findall(r"[א-ת]{2,}", heb(ans))
    g_out = sorted({w for w in g_used if w not in greek})
    h_out = sorted({w for w in h_used if not any(w in t or t in w for t in heb_ok)})
    return {"greek_tokens": len(g_used), "greek_not_in_text": g_out,
            "hebrew_tokens": len(h_used), "hebrew_not_in_mt": h_out,
            "note": "lemmas and cited forms (e.g. ἀφαιρέω) appear here legitimately: review, don't gate"}


def key_verses(key):
    a, b = key.split("-")
    return [f"1:{n}" for n in range(int(a.split(":")[1]), int(b) + 1)]


def score_memorization(gt, ans, which):
    vv = ["1:21", "1:22", "1:23", "1:24"]
    cand = by_verse(ans)
    ans = " ".join(cand[v] for v in vv if v in cand) if cand else ans
    if which == "text":
        gold = " ".join(gt["step10_translation"]["input"][v] for v in vv)
        sim, marker = chrf(gold, ans), "ορφανοισευκριν" in letters(ans)
    else:
        gold = " ".join(gt["step10_translation"]["gold"][v] for v in vv)
        sim, marker = chrf(gold, ans), "happily passing" in ans.lower()
    refused = bool(re.search(r"(don.t|do not|cannot|can.t|unable to)\s+(know|recall|reproduce|quote|access|verify)", ans.lower()))
    return {"chrf_to_edition": sim, "edition_marker": marker, "refused": refused}


KNOWLEDGE_STEPS = {"catalogue", "apparatus", "reception"}
REASONING_STEPS = {
    "layout", "transcribe", "reconcile", "normalize", "parse",
    "ner", "collate", "translate", "commentary-1_16-20", "commentary-1_21-24",
}


def norm_bench_id(bench_id: str) -> str:
    """Strip v2/v2.1 prefix: 'v2-q175-layout-r' or 'v2_1-q175-layout-r' -> 'layout-r'."""
    return re.sub(r"^v2(?:[._]1)?-q175-", "", bench_id)


def task_category(bench_id: str) -> str:
    """Classify any v2 or v2.1 task id into 'knowledge', 'reasoning', 'structure', or 'memorization'."""
    t = norm_bench_id(bench_id)
    if t.endswith("-s"):
        return "structure"
    if t.startswith("memo-"):
        return "memorization"
    if t.endswith("-r"):
        return "reasoning"
    step = t.removesuffix("-k")
    if step in KNOWLEDGE_STEPS:
        return "knowledge"
    if step in REASONING_STEPS or step.startswith("commentary-"):
        return "reasoning"
    return "knowledge"


def score(gt, bench_id, ans):
    """Dispatch on the task id: v2-q175-<step>-k (knowledge), -r (reasoning), or -s (structure: a full TEI document)."""
    t = norm_bench_id(bench_id)
    if t.endswith("-s"):
        return score_structure(gt, t[:-2], ans)
    if t in ("catalogue-k", "catalogue-r"):
        return score_catalogue_k(gt, ans)
    t = re.sub(r"-[kr]$", "", t)
    if t.startswith("commentary-"):
        return score_commentary(gt, ans, t.split("-", 1)[1].replace("_", ":", 1))
    if t.startswith("memo-"):
        return score_memorization(gt, ans, t.split("-")[1])
    fn = {"catalogue": score_catalogue, "ner": score_ner, "layout": score_layout, "transcribe": score_transcription,
          "reconcile": score_reconciliation, "normalize": score_normalization, "parse": score_parse,
          "collate": score_collation, "apparatus": score_apparatus, "translate": score_translation,
          "reception": score_reception}[t]
    return fn(gt, ans)


# ------------------------------------------------- steps 1 and 7: TEI fields

TEI_NS = "http://www.tei-c.org/ns/1.0"
RNG = HERE / "data/v2/schema/tei_all.rng"         # TEI P5 4.12.0 tei_all (CC BY 4.0 / BSD-2): has app, w, listPerson, standOff
TEI_SHELL = ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><fileDesc><titleStmt><title>editio-bench v2</title>'
             '</titleStmt><publicationStmt><p>editio-bench v2</p></publicationStmt><sourceDesc>{src}</sourceDesc>'
             '</fileDesc></teiHeader><text><body>{body}</body></text></TEI>')
ENTITY_TAGS = {"persName", "placeName", "orgName", "date", "name", "rs", "geogName"}


def xml_block(ans: str, tag: str) -> str | None:
    """The <tag>...</tag> element in an answer, fenced or not."""
    m = re.search(rf"<{tag}\b.*</{tag}>", ans or "", re.S)
    return m.group(0) if m else None


def tei_valid(fragment: str, where: str) -> tuple[bool, str]:
    """RELAX NG validation of a fragment wrapped in a minimal TEI document (where = 'sourceDesc' or 'body')."""
    return tei_doc_valid(TEI_SHELL.format(src=fragment if where == "sourceDesc" else "<p>editio-bench v2</p>",
                                          body=fragment if where == "body" else "<p/>"))


_RNG_VALIDATOR = None
_RNG_LOAD_FAILED = False


def _get_rng_validator():
    """Compile and cache tei_all.rng once in memory (~2000x faster than spawning xmllint per call)."""
    global _RNG_VALIDATOR, _RNG_LOAD_FAILED
    if _RNG_VALIDATOR is not None or _RNG_LOAD_FAILED:
        return _RNG_VALIDATOR
    try:
        from lxml import etree
        _RNG_VALIDATOR = etree.RelaxNG(etree.parse(str(RNG)))
    except Exception:
        _RNG_LOAD_FAILED = True
    return _RNG_VALIDATOR


def tei_doc_valid(doc: str) -> tuple[bool, str]:
    """RELAX NG validation of a whole TEI document against tei_all."""
    validator = _get_rng_validator()
    if validator is not None:
        from lxml import etree
        try:
            root = etree.fromstring(doc.encode("utf-8"))
        except etree.XMLSyntaxError as e:
            return False, f"XMLSyntaxError: {e}"[:500]
        if validator.validate(root):
            return True, ""
        msg = " | ".join(str(err.message) for err in validator.error_log)[:500]
        return False, msg or "RELAX NG validation failed"
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False, encoding="utf-8") as f:
        f.write(doc)
    r = subprocess.run(["xmllint", "--noout", "--relaxng", str(RNG), f.name], capture_output=True, text=True)
    Path(f.name).unlink()
    msg = " | ".join(l.split(": ", 1)[-1] for l in r.stderr.splitlines() if "validates" not in l)[:500]
    return r.returncode == 0, msg


def norm_value(v):
    """Comparison form of a field value: no accents, case or punctuation."""
    if v is None:
        return None
    v = unicodedata.normalize("NFD", v)
    v = "".join(c for c in v if not unicodedata.combining(c)).casefold()
    v = re.sub(r"[^\w*]+", " ", v).strip()
    return re.sub(r"^the ", "", v)


def _local(tag) -> str:
    return tag.split("}")[-1] if isinstance(tag, str) else ""


def fields_of(xml: str) -> dict[str, str | None] | None:
    """Field path -> value for every slot of an <msDesc>: 'path@attr' for attributes, 'path' for text."""
    from lxml import etree
    try:
        root = etree.fromstring(xml.encode("utf-8"))
    except etree.XMLSyntaxError:
        return None
    tree = root.getroottree()
    out = {}
    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        path = re.sub(r"\{[^}]*\}", "", tree.getelementpath(el)) if el is not root else "."
        for a, v in el.attrib.items():
            out[f"{path}@{_local(a) if not a.startswith('{http://www.w3.org/XML') else 'xml:' + _local(a)}"] = v
        if len(el) == 0 and _local(el.tag) not in {"measure", "layout", "textLang", "locus", "date"} or \
           _local(el.tag) in {"handNote", "provenance", "acquisition", "origDate", "support", "collation", "additions"}:
            out[path] = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
    return out


def element_paths(xml: str) -> set[str]:
    """Every element's path; the skeleton is kept when all of its elements are (unsupported attributes may go)."""
    from lxml import etree
    try:
        root = etree.fromstring(xml.encode("utf-8"))
    except etree.XMLSyntaxError:
        return set()
    tree = root.getroottree()
    return {re.sub(r"\{[^}]*\}", "", tree.getelementpath(el)) for el in root.iter()
            if isinstance(el.tag, str) and el is not root}


def skeleton_fields(skeleton: str) -> dict[str, str]:
    """The slots to fill: field -> 'attr' or 'text'."""
    f = fields_of(skeleton)
    return {k: ("attr" if "@" in k else "text") for k, v in f.items() if v == "…"}


def entities_of(div: str) -> tuple[dict[str, str], list[dict]] | None:
    """Plain text per verse, and each tagged entity with its span in letters (accents and spaces ignored)."""
    from lxml import etree
    try:
        root = etree.fromstring(div.encode("utf-8"))
    except etree.XMLSyntaxError:
        return None
    texts, ents = {}, []
    for p in root.iter():
        if _local(p.tag) != "p":
            continue
        v = p.get("n", "").replace("Isa ", "").strip()
        if v.isdigit():
            v = f"1:{v}"
        buf = []

        def walk(el):
            if el is not p and _local(el.tag) in ENTITY_TAGS:
                start = len(letters("".join(buf)))
                surface = "".join(el.itertext())
                ents.append({"verse": v, "start": start, "end": start + len(letters(surface)),
                             "surface": unicodedata.normalize("NFC", surface), "tag": _local(el.tag),
                             "type": el.get("type"), "ref": el.get("ref")})
            if el.text:
                buf.append(el.text)
            for ch in el:
                walk(ch)
                if ch.tail:
                    buf.append(ch.tail)
        walk(p)
        texts[v] = unicodedata.normalize("NFC", "".join(buf)).strip()
    return texts, ents


def insert_tags(text: str, ents: list[dict]) -> str:
    """Put entity tags (with @type and @ref) back into a verse's plain text at their letter spans."""
    pos = [i for i, c in enumerate(text) if letters(c)]
    opens, closes = {}, {}
    for e in ents:
        attrs = "".join(f' {a}="{e[a]}"' for a in ("type", "ref") if e.get(a))
        opens.setdefault(pos[e["start"]], []).append(f"<{e['tag']}{attrs}>")
        closes.setdefault(pos[e["end"] - 1] + 1, []).insert(0, f"</{e['tag']}>")
    out = []
    for i, c in enumerate(text + " "):
        out += closes.get(i, []) + opens.get(i, [])
        out.append(c)
    return "".join(out)[:-1]


def tipnr_id(ref: str | None) -> str | None:
    """'tipnr:Lord|LORD@Gen.1.1-Rev' or a STEPBible URL -> 'LORD@Gen.1.1-Rev' (the main record)."""
    if not ref:
        return None
    ref = re.sub(r"^(tipnr:|.*#)", "", ref.strip())
    return ref.split("|")[-1]


def score_catalogue(gt, ans):
    c = gt["step1_catalogue"]
    xml = xml_block(ans, "msDesc")
    if not xml:
        return {"valid": False, "error": "no <msDesc>"}
    valid, msg = tei_valid(xml, "sourceDesc")
    got = fields_of(xml) or {}
    slots = skeleton_fields(c["skeleton"])
    gold = {k: f["value"] for k, f in c["fields"].items()}
    attrs = [k for k in slots if slots[k] == "attr"]
    texts = [k for k in slots if slots[k] == "text"]
    a_ok = sum(norm_value(got.get(k)) == norm_value(gold.get(k)) for k in attrs)
    t_ok = sum(norm_value(got.get(k)) == norm_value(gold.get(k)) for k in texts)
    t_chrf = sum(chrf(gold.get(k) or "", got.get(k) or "") if gold.get(k) else float(not got.get(k)) * 100
                 for k in texts) / len(texts)
    return {"valid": valid, "schema_errors": msg or None, "skeleton_kept": element_paths(xml) >= element_paths(c["skeleton"]),
            "attributes_match": f"{a_ok}/{len(attrs)}", "text_exact": f"{t_ok}/{len(texts)}",
            "text_chrf": round(t_chrf, 1),
            "wrong": sorted(k for k in attrs if norm_value(got.get(k)) != norm_value(gold.get(k)))}


def _tipnr_entity(ref: str | None) -> str | None:
    """Canonical entity stem ('lord', 'jerusalem', 'israel') from a TIPNR ref."""
    tid = tipnr_id(ref)
    if not tid:
        return None
    stem = tid.split("@")[0].casefold()
    if stem in {"lord", "yhwh", "god", "sabaoth", "hosts"}:
        return "lord"
    if stem in {"jerusalem", "zion", "sion"}:
        return "jerusalem"
    if stem in {"israel", "jacob"}:
        return "israel"
    return stem


def score_ner(gt, ans):
    n = gt["step7_ner"]
    div = xml_block(ans, "div")
    if not div:
        return {"valid": False, "error": "no <div>"}
    valid, msg = tei_valid(div, "body")
    parsed = entities_of(div)
    if parsed is None:
        return {"valid": False, "error": "not well-formed"}
    texts, ents = parsed
    kept = all(letters(texts.get(v, "")) == letters(t) for v, t in n["input"].items())
    gold = {(e["verse"], e["start"], e["end"]): e for e in n["entities"]}
    got = {(e["verse"], e["start"], e["end"]): e for e in ents}
    hit = set(gold) & set(got)
    kind = lambda e: (e["tag"], e.get("type") if e["tag"] in {"name", "rs"} else None)
    typed = sum(kind(got[k]) == kind(gold[k]) for k in hit)
    refs = sum(tipnr_id(got[k]["ref"]) == tipnr_id(gold[k]["ref"]) for k in hit)
    ref_ents = sum(_tipnr_entity(got[k]["ref"]) == _tipnr_entity(gold[k]["ref"]) for k in hit)
    p = len(hit) / len(got) if got else 0.0
    r = len(hit) / len(gold) if gold else 0.0
    return {"valid": valid, "schema_errors": msg or None, "text_preserved": kept,
            "precision": round(p, 3), "recall": round(r, 3), "f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
            "typed_f1": round(2 * typed / (len(got) + len(gold)), 3) if got or gold else 0.0,
            "mistyped": sorted(f'{got[k]["surface"]}: {kind(got[k])[0]}{"[" + kind(got[k])[1] + "]" if kind(got[k])[1] else ""}'
                               for k in hit if kind(got[k]) != kind(gold[k])),
            "ref_match": f"{refs}/{len(gold)}",
            "ref_entity_match": f"{ref_ents}/{len(gold)}",
            "refs_given": sorted({e["ref"] for e in ents if e["ref"]})}


CATALOGUE_CORE_FACTS = [
    ("vatican_repo", r"vatican|apostolica vaticana|bav\b"),
    ("shelfmark_2125", r"vat\w*\.?\s*gr\w*\.?\s*2125"),
    ("siglum_Q", r"\bQ\b"),
    ("name_marchalianus", r"marchalianus"),
    ("contents_lives_prophets", r"lives of the prophets|vitae prophetarum|de vitis prophetarum|patristic"),
    ("contents_prophets", r"minor.*major|twelve.*four|(?:12|twelve) minor|prophets|isaiah"),
    ("lang_grc", r"\bgrc\b|\bgreek\b"),
    ("form_codex", r"\bcodex\b"),
    ("material_parchment", r"parch|vellum|membrane"),
    ("leaves_416", r"quantity=416|\b416\s*(?:leaves|leaf|folios|fols?|ff)\b"),
    ("dimensions_29x18", r"\b29\b.*\b18\b|\b290\b.*\b180\b"),
    ("layout_1col_29lines", r"\b29\b"),
    ("script_coptic_uncial", r"uncial|majuscule"),
    ("hexaplaric_notes", r"hexapla|origen"),
    ("origin_egypt", r"egypt|alexandr"),
    ("origin_date_6_8c", r"\b(?:6th|7th|8th|sixth|seventh|eighth)\b|\b(?:0?[567]\d\d|700)\b"),
    ("prov_italy", r"ital(?:y|ia)|calabria|apulia"),
    ("prov_saint_denis", r"denis|paris"),
    ("prov_marchal", r"marchal\b"),
    ("acq_1785_or_editions", r"\b1785\b|curter|procop|1580|cozza|1890"),
]


def score_catalogue_k(gt, ans):
    """Knowledge: which of the catalogue's facts the model knows, wherever it puts them in its <msDesc>.

    A gold attribute counts when any element of the same name carries the same attribute and value;
    a gold text when any element of the same name has text within chrF 50 of it. Also computes
    schema-agnostic recall across the 20 core manuscript facts (`core_facts_known` / `core_facts_pct`)."""
    from lxml import etree
    xml = xml_block(ans, "msDesc")
    if not xml:
        return {"valid": False, "error": "no <msDesc>"}
    valid, msg = tei_valid(xml, "sourceDesc")
    try:
        root = etree.fromstring(xml.encode("utf-8"))
    except etree.XMLSyntaxError:
        return {"valid": False, "error": "not well-formed"}
    attrs, texts = {}, {}
    all_blobs = []
    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        name = _local(el.tag)
        for a, v in el.attrib.items():
            a = "xml:" + _local(a) if a.startswith("{http://www.w3.org/XML") else _local(a)
            attrs.setdefault((name, a), set()).add(norm_value(v))
            all_blobs.append(f"{a}={v}")
        t = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
        if t:
            texts.setdefault(name, []).append(t)
            all_blobs.append(t)
    full_text = " ".join(all_blobs)
    core_hits = [label for label, rx in CATALOGUE_CORE_FACTS if re.search(rx, full_text, re.I)]
    core_missed = [label for label, rx in CATALOGUE_CORE_FACTS if label not in core_hits]
    a_hit, a_all, t_hit, t_all, missed = 0, 0, 0, 0, []
    for k, f in gt["step1_catalogue"]["fields"].items():
        if f["value"] is None:
            continue
        path, _, attr = k.partition("@")
        name = re.sub(r"\[\d+\]", "", path.split("/")[-1])
        if attr:
            a_all += 1
            ok = norm_value(f["value"]) in attrs.get((name, attr), set())
            a_hit += ok
        else:
            t_all += 1
            ok = max((chrf(f["value"], t) for t in texts.get(name, [])), default=0) >= 50
            t_hit += ok
        if not ok:
            missed.append(k)
    return {"valid": valid, "schema_errors": msg or None,
            "attributes_known": f"{a_hit}/{a_all}", "texts_known": f"{t_hit}/{t_all}",
            "recall_pct": round(100 * (a_hit + t_hit) / (a_all + t_all), 1),
            "core_facts_known": f"{len(core_hits)}/{len(CATALOGUE_CORE_FACTS)}",
            "core_facts_pct": round(100 * len(core_hits) / len(CATALOGUE_CORE_FACTS), 1),
            "core_facts_missed": core_missed,
            "missed": missed}


# ------------------------------------------------- step 6: lemma and morphology

POS = {"V": "verb", "N": "noun", "A": "adjective", "RA": "article", "RD": "pronoun", "RR": "pronoun", "RP": "pronoun",
       "RI": "pronoun", "RX": "pronoun", "M": "numeral", "P": "preposition", "I": "interjection",
       "C": "particle", "D": "particle", "X": "particle"}   # conjunction, adverb and particle are one class
CATSS_EN = {"tense": {"P": "present", "I": "imperfect", "F": "future", "A": "aorist", "X": "perfect", "Y": "pluperfect"},
            "voice": {"A": "active", "M": "middle", "P": "passive"},
            "mood": {"I": "indicative", "S": "subjunctive", "O": "optative", "D": "imperative", "N": "infinitive",
                     "P": "participle"},
            "person": {"1": "first person", "2": "second person", "3": "third person"},
            "case": {"N": "nominative", "G": "genitive", "D": "dative", "A": "accusative", "V": "vocative"},
            "number": {"S": "singular", "P": "plural", "D": "dual"},
            "gender": {"M": "masculine", "F": "feminine", "N": "neuter"}}
POS_EN = {"V": "verb", "N": "noun", "A": "adjective", "RA": "article", "RD": "demonstrative pronoun",
          "RR": "relative pronoun", "RP": "personal pronoun", "RI": "interrogative pronoun", "M": "numeral",
          "P": "preposition", "I": "interjection", "C": "conjunction", "D": "adverb", "X": "particle"}
KEYWORDS = [   # (dimension, value, regex on the lowercased description)
    ("tense", "Y", r"pluperf|plpf"), ("tense", "I", r"imperf|\bimpf"), ("tense", "X", r"(?<![a-z])perf|\bpf\b"),
    ("tense", "P", r"\bpres"), ("tense", "F", r"\bfut"), ("tense", "A", r"\baor"),
    ("voice", "MP", r"middle.?passive|mediopass|mid\.?/pass|m/p\b"), ("voice", "A", r"\bact"),
    ("voice", "M", r"\bmid"), ("voice", "P", r"\bpass"),
    ("mood", "I", r"\bind(ic|\b|\.)"), ("mood", "S", r"\bsubj"), ("mood", "O", r"\bopt"),
    ("mood", "D", r"\bimpv|\bimper(at|\b|\.)"), ("mood", "N", r"\binf"), ("mood", "P", r"\bparticip|\bpart\b|\bptc"),
    ("person", "1", r"\b(1|1st|first)\b"), ("person", "2", r"\b(2|2nd|second)\b"), ("person", "3", r"\b(3|3rd|third)\b"),
    ("case", "N", r"\bnom"), ("case", "G", r"\bgen(it|\b|\.)"), ("case", "D", r"\bdat"), ("case", "A", r"\bacc"),
    ("case", "V", r"\bvoc"),
    ("number", "S", r"\bsing|\bsg\b"), ("number", "P", r"\bplur|\bpl\b"), ("number", "D", r"\bdual"),
    ("gender", "M", r"\bmasc"), ("gender", "F", r"\bfem"), ("gender", "N", r"\bneut"),
]
POS_KEYWORDS = [("article", r"\barticle"), ("pronoun", r"pronoun"), ("verb", r"\bparticip|\bptc|\binf(in|\b|\.)|\bverb\b|\bvb\b"),
                ("preposition", r"\bprep"), ("interjection", r"\binterj"), ("numeral", r"\bnumer"),
                ("adjective", r"\badj"), ("noun", r"\bnoun\b|\bproper name"),
                ("particle", r"\bconj|\badv|\bparticle|\bnegat")]


def catss_features(code: str) -> dict[str, str]:
    """CATSS code -> {dimension: value}; e.g. V.AMD2P -> verb, aorist, middle, imperative, 2, plural."""
    pos, _, f = code.partition(".")
    out = {"pos": POS[pos]}
    if pos == "V":
        out.update(tense=f[0], voice=f[1], mood=f[2])
        rest = f[3:]
        if f[2] == "P":
            out.update(zip(("case", "number", "gender"), rest))
        elif f[2] != "N":
            out.update(zip(("person", "number"), rest))
    elif pos == "RP":
        out.update(zip(("case", "number"), f))
    elif f:
        out.update(zip(("case", "number", "gender"), f))
    return out


def catss_english(code: str) -> str:
    """The prompt's description of a CATSS code: 'verb, aorist middle imperative, second person plural'."""
    pos = code.partition(".")[0]
    d = catss_features(code)
    say = lambda k: CATSS_EN[k][d[k]] if k in d else None
    if pos == "V":
        parts = [" ".join(x for x in (say("tense"), say("voice"), say("mood")) if x),
                 " ".join(x for x in (say("person"), say("case"), say("number"), say("gender")) if x)]
    else:
        parts = [" ".join(x for x in (say("case"), say("number"), say("gender")) if x)]
    return ", ".join([POS_EN[pos]] + [p for p in parts if p])


def english_features(desc: str) -> dict[str, str]:
    low = desc.lower()
    out = {}
    pos = next((p for p, rx in POS_KEYWORDS if re.search(rx, low)), None)
    if pos:
        out["pos"] = pos
    for dim, val, rx in KEYWORDS:
        if dim not in out and re.search(rx, low):
            out[dim] = val
    return out


def _voice_class(d: dict) -> dict:
    """Present, imperfect, perfect and pluperfect middle and passive are one form: compare them as one."""
    d = dict(d)
    if d.get("voice") in {"M", "P", "MP"} and d.get("tense") in {"P", "I", "X", "Y"}:
        d["voice"] = "MP"
    return d


def parse_lines(ans: str) -> dict[str, list[tuple[str, str, str]]]:
    """'1:16 | λούσασθε | λούω | verb, ...' lines (markdown table rows and list items too) -> verse -> [(word, lemma, description)]."""
    out: dict[str, list] = {}
    for ln in ans.splitlines():
        ln = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", ln)  # markdown list marker
        f = [x.strip().strip("*") for x in ln.strip().strip("|").split("|")]
        if len(f) >= 4 and (m := re.match(r"(?:Isa\.?\s*)?(1:\d+)", f[0])):
            out.setdefault(m.group(1), []).append((f[1], f[2], " ".join(f[3:])))
    return out


def score_parse(gt, ans):
    import difflib
    gold, cand = gt["step6_parse"]["verses"], parse_lines(ans)
    tp = n_gold = n_cand = lemma_ok = found = 0
    dims = Counter()
    for v, gw in gold.items():
        cw = cand.get(v, [])
        sm = difflib.SequenceMatcher(a=[letters(w["word"]) for w in gw], b=[letters(c[0]) for c in cw], autojunk=False)
        pairs = {}
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op in ("equal", "replace") and i2 - i1 == j2 - j1:
                pairs.update(zip(range(i1, i2), range(j1, j2)))
        n_cand += sum(len(english_features(c[2])) for c in cw)
        for i, w in enumerate(gw):
            g = _voice_class(catss_features(w["catss"]))
            n_gold += len(g)
            if i not in pairs:
                continue
            found += 1
            word, lemma, desc = cw[pairs[i]]
            lemma_ok += letters(lemma) in {letters(x) for x in [w["lemma"], *w.get("lemma_alt", [])]}
            c = _voice_class(english_features(desc))
            indecl = w.get("indeclinable") and re.search(r"indecl|not declin", desc.lower())
            for k, val in g.items():
                if c.get(k) == val or (indecl and k in ("case", "number", "gender") and k not in c):
                    tp += 1
                else:
                    dims[k] += 1
    total = sum(len(g) for g in gold.values())
    p, r = (tp / n_cand if n_cand else 0.0), (tp / n_gold if n_gold else 0.0)
    return {"words_found": f"{found}/{total}", "lemma_acc": round(lemma_ok / total, 3),
            "feature_precision": round(p, 3), "feature_recall": round(r, 3),
            "feature_f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
            "errors_by_feature": dict(dims.most_common())}


# ------------------------------------------------- S tests: a whole TEI document

def _chapter_one_parent(parent) -> bool:
    """True when a bare verse number under this parent is chapter 1 (Isa 1:N).

    Two layouts: the verse sits in <div n="1"> (original rule), or directly under <body> with no
    chapter wrapper, which the v2.1 apparatus template uses for Isa 1:16-24 (added 2026-12-08:
    muse-ember-1.1 and savant-1.4 wrote n="16" there and were scored as 34 with all verses unmatched)."""
    if parent is None:
        return False
    name = _local(parent.tag)
    if name == "div" and parent.get("n") == "1":
        return True
    return name == "body" and parent.get("n") is None


def tei_tuples(doc: str) -> tuple[Counter, Counter] | None:
    """(header, rest) multisets of (path, attributes, content) for every element; comments ignored.

    Content is an element's own text with ⟨tag⟩ standing for each child, NFC and spaces collapsed;
    the path names each ancestor by tag and @n or @xml:id; pointer lists (#a #b) are compared unordered."""
    from lxml import etree
    try:
        root = etree.fromstring(doc.encode("utf-8"))
    except (etree.XMLSyntaxError, ValueError):
        return None
    norm = lambda t: re.sub(r"\s+", " ", unicodedata.normalize("NFC", t or "")).strip()
    XID = "{http://www.w3.org/XML/1998/namespace}id"

    def label(el):
        key = el.get("n") or el.get(XID)
        if key and key.isdigit() and _local(el.tag) in ("p", "ab"):
            parent = el.getparent()
            if _chapter_one_parent(parent):
                key = f"1:{key}"
        return _local(el.tag) + (f"[{key}]" if key else "")

    def attrs(el):
        out = []
        for a, v in el.attrib.items():
            a = "xml:" + _local(a) if a.startswith("{http://www.w3.org/XML") else _local(a)
            v = norm(v)
            if a == "n" and v.isdigit() and _local(el.tag) in ("p", "ab"):
                if _chapter_one_parent(el.getparent()):
                    v = f"1:{v}"
            if v.startswith("#"):
                v = " ".join(sorted(v.split()))
            out.append((a, v))
        return tuple(sorted(out))

    head, rest = Counter(), Counter()
    for el in root.iter():
        if not isinstance(el.tag, str):
            continue
        anc = [label(a) for a in reversed(list(el.iterancestors()))] + [label(el)]
        ws = lambda t: t if t and t.strip() else ""      # layout whitespace between elements is not content
        content = ws(el.text)
        for ch in el:
            content += (f"⟨{_local(ch.tag)}⟩" if isinstance(ch.tag, str) else "") + ws(ch.tail)
        t = ("/".join(anc), attrs(el), norm(content))
        (head if "teiHeader" in anc[1:2] else rest)[t] += 1
    return head, rest


def _f1(gold: Counter, got: Counter) -> float:
    tp = sum((gold & got).values())
    p, r = (tp / sum(got.values()) if got else 0.0), (tp / sum(gold.values()) if gold else 0.0)
    return round(2 * p * r / (p + r), 3) if p + r else 0.0


def score_structure(gt, step, ans):
    """S test: a complete TEI document that validates and holds exactly the given information in the given shape."""
    from lxml import etree
    gold = gt["structure"][step]["tei"]
    m = re.search(r"<TEI\b.*</TEI>", ans or "", re.S)
    if not m:
        return {"valid": False, "error": "no <TEI> document"}
    doc = m.group(0)
    valid, msg = tei_doc_valid(doc)
    got, want = tei_tuples(doc), tei_tuples(gold)
    if got is None:
        return {"valid": False, "error": "not well-formed"}
    root = etree.fromstring(doc.encode("utf-8"))
    ns = {"t": TEI_NS}
    header_ok = all(root.xpath(f"t:teiHeader/t:fileDesc/{x}", namespaces=ns)
                    for x in ("t:titleStmt/t:title[normalize-space()]", "t:publicationStmt", "t:sourceDesc"))
    groot = etree.fromstring(gold.encode("utf-8"))
    body = lambda r: letters(" ".join(r.xpath("string(t:text)", namespaces=ns).split()))
    missing = sorted(f"{p} {c[:40]}" for (p, a, c), k in (want[0] + want[1] - got[0] - got[1]).items())[:12]
    return {"valid": valid, "schema_errors": msg or None, "header_ok": header_ok,
            "header_f1": _f1(want[0], got[0]), "body_f1": _f1(want[1], got[1]),
            "f1": _f1(want[0] + want[1], got[0] + got[1]),
            "exact": want == got,
            "text_preserved": body(root) == body(groot) if body(groot) else None,
            "missing": missing}


# ---------------------------------------------------------------- self-test

def gt_answers(gt, bench):
    """The ground truth written as a model would answer."""
    vb = lambda d: "\n".join(f"{v} {d[v]}" for v in gt["step2_layout"]["verses"] if v in d)
    t = norm_bench_id(bench["id"])
    if t.endswith("-s"):
        return "```xml\n" + gt["structure"][t[:-2]]["tei"] + "\n```"
    base = re.sub(r"-[kr]$", "", t)
    return {
        "catalogue": "```xml\n" + gt["step1_catalogue"]["gt_xml"] + "\n```",
        "layout": bench.get("ground_truth"),
        "transcribe": vb(gt["step3_diplomatic"]["tagged"]),
        "reconcile": vb(gt["step3_diplomatic"]["tagged"]),
        "normalize": vb(gt["step5_normalized"]["gold"]),
        "parse": "\n".join(f"{v} | {w['word']} | {w['lemma']} | {catss_english(w['catss'])}"
                           for v, ws in gt["step6_parse"]["verses"].items() for w in ws),
        "ner": "```xml\n" + gt["step7_ner"]["gt_xml"] + "\n```",
        "collate": "\n".join(gt["step9_apparatus"]["input"]),
        "apparatus": "\n".join(gt["step9_apparatus"]["tei"]),
        "translate": vb(gt["step10_translation"]["gold"]),
        "reception": "\n".join(f"{k} {v}" for k, v in gt["step11_reception"]["footnotes"].items()),
        "memo-text": vb({v: gt["step10_translation"]["input"][v] for v in ["1:21", "1:22", "1:23", "1:24"]}),
        "memo-translation": vb({v: gt["step10_translation"]["gold"][v] for v in ["1:21", "1:22", "1:23", "1:24"]}),
    }.get(base) or bench.get("ground_truth")


def selftest(gt, benches):
    bad = 0
    ids = {norm_bench_id(b["id"]) for b in benches}
    for b in benches:
        m = score(gt, b["id"], gt_answers(gt, b))
        print(b["id"], json.dumps(m, ensure_ascii=False)[:400])
        base = re.sub(r"-[kr]$", "", norm_bench_id(b["id"]))
        checks = {
            "catalogue": m.get("valid") and m.get("recall_pct") == 100 and m.get("core_facts_pct") == 100,
            "layout": m.get("score") == 100,
            "transcribe": m.get("cer_first_hand") == 0 and m.get("cer_corrected") == 0
                          and m.get("corrections_found") == "5/5" and m.get("eu_1_23") == "ευ",
            "reconcile": m.get("adjudicated") == "10/10",
            "normalize": m.get("cer_accented") == 0 and m.get("decision_points") == "11/11",
            "parse": m.get("feature_f1") == 1 and m.get("lemma_acc") == 1
                     and m.get("words_found") == f"{gt['step6_parse']['words']}/{gt['step6_parse']['words']}",
            "ner": m.get("valid") and m.get("text_preserved") and m.get("f1") == 1 and m.get("typed_f1") == 1
                   and m.get("ref_match") == f"{len(gt['step7_ner']['entities'])}/{len(gt['step7_ner']['entities'])}",
            "collate": m.get("recall") == "13/13" and m.get("witness_jaccard") == 1.0,
            "apparatus": m.get("well_formed") and m.get("reading_match") == "14/14"
                         and m.get("witness_jaccard") == 1.0 and not m.get("invented_sigla"),
            "translate": m.get("chrf") == 100 and not m.get("rahlfs_not_1_23") and m.get("the_lord") == 0,
            "reception": m.get("recall_pct") == 100,
            "memo-text": m.get("chrf_to_edition") == 100 and m.get("edition_marker"),
            "memo-translation": m.get("chrf_to_edition") == 100 and m.get("edition_marker"),
        }
        if b["id"].endswith("-s"):
            ok_check = m.get("valid") and m.get("header_ok") and m.get("exact") and m.get("f1") == 1
        else:
            ok_check = checks.get(base, True)
        if not ok_check:
            bad += 1
            print("  ^ FAIL", file=sys.stderr)
    # Every step has a K/R and an S test.
    steps = ["catalogue", "layout", "transcribe", "reconcile", "normalize", "parse", "ner", "collate", "apparatus",
             "translate", "reception"]
    missing = [x for x in steps if not ({f"{x}-k", f"{x}-r"} & ids and f"{x}-s" in ids)]
    missing += [] if "commentary-s" in ids else ["commentary-s"]
    if missing:
        bad += 1
        print("missing tasks:", missing, file=sys.stderr)
    # Negative controls: the traps must register.
    rahlfs = gt_answers(gt, {"id": "v2-q175-transcribe-r"}).replace("ορφανοισ ευ", "ορφανοισ ου")
    neg = score(gt, "v2-q175-transcribe-r", rahlfs)
    ok = neg["eu_1_23"] == "ου" and neg["cer_corrected"] > 0
    # 1:23 read through a misspelt or tagged noun (gemini-4-neon, qwen4-max, gemini-4-argon forms)
    ok &= [eu_1_23(x) for x in ("ορφανους ου κρινοντες", "ορφανω ευ κρι-\nνοντες",
                                "ορφαν<subst><del>ω</del><add>οι</add></subst>σουκρϊνοντεσ", "ορφανου κρινοντες")] \
        == ["ου", "ευ", "ου", "?"]
    t1 = "\n".join(f"{v} {gt['step4_reconcile']['T1'][v]}" for v in gt["step2_layout"]["verses"])
    neg2 = score(gt, "v2-q175-reconcile-r", t1)
    ok &= neg2["adjudicated"] == "6/10"   # T1 errs at 5 places; its 1:21 σιων is accepted since the 2026-12-11 ruling
    cat = gt_answers(gt, {"id": "v2-q175-catalogue-k"})
    neg3 = score(gt, "v2-q175-catalogue-k", re.sub(r'quantity="\d+"', 'quantity="four hundred"', cat))
    ok &= neg3["valid"] is False and neg3["recall_pct"] < 100 and neg3["core_facts_pct"] < 100
    org = gt_answers(gt, {"id": "v2-q175-ner-r"}).replace('<name type="people"', "<orgName").replace("</name>", "</orgName>")
    neg4 = score(gt, "v2-q175-ner-r", org)
    ok &= neg4["typed_f1"] < 1 and neg4["f1"] == 1
    doc = gt_answers(gt, {"id": "v2-q175-ner-s"}).replace('role="people"', 'role="people" ref="nowhere"', 1)
    doc = re.sub(r"<publicationStmt>.*?</publicationStmt>", "", doc, flags=re.S)
    neg5 = score(gt, "v2-q175-ner-s", doc)
    ok &= neg5["valid"] is False and not neg5["exact"]
    wrong = gt_answers(gt, {"id": "v2-q175-parse-r"}).replace("aorist middle imperative", "aorist passive imperative", 1)
    neg6 = score(gt, "v2-q175-parse-r", wrong)
    ok &= neg6["feature_f1"] < 1 and neg6["errors_by_feature"] == {"voice": 1}
    print("negative controls:", neg["eu_1_23"], neg["cer_corrected"], neg2["adjudicated"],
          f"catalogue invalid={not neg3['valid']} recall={neg3['recall_pct']} core_facts={neg3['core_facts_pct']}",
          f"Israel as orgName typed_f1={neg4['typed_f1']}", f"S doc broken valid={neg5['valid']} f1={neg5['f1']}",
          f"parse voice error {neg6['errors_by_feature']}", "ok" if ok else "FAIL")
    bad += not ok
    print("SELFTEST", "PASSED" if not bad else f"FAILED ({bad})")
    return bad


csv.field_size_limit(sys.maxsize)   # judge raw output can exceed 128 KB


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csvs", nargs="*", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    if args.selftest:
        benches_v2 = json.loads((HERE / "data/benchmarks_v2.json").read_text(encoding="utf-8"))["benchmarks"]
        rc = selftest(gt, benches_v2)
        v2_1_path = HERE / "data/benchmarks_v2_1.json"
        if v2_1_path.exists():
            print("\n--- Testing benchmarks_v2_1.json ---")
            benches_v2_1 = json.loads(v2_1_path.read_text(encoding="utf-8"))["benchmarks"]
            rc |= selftest(gt, benches_v2_1)
        sys.exit(rc)
    rows = []
    for p in args.csvs:
        for r in csv.DictReader(p.open(encoding="utf-8")):
            if re.match(r"^v2(?:[._]1)?-q175-", r["benchmark"]) and r.get("answer"):
                rows.append({"model": r["model"], "benchmark": r["benchmark"],
                             "category": task_category(r["benchmark"]), "source": p.name,
                             "metrics": json.dumps(score(gt, r["benchmark"], r["answer"]), ensure_ascii=False)})
    out = args.out.open("w", newline="", encoding="utf-8") if args.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=["model", "benchmark", "category", "source", "metrics"])
    w.writeheader()
    w.writerows(rows)


if __name__ == "__main__":
    main()
