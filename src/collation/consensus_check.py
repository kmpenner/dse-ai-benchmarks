"""
Convergent-disagreement analysis for the Aramaic and Latin benchmarks.

Finds places where several models agree with each other but depart from the
human ground truth. Such loci are candidate errors in the *human*
transcription, not in the models: they are the points a human-in-the-loop
editor should re-examine against the image. The Greek page has its own copy
of this (consensus_check_greek_q.py); this one is corpus-general and reports
per unit, since the Aramaic ground truth is split across fourteen of them.

Note the asymmetry with the Aramaic corpus: the ground truth carries the
editor's restorations inside [ ], and every model was told not to restore.
Convergent 'omissions' inside a restored span are therefore the models doing
what they were asked, not evidence against the transcription; they are
filtered out here so the surviving loci are about the extant letters.

Usage:
    python consensus_check.py benchmark_results/<file>.json --profile hebrew
"""

import argparse
import difflib
import json
from collections import defaultdict

from score_transcription import (PROFILES, diplomatic_layer, extant_only,
                                 unwrap_rubrics)

CONTEXT = 14


def aligned_variants(gt, hyp):
    sm = difflib.SequenceMatcher(None, gt, hyp, autojunk=False)
    return {(i1, i2): hyp[j1:j2]
            for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--profile", choices=sorted(PROFILES), required=True)
    ap.add_argument("--min_models", type=int, default=3)
    ap.add_argument("--extant_only", action="store_true",
                    help="score against the letters on the object, dropping "
                         "editorial restorations (recommended for 4Q530)")
    args = ap.parse_args()

    prof = PROFILES[args.profile]
    stream, kw = prof["stream"], prof["loose_kw"]
    data = json.load(open(args.results, encoding="utf-8"))

    by_unit = defaultdict(list)
    for e in data:
        by_unit[e.get("page_id")].append(e)

    total_at_stake = total_gt = 0
    for page_id, entries in sorted(by_unit.items()):
        gt_raw = entries[0]["ground_truth"] or ""
        if args.extant_only:
            gt_raw = extant_only(gt_raw)
        gt = stream(gt_raw, **kw)
        if len(gt) < 20:
            continue

        per_model = {}
        for e in entries:
            res = e["result"]
            hyp = stream(unwrap_rubrics(diplomatic_layer(
                res.get("output") or "", prof["script_re"])), **kw)
            if not hyp or len(hyp) > 2 * len(gt):   # no answer, or a loop
                continue
            per_model[res["model"]] = aligned_variants(gt, hyp)
        if len(per_model) < args.min_models:
            continue

        tally = defaultdict(list)
        for model, variants in per_model.items():
            for span, reading in variants.items():
                tally[(span, reading)].append(model)
        loci = sorted(((s, r, m) for (s, r), m in tally.items()
                       if len(m) >= args.min_models), key=lambda x: x[0][0])
        if not loci:
            continue

        print(f"\n{page_id}  ({len(per_model)} models scored, "
              f"{len(gt)} chars)\n" + "=" * 78)
        at_stake = 0
        for (i1, i2), reading, models in loci:
            before = gt[max(0, i1 - CONTEXT):i1]
            after = gt[i2:i2 + CONTEXT]
            at_stake += max(i2 - i1, len(reading))
            print(f"  gt …{before}[{gt[i1:i2] or '∅'}]{after}…")
            print(f"  ms …{before}[{reading or '∅'}]{after}…   "
                  f"({len(models)}/{len(per_model)} models)\n")
        print(f"  {at_stake} of {len(gt)} chars implicated "
              f"({at_stake / len(gt):.1%})")
        total_at_stake += at_stake
        total_gt += len(gt)

    if total_gt:
        print(f"\nOverall: {total_at_stake} of {total_gt} ground-truth "
              f"characters implicated ({total_at_stake / total_gt:.1%}).")
    print("These loci require re-collation against the image before any CER "
          "figure is treated as a model error rate.")


if __name__ == "__main__":
    main()
