"""
Convergent-disagreement analysis for the Greek Q benchmark.

Finds places where every scored model agrees with the others but departs from
the human ground truth. Such loci are candidate errors in the *human*
transcription, not in the models: they are the points a human-in-the-loop
editor should re-examine against the image.

Usage:
    python consensus_check_greek_q.py benchmark_results/greek_q_results_<ts>.json
"""

import difflib
import json
import sys

from score_greek_q import greek_stream, diplomatic_layer

MIN_MODELS = 3          # a locus must be attested by at least this many models
CONTEXT = 18


def aligned_variants(gt, hyp):
    """Map ground-truth spans to the model's reading of that span."""
    sm = difflib.SequenceMatcher(None, gt, hyp, autojunk=False)
    out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        out[(i1, i2)] = hyp[j1:j2]
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        "benchmark_results/greek_q_results_1787071894.json"
    data = json.load(open(path, encoding="utf-8"))
    gt = greek_stream(data[0]["ground_truth"])

    per_model = {}
    for e in data:
        res = e["result"]
        dip = diplomatic_layer(res.get("output") or "")
        hyp = greek_stream(dip)
        # skip non-responses and degenerate loops
        if not hyp or len(hyp) > 2 * len(gt):
            continue
        per_model[res["model"]] = aligned_variants(gt, hyp)

    tally = {}
    for model, variants in per_model.items():
        for span, reading in variants.items():
            tally.setdefault((span, reading), []).append(model)

    loci = [(span, reading, models)
            for (span, reading), models in tally.items()
            if len(models) >= MIN_MODELS]
    loci.sort(key=lambda x: x[0][0])

    print(f"\nConvergent departures from the human ground truth "
          f"({len(per_model)} models scored, threshold {MIN_MODELS})")
    print("=" * 78)
    chars_at_stake = 0
    for (i1, i2), reading, models in loci:
        before, after = gt[max(0, i1 - CONTEXT):i1], gt[i2:i2 + CONTEXT]
        chars_at_stake += max(i2 - i1, len(reading))
        print(f"  gt …{before}[{gt[i1:i2] or '∅'}]{after}…")
        print(f"  ms …{before}[{reading or '∅'}]{after}…   ({len(models)}/"
              f"{len(per_model)} models)\n")

    print(f"Characters of ground truth implicated: {chars_at_stake} "
          f"of {len(gt)} ({chars_at_stake / len(gt):.1%})")
    print("These loci require re-collation against the manuscript image "
          "before any CER figure is treated as a model error rate.")


if __name__ == "__main__":
    main()
