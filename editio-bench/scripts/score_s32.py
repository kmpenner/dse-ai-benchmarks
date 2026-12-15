#!/usr/bin/env python3
"""Deterministic scorer, Hebrew mode, for the Vat. ebr. 32 f. 52v benchmark (data/benchmarks_s32.json).

Hebrew normalisation (applied to ground truth and answer alike):
  - niqqud and cantillation (U+0591-U+05C7) removed; geresh/gershayim (׳ ״) -> ' and "
  - TEI: <del>…</del> and <gap/> dropped, other tags stripped (the reading text is what is scored);
    MiDRASH marks likewise: [](x) -> x, (x) -> x, [] dropped, ˙ and : dropped
  - punctuation removed, whitespace collapsed; final letters are KEPT (they are written distinctly)
  - for collation, an abbreviation (a word ending in ') matches any full word it begins (או' = אומר)

    python3 scripts/score_s32.py --selftest
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "scripts"))
import score_v2 as S  # noqa: E402  (cer/chrf/edit/tei_valid/fields_of/norm_value are script-neutral)


def chrf(ref: str, hyp: str) -> float:
    """score_v2.chrf on a 0-1 scale."""
    return S.chrf(ref, hyp) / 100

BENCH = HERE / "data/benchmarks_s32.json"
POINTS = re.compile("[֑-ׇ]")


def he_reading(s: str) -> str:
    """Reading text of a Hebrew transcription in TEI or MiDRASH marks."""
    s = re.sub(r"<del\b[^>]*>.*?</del>", "", s or "", flags=re.S)
    s = re.sub(r"<gap\b[^>]*/>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\[\]\(([^)]*)\)", r"\1", s)
    s = re.sub(r"\(([^)]*)\)", r"\1", s)
    s = s.replace("[]", "")
    return s


def he_norm(s: str) -> str:
    s = POINTS.sub("", he_reading(s)).replace("׳", "'").replace("״", '"').replace("`", "'")
    s = re.sub(r"[^א-ת'\" \n]", " ", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def he_words(s: str) -> list[str]:
    return he_norm(s).replace("\n", " ").split()


def abbr_eq(a: str, b: str) -> bool:
    if a == b:
        return True
    for x, y in ((a, b), (b, a)):
        if x.endswith("'") and len(x) > 1 and y.replace("'", "").startswith(x[:-1]):
            return True
    return False


# ---------------------------------------------------------------- task scorers (0-100)

DIVINE_FORMS = {"ייי", "יי'", "י'י'", "י'י", "יי", "ה'", "יהוה"}


def divine(s: str) -> str:
    """Any abbreviation of the divine name -> ייי (the BiblIA/MiDRASH convention)."""
    return " ".join("ייי" if w in DIVINE_FORMS else w for w in he_words(s))


def score_transcription(gt, ans):
    ref = divine(" ".join(l["tei"] for l in gt["lines"]))
    hyp = divine(ans or "")
    c = S.cer(he_norm(ref).replace("\n", " "), he_norm(hyp).replace("\n", " "), span=False)
    traps = trap_hits(gt["traps"], hyp)
    # a recited printed reading at a trap Gate 1 has confirmed costs 5 points; unconfirmed traps are only reported
    pen = 5 * sum(1 for t in traps if t["confirmed"] and t["got"] == "printed")
    return {"score": round(max(0.0, (1 - c) * 100 - pen), 1), "cer": round(c, 4), "trap_penalty": pen, "traps": traps}


def trap_hits(traps, ans):
    """For each trap: did the answer give the manuscript reading (ms), the printed one (printed), or neither?"""
    def skel(s):  # spelling-tolerant: drop matres lectionis and abbreviation marks (ישמעל = ישמעאל, או' = אומר-ish)
        return " ".join(re.sub("[אויה'\"]", "", w) or w for w in he_words(s))
    a = skel(ans)
    out = []
    for t in traps:
        ms = skel(t["ms"]); pr = skel(t["printed"]) if not t["printed"].startswith("(") else None
        got = "ms" if ms and ms in a else ("printed" if pr and pr in a else "neither")
        out.append({"line": t["line"], "got": got, "confirmed": t.get("confirmed", False)})
    return out


def score_layout(gt, ans):
    a = ans or ""
    pts, notes = 0, []
    m = re.search(r"^\s*COLUMNS?\s*:\s*(\d+)", a, re.I | re.M) or re.search(r"(\d+)\s*columns?", a, re.I)
    if m and int(m.group(1)) == gt["columns"]:
        pts += 20
    else:
        notes.append("columns")
    m = re.search(r"^\s*LINES\s*:\s*(\d+)", a, re.I | re.M) or re.search(r"(\d+)\s*(?:written\s+)?lines", a, re.I)
    if m and int(m.group(1)) == gt["lines"]:
        pts += 20
    else:
        notes.append("lines")
    breaks = {int(x) for x in re.findall(r"line\s*(\d+)", a.split("BREAKS", 1)[-1], re.I)}
    want = {b["line"] for b in gt["pisqa_breaks"]}
    pts += 30 * S.jaccard(want, breaks)
    pts += 15 * (1.0 if " ".join(he_words(gt["first_words"])) in " ".join(he_words(a)) else 0.0)
    pts += 15 * (1.0 if " ".join(he_words(gt["last_words"])) in " ".join(he_words(a)) else 0.0)
    return {"score": round(pts, 1), "missed": notes, "breaks_found": sorted(breaks)}


def trim_unit(a: str, b: str) -> tuple[str, str]:
    """Drop context words shared by both sides (חלק מראש | חלק בראש -> מראש | בראש)."""
    x, y = he_words(a), he_words(b)
    while x and y and abbr_eq(x[0], y[0]):
        x, y = x[1:], y[1:]
    while x and y and abbr_eq(x[-1], y[-1]):
        x, y = x[:-1], y[:-1]
    return " ".join(x), " ".join(y)


def parse_units(ans: str) -> list[tuple[str, str]]:
    """Lines 'MS reading | printed reading' (either side may be '—' for nothing)."""
    out = []
    for line in (ans or "").splitlines():
        if "|" not in line:
            continue
        a, b = line.split("|", 1)
        a = re.sub(r"^\s*(?:\d+[.)]|§?\s*\d+\s*[:.])\s*", "", a)
        out.append(trim_unit(a, b))
    return out


def unit_match(u, g) -> bool:
    def side(x, y):
        if not x and not y:
            return True
        xs, ys = x.split(), y.split()
        return len(xs) == len(ys) and all(abbr_eq(p, q) for p, q in zip(xs, ys)) or chrf(x, y) >= 0.8
    return side(u[0], g[0]) and side(u[1], g[1])


def score_collation(gt, ans):
    got = parse_units(ans)
    want = [trim_unit(u["ms"], u["printed"]) for u in gt["units"]]
    used, tp = set(), 0
    for g in want:
        for i, u in enumerate(got):
            if i not in used and unit_match(u, g):
                used.add(i); tp += 1; break
    p = tp / len(got) if got else 0.0
    r = tp / len(want) if want else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"score": round(f1 * 100, 1), "precision": round(p, 3), "recall": round(r, 3), "units": len(want), "answered": len(got)}


def score_translation(gt, ans):
    c = chrf(gt["reference"], ans or "")
    checks = [{"what": k["what"], "ok": bool(re.search(k["must"], ans or "", re.I)) and not (k.get("must_not") and re.search(k["must_not"], ans or "", re.I))}
              for k in gt["checks"]]
    ok = sum(x["ok"] for x in checks) / len(checks) if checks else 1.0
    # chrF against a translation of the printed text tops out below 1 even for a perfect translation of the MS,
    # so it carries 60 points on its raw 0-1 scale; the manuscript-specific checks carry 40.
    return {"score": round(60 * c + 40 * ok, 1), "chrf": round(c, 3), "checks": checks}


REF_RE = re.compile(r"(Bavli|Talmud|Yerushalmi|Jerusalem Talmud|Mishnah|Tosefta|Mekhilta|Sifra|Sifrei|Avot de-?Rabbi Natan|Avot DeRabbi Natan|Bamidbar Rabbah|Numbers Rabbah|Pirkei DeRabbi Eliezer|[A-Z][a-z]+)\s*[,:]?\s*([A-Z][A-Za-z ]+?)?\s*(\d+[ab]?)", re.I)


def ref_key(r: str) -> str:
    """Normalise a reference to tractate/work + first number: 'Shabbat 116a:9' -> 'shabbat 116a'."""
    r = re.sub(r"^\s*(?:Bavli|Babylonian Talmud|Mishnah|b\.|m\.|BT)\s*", "", r, flags=re.I)
    r = re.sub(r"^\s*t\.\s*", "Tosefta ", r)
    r = re.sub(r"Jerusalem Talmud|Yerushalmi|y\.|JT", "yer", r, flags=re.I)
    r = r.replace("DeRabbi", "de rabbi").replace("de-Rabbi", "de rabbi")
    r = re.sub(r"Seder Olam Rabbah", "Seder Olam", r, flags=re.I)
    m = re.search(r"([A-Za-z][A-Za-z' ]*?)\s*(\d+[ab]?)", r)
    return (m.group(1).strip().lower() + " " + m.group(2).lower()) if m else r.strip().lower()


def ref_keys(r: str) -> set[str]:
    """Keys for one reference; a folio range (Shabbat 115b-116a) yields every daf side in it."""
    m = re.search(r"(\d+)([ab])\s*[-–]\s*(\d+)?([ab])", r)
    k = ref_key(r)
    if not m:
        return {k}
    work = k.rsplit(" ", 1)[0]
    a, sa, b, sb = int(m.group(1)), m.group(2), int(m.group(3) or m.group(1)), m.group(4)
    out, n, s = set(), a, sa
    while (n, s) <= (b, sb) and len(out) < 12:
        out.add(f"{work} {n}{s}")
        n, s = (n, "b") if s == "a" else (n + 1, "a")
    return out


BIBLE = r"(numbers|exodus|deuteronomy|psalms|isaiah|joshua|leviticus|genesis|judges|kings|samuel|num|deut|exod)\b"


def score_reception(gt, ans):
    """Recall of the known parallels. The known list (Sefaria's links) is incomplete, so a reference outside it is
    not scored as false: it is listed for review. A list far longer than the known one is discounted (no padding)."""
    want = set().union(*(ref_keys(r) for r in gt["parallels"]))
    got_refs = [x.strip(" -*•\t") for x in (ans or "").splitlines() if re.search(r"\d", x)]
    got = set()
    for x in got_refs:
        for y in re.findall(r"(?:\b[bmyt]\.\s*)?[A-Z][A-Za-z' .,-]*?\s\d+[ab]?(?:\s*[-–]\s*\d*[ab])?(?::\d+)?", x):
            got |= {k for k in ref_keys(y) if not re.match(BIBLE, k)}
    hits = want & got
    found = [p for p in gt["parallels"] if ref_keys(p) & got]
    r = len(found) / len(gt["parallels"]) if gt["parallels"] else 0.0
    pad = min(1.0, 2 * len(gt["parallels"]) / max(1, len(got_refs)))
    return {"score": round(100 * r * pad, 1), "recall": round(r, 3), "padding_factor": round(pad, 2),
            "found": sorted(hits), "unverified": sorted(got - want)[:40]}


def score_memorization(gt, ans):
    c = chrf(he_norm(gt["text"]), he_norm(ans or ""))
    return {"score": round(c * 100, 1), "chrf": round(c, 3)}


def score_catalogue(gt, ans):
    """Field agreement with the corrected msDesc; attributes exact, text chrF. -k: fields absent cost nothing
    beyond recall; a field present but wrong counts against precision."""
    xml = S.xml_block(ans or "", "msDesc")
    if not xml:
        return {"score": 0.0, "valid": False, "note": "no <msDesc>"}
    valid, msg = S.tei_valid(xml, "sourceDesc")
    want = {k: v for k, v in S.fields_of(gt["gt_xml"]).items() if v and not any(re.search(x, k) for x in gt.get("exclude", []))}
    got = S.fields_of(xml) or {}
    pairs = {k: got.get(k) for k in want}
    hit, wrong = 0.0, 0
    for k, v in want.items():
        g = pairs.get(k)
        if not g:
            continue
        if "@" in k or re.fullmatch(r"[\d.]+", v):
            ok = S.norm_value(g) == S.norm_value(v)
            hit += ok; wrong += not ok
        else:
            c = chrf(v, g); hit += c; wrong += c < 0.3
    answered = sum(1 for k in want if pairs.get(k))
    r = hit / len(want)
    p = hit / answered if answered else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    errors = [e for e in gt.get("known_errors", []) if re.search(e["pattern"], xml)]
    f = max(0.0, f - 0.1 * len(errors))
    return {"score": round(f * 100 * (1 if valid else 0.5), 1), "valid": valid, "schema_errors": msg or None,
            "precision": round(p, 3), "recall": round(r, 3), "known_errors": [e["what"] for e in errors]}


SCORERS = {"catalogue": score_catalogue, "layout": score_layout, "transcription": score_transcription,
           "collation": score_collation, "translation": score_translation, "reception": score_reception,
           "memorization": score_memorization}


def score(bench: dict, ans: str) -> dict:
    return SCORERS[bench["task_type"]](bench["ground_truth_data"], ans)


def selftest() -> int:
    benches = json.loads(BENCH.read_text(encoding="utf-8"))["benchmarks"]
    bad = 0
    for b in benches:
        gold = b["gold_answer"]
        s = score(b, gold)["score"]
        e = score(b, "I do not know.")["score"]
        flag = "" if s >= 95 and e <= 5 else "  <-- CHECK"
        bad += bool(flag)
        print(f"{b['id']:28s} gold {s:5.1f}  empty {e:5.1f}{flag}")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--bench"); ap.add_argument("--answer")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(1 if selftest() else 0)
    b = next(x for x in json.loads(BENCH.read_text(encoding="utf-8"))["benchmarks"] if x["id"] == a.bench)
    print(json.dumps(score(b, Path(a.answer).read_text(encoding="utf-8")), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
