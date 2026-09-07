"""
Build a re-collation worksheet for the Greek Q ground-truth TEI.

Maps each convergent model/ground-truth disagreement back to the specific <w>
element and line number in the TEI file, so an editor can work through the list
against the manuscript image and record a decision per locus.

The worksheet deliberately shows the competing readings without ranking them:
the editor's decision must come from the image, not from the model tally. The
model count is reported only to indicate how the locus was surfaced.

Usage:
    python build_collation_worksheet.py [results.json] [tei.xml] [out.md]
"""

import difflib
import json
import re
import sys

from lxml import etree

from score_greek_q import greek_stream, diplomatic_layer

TEI_NS = "{http://www.tei-c.org/ns/1.0}"
MIN_MODELS = 3
CTX_WORDS = 4


def load_words(tei_path):
    """Return [(line_no, word_index, surface_text)] for every <w> in the body."""
    tree = etree.parse(tei_path)
    body = tree.find(f".//{TEI_NS}body")
    out = []
    for i, w in enumerate(body.iter(f"{TEI_NS}w")):
        surface = "".join(w.itertext())          # flattens <lb/>, <abbr>, <hi>
        surface = re.sub(r"\s+", "", surface)
        if surface:
            out.append((w.sourceline, i, surface))
    return out


def stream_with_provenance(words):
    """Concatenate the comparable stream, recording the source word per char."""
    stream, owner = [], []
    for line_no, idx, surface in words:
        s = greek_stream(surface)
        stream.append(s)
        owner.extend([idx] * len(s))
    return "".join(stream), owner


def main():
    results = sys.argv[1] if len(sys.argv) > 1 else \
        "benchmark_results/greek_q_results_1787071894.json"
    tei = sys.argv[2] if len(sys.argv) > 2 else \
        "transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m.xml"
    out_path = sys.argv[3] if len(sys.argv) > 3 else \
        "resac2026/collation_worksheet_Q11.md"

    words = load_words(tei)
    gt, owner = stream_with_provenance(words)
    by_idx = {idx: (line_no, surface) for line_no, idx, surface in words}

    data = json.load(open(results, encoding="utf-8"))
    per_model = {}
    for e in data:
        res = e["result"]
        hyp = greek_stream(diplomatic_layer(res.get("output") or ""))
        if not hyp or len(hyp) > 2 * len(gt):
            continue
        sm = difflib.SequenceMatcher(None, gt, hyp, autojunk=False)
        per_model[res["model"]] = {
            (i1, i2): hyp[j1:j2]
            for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"
        }

    tally = {}
    for model, variants in per_model.items():
        for span, reading in variants.items():
            tally.setdefault((span, reading), []).append(model)

    loci = sorted(((span, reading, models)
                   for (span, reading), models in tally.items()
                   if len(models) >= MIN_MODELS),
                  key=lambda x: x[0][0])

    rows = []
    for (i1, i2), reading, models in loci:
        # characters at i1..i2 may be an insertion point; look either side
        span_idxs = sorted({owner[k] for k in range(i1, min(i2, len(owner)))}
                           or {owner[min(i1, len(owner) - 1)]})
        first, last = span_idxs[0], span_idxs[-1]
        lo = max(0, first - CTX_WORDS)
        hi = min(len(words) - 1, last + CTX_WORDS)
        before = " ".join(by_idx[i][1] for i in range(lo, first))
        target = " ".join(by_idx[i][1] for i in range(first, last + 1))
        after = " ".join(by_idx[i][1] for i in range(last + 1, hi + 1))
        rows.append({
            "line": by_idx[first][0],
            "words": f"{first}" if first == last else f"{first}–{last}",
            "v1": target,
            "gt_chars": gt[i1:i2] or "∅",
            "model_chars": reading or "∅",
            "n_models": len(models),
            "context": f"…{before} **[{target}]** {after}…",
        })

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# Re-collation worksheet — Codex Marchalianus (Vat. gr. 2125) p. 11\n\n")
        f.write(f"Ground truth: `{tei}` (v1, frozen)  \n")
        f.write(f"Surfaced from: `{results}`, {len(per_model)} models, "
                f"agreement threshold {MIN_MODELS}\n\n")
        f.write("**Procedure.** Decide each locus against "
                "`transcription/Vat.gr.2125_0029_pa_0011_m.jpg` at high "
                "magnification. The model column indicates only how the locus "
                "was surfaced; it is not evidence. Record what the image "
                "supports, including *v1 is correct* where that is the answer, "
                "and note anything illegible rather than guessing.\n\n")
        f.write("**This list is not the whole job.** Convergent disagreement "
                "cannot surface an error the models also made. The full page "
                "still needs a sweep; these are the loci that warrant the "
                "closest look.\n\n")
        f.write("| # | TEI line | `<w>` | v1 reads | models read | n | Decision | Basis / note |\n")
        f.write("|---:|---:|---|---|---|---:|---|---|\n")
        for n, r in enumerate(rows, 1):
            f.write(f"| {n} | {r['line']} | {r['words']} | `{r['gt_chars']}` "
                    f"in {r['v1']} | `{r['model_chars']}` | {r['n_models']} "
                    f"|  |  |\n")
        f.write("\n---\n\n## Context for each locus\n\n")
        for n, r in enumerate(rows, 1):
            f.write(f"**{n}.** (TEI line {r['line']}) v1 `{r['gt_chars']}` / "
                    f"models `{r['model_chars']}`  \n{r['context']}\n\n")
        f.write("\n---\n\n## Full-page sweep\n\n")
        f.write("- [ ] Lines 1–100 checked against image\n")
        f.write("- [ ] Lines 100–200 checked against image\n")
        f.write("- [ ] Lines 200–300 checked against image\n")
        f.write("- [ ] Lines 300–417 checked against image\n")
        f.write("- [ ] Remaining nomina sacra tagged (`<abbr type=\"nomSac\">`)\n")
        f.write("- [ ] `respStmt` and `revisionDesc` added to the TEI header\n")

    print(f"{len(rows)} loci written to {out_path}")


if __name__ == "__main__":
    main()
