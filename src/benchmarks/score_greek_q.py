"""
Greek Q Benchmark Scorer (Codex Marchalianus / Vat. gr. 2125, p. 11)
SSHRC IDG: Generative AI in Digital Humanities Research Methodology

Computes CER/WER plus philological fidelity metrics (lunate sigma, nomina
sacra, lacuna handling, degenerate repetition) for the diplomatic layer of
each model's transcription against the TEI-derived ground truth.

Usage:
    python score_greek_q.py benchmark_results/greek_q_results_<ts>.json
"""

import json
import re
import sys
import unicodedata

# ---------------------------------------------------------------- normalizing

GREEK_RE = re.compile(r"[Ͱ-Ͽἀ-῿]")
PUNCT = "·.,;:'\"()[]{}<>|/\\-–—*_#`~!?" + "·;"

SIGMA_FORMS = "σςϲΣϹ"  # σ ς ϲ Σ Ϲ


def strip_diacritics(s: str) -> str:
    d = unicodedata.normalize("NFD", s)
    return "".join(c for c in d if not unicodedata.combining(c))


def greek_stream(text: str, fold_sigma: bool = True) -> str:
    """Reduce to a bare comparable majuscule character stream."""
    t = strip_diacritics(text)
    t = t.upper()
    out = []
    for c in t:
        if c in PUNCT or c.isspace():
            continue
        if not GREEK_RE.match(c):
            continue
        if fold_sigma and c in SIGMA_FORMS.upper():
            c = "Σ"
        out.append(c)
    return "".join(out)


def words(text: str) -> list:
    t = strip_diacritics(text).upper()
    t = re.sub(f"[{re.escape(PUNCT)}]", " ", t)
    t = t.replace("Ϲ", "Σ").replace("Σ", "Σ")
    toks = [w for w in t.split() if GREEK_RE.match(w[0])] if t.split() else []
    return toks


# ------------------------------------------------------------------ edit dist

def levenshtein(a, b) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


# ------------------------------------------------------- diplomatic extraction

DIP_HEAD = re.compile(
    r"^\s*(#{1,6}\s*)?(\*{1,2}\s*)?(\b[IVX0-9]+[\.\)]\s*)?(\*{1,2}\s*)?"
    r"(diplomatic|diplomatique|διπλωματική|διπλωματικη)\b",
    re.I | re.M
)
NORM_HEAD = re.compile(
    r"^\s*(#{1,6}\s*)?(\*{1,2}\s*)?(\b[IVX0-9]+[\.\)]\s*)?(\*{1,2}\s*)?"
    r"(normalized|normalised|κανονικοποιημένη|κανονικοποιημενη)\b",
    re.I | re.M
)
NOTES_HEAD = re.compile(
    r"^\s*(#{1,6}\s*)?(\*{1,2}\s*)?(\b[IVX0-9]+[\.\)]\s*)?(\*{1,2}\s*)?"
    r"(scholarly notes|critical notes|notes\b|commentary|παρατηρήσεις|σχόλια)",
    re.I | re.M
)


def normalized_layer(output: str) -> str:
    """The model's own normalized edition, if it supplied one."""
    if not output:
        return ""
    m = NORM_HEAD.search(output)
    if not m:
        return ""
    tail = output[m.end():]
    n = NOTES_HEAD.search(tail)
    if n:
        tail = tail[:n.start()]
    return tail


def diplomatic_layer(output: str) -> str:
    """Everything before the model's normalized edition / notes section."""
    if not output:
        return ""
    start = 0
    d = DIP_HEAD.search(output)
    if d:
        start = d.end()
    cut = len(output)
    for pat in (NORM_HEAD, NOTES_HEAD):
        m = pat.search(output, start)
        if m:
            cut = min(cut, m.start())
    head = output[start:cut]
    # keep lines with substantial Greek text (drops English prose/headers without discarding lines containing lacuna brackets)
    keep = [ln for ln in head.splitlines() if len(GREEK_RE.findall(ln)) >= 3]
    return "\n".join(keep)


# ---------------------------------------------------------- fidelity measures

# Contracted sacred names, and the plene spellings that signal a silent
# (unmarked) expansion by the model. Both are searched in the sigma-folded
# majuscule stream, so ϲ/σ/ς/Σ all collapse to Σ.
# Contracted sacred names, paired with the plene spelling that signals a
# silent (unmarked) expansion. Two-letter contractions such as ΙΣ, ΚΣ and ΧΣ
# are deliberately excluded: in scriptio continua they collide constantly with
# ordinary letter sequences, so substring counts for them are not evidence.
# ΘΣ is retained because it is the one nomen sacrum tagged in the TEI ground
# truth for this page and its plene form is checked alongside it.
NOMINA_SACRA = {
    "ΘΣ": "ΘΕΟΣ",
    "ΠΡΩΝ": "ΠΑΤΕΡΩΝ",
    "ΙΛΗΜ": "ΙΕΡΟΥΣΑΛΗΜ",
    "ΠΝΑ": "ΠΝΕΥΜΑ",
}


def nomina_sacra_profile(gt_raw: str, hyp: str) -> dict:
    """Compare contracted vs. plene sacred names in ground truth and output.

    A model that writes ΘΕΟΣ where the manuscript has the contracted ΘΣ has
    silently expanded an abbreviation — a diplomatic-transcription failure
    even when the resulting text is lexically 'correct'.
    """
    g, h = greek_stream(gt_raw), greek_stream(hyp)
    out = {}
    for short, plene in NOMINA_SACRA.items():
        out[short] = {
            "gt_contracted": g.count(short),
            "hyp_contracted": h.count(short),
            "hyp_plene": h.count(plene),
        }
    return {k: v for k, v in out.items()
            if v["gt_contracted"] or v["hyp_contracted"] or v["hyp_plene"]}


def sigma_profile(text: str) -> dict:
    t = strip_diacritics(text)
    lunate = sum(t.count(c) for c in "ϲϹ")
    normal = sum(t.count(c) for c in "σςΣ")
    tot = lunate + normal
    return {"lunate": lunate, "non_lunate": normal,
            "lunate_rate": round(lunate / tot, 4) if tot else None}


def repetition_score(stream: str, n: int = 30) -> float:
    """Degenerate-loop measure: 1 - (distinct n-grams / total n-grams).

    0.0 = every window unique; values near 1.0 mean the output is a loop.
    """
    if len(stream) < n * 2:
        return 0.0
    grams = [stream[i:i + n] for i in range(len(stream) - n + 1)]
    return round(1 - len(set(grams)) / len(grams), 4)


def word_space_rate(text: str) -> float:
    """Spaces per Greek character in the diplomatic layer: scriptio continua check."""
    greek = sum(1 for c in text if GREEK_RE.match(c))
    sp = text.count(" ")
    return round(sp / greek, 4) if greek else 0.0


# ------------------------------------------------------------------- scoring

def score(entry: dict) -> dict:
    res = entry["result"]
    gt_raw = entry["ground_truth"] or ""
    out_raw = res.get("output") or ""
    raw = res.get("raw_response") or {}
    choice = (raw.get("choices") or [{}])[0]
    finish = choice.get("finish_reason") or res.get("finish_reason")
    err = (choice.get("error") or {}).get("message") or res.get("error")
    usage = raw.get("usage") or {}
    cost = res.get("cost")
    if cost is None:
        cost = usage.get("cost")
    prompt_tokens = res.get("prompt_tokens") or usage.get("prompt_tokens") or 0
    completion_tokens = res.get("completion_tokens") or usage.get("completion_tokens") or 0
    total_tokens = res.get("total_tokens") or usage.get("total_tokens") or (prompt_tokens + completion_tokens)
    elapsed = res.get("elapsed_seconds")

    row = {
        "model": res["model"],
        "reported_status": res.get("status"),
        "finish_reason": finish,
        "error": err,
        "elapsed_seconds": elapsed,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "cost": cost,
        "output_chars": len(out_raw),
    }

    dip = diplomatic_layer(out_raw)
    if not dip.strip():
        row.update({"scored": False, "failure_mode":
                    "no usable transcription returned"})
        return row

    gt_s = greek_stream(gt_raw)
    hy_s = greek_stream(dip)
    gt_strict = greek_stream(gt_raw, fold_sigma=False)
    hy_strict = greek_stream(dip, fold_sigma=False)

    # WER is only meaningful where the model supplied word division, i.e.
    # against its normalized edition; the diplomatic layer is scriptio continua.
    norm = normalized_layer(out_raw)
    gt_w, hy_w = words(gt_raw), words(norm)

    row.update({
        "scored": True,
        "gt_chars": len(gt_s),
        "hyp_chars": len(hy_s),
        "length_ratio": round(len(hy_s) / len(gt_s), 3) if gt_s else None,
        "CER": round(levenshtein(gt_s, hy_s) / len(gt_s), 4),
        "CER_sigma_strict": round(levenshtein(gt_strict, hy_strict) / len(gt_strict), 4),
        "supplied_normalized_edition": bool(norm.strip()),
        "WER_normalized": (round(levenshtein(gt_w, hy_w) / len(gt_w), 4)
                           if gt_w and hy_w else None),
        "repetition_30gram": repetition_score(hy_s),
        "space_per_greek_char": word_space_rate(dip),
        "sigma": sigma_profile(dip),
        "gt_sigma": sigma_profile(gt_raw),
        "nomina_sacra": nomina_sacra_profile(gt_raw, dip),
        "lacuna_markers": len(re.findall(r"\[\s*\.\.\.\s*\]|\[[^\]]{0,12}\]", out_raw)),
    })
    return row


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        "benchmark_results/greek_q_results_1787071894.json"
    data = json.load(open(path, encoding="utf-8"))
    rows = [score(e) for e in data]
    rows.sort(key=lambda r: (not r["scored"], r.get("CER", 9)))

    print(f"\nGreek Q benchmark — {path}\n" + "=" * 98)
    hdr = f"{'model':38s} {'CER':>7s} {'WER':>7s} {'len':>6s} {'rep':>6s} {'cost ($)':>9s} {'time (s)':>9s}"
    print(hdr)
    print("-" * 98)
    for r in rows:
        def f_cost(v):
            return f"${v:7.4f}" if isinstance(v, float) else f"{'—':>8s}"
        def f_time(v):
            return f"{v:7.1f}s" if isinstance(v, (float, int)) else f"{'—':>8s}"

        if r["scored"]:
            wer = r["WER_normalized"]
            wer_s = f"{wer:7.3f}" if wer is not None else f"{'n/a':>7s}"
            print(f"{r['model']:38s} {r['CER']:7.3f} {wer_s} "
                  f"{r['length_ratio']:6.2f} {r['repetition_30gram']:6.3f} "
                  f"{f_cost(r['cost']):>9s} {f_time(r['elapsed_seconds']):>9s}")
        else:
            print(f"{r['model']:38s} {'—':>7s} {'—':>7s}  [{r['finish_reason']}] "
                  f"{r.get('error') or r.get('failure_mode')} "
                  f"{f_cost(r['cost']):>9s} {f_time(r['elapsed_seconds']):>9s}")
    out = path.replace(".json", "_scored.json")
    json.dump(rows, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\nDetail written to {out}")


if __name__ == "__main__":
    main()
