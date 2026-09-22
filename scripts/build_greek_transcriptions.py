"""Side-by-side Greek transcriptions of Marchalianus p. 11 for every sweep config.

Each entry shows the majuscule text scripts/score_visual_cer.py actually scored
(notes, parenthetical comments and the minuscule normalized edition removed),
sorted by CER. Run score_visual_cer.py first.

Usage: python3 scripts/build_greek_transcriptions.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_visual_cer as v  # noqa: E402

TASK = "trans-greek-marchalianus-p11"
OUT = v.ROOT / "resac2026" / "greek_transcriptions_all_models.md"


def shown(answer):
    t = v.TASKS[TASK]["hyp"](answer)
    return "\n".join(re.sub(r"\s+", " ", ln).strip() for ln in t.splitlines()
                     if len(v.gq.GREEK_RE.findall(ln)) >= 3)


def main():
    gt = v.load_ground_truth()[TASK]
    cer = {r["config"]: r for r in csv.DictReader(v.OUT_CSV.open()) if r["task"] == TASK}
    sweep = json.loads(v.SWEEP_JSON.read_text())
    out = []
    for key, m in sweep.items():
        path = v.resolve(m.get("csv", ""))
        if path is None:
            continue
        for r in csv.DictReader(path.open(encoding="utf-8", newline="")):
            if r["benchmark"] == TASK:
                c = cer.get(key, {})
                text = shown(r["answer"]) if r["answer_status"] == "ok" else ""
                out.append((float(c["cer"]) if c.get("cer") else 9, key, c, r, text))
    out.sort(key=lambda x: (x[0], x[1]))

    L = ["# Greek transcriptions: Codex Marchalianus p. 11, lines 1–4", "",
         f"Task `{TASK}`. Each entry shows the capital-letter Greek text the CER scorer "
         "read from the model's answer (notes, parenthetical comments and the lowercase "
         "normalized edition removed; Coptic look-alike letters folded to Greek). Many "
         "models transcribe beyond the 4-line crop; CER is taken on the best-matching "
         "stretch. Sorted by CER, lower is better.", "",
         "## Ground truth", "", "```", *gt, "```", "",
         "| # | Config | CER | Judge | Note |", "|---|---|---|---|---|"]
    for i, (_, k, c, r, _t) in enumerate(out, 1):
        note = "declined" if c.get("declined") == "True" else (
            "" if r["answer_status"] == "ok" else r["answer_status"][:50])
        L.append(f"| {i} | {k} | {c.get('cer') or '—'} | {r['score_consensus']} | {note} |")
    L.append("")
    for i, (_, k, c, r, text) in enumerate(out, 1):
        st = "" if r["answer_status"] == "ok" else f" · {r['answer_status'][:70]}"
        L += [f"## {i}. {k}", "", f"CER {c.get('cer') or '—'} · judge {r['score_consensus']}{st}",
              "", "```", text or "(no Greek text)", "```", ""]
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"Wrote {OUT} ({len(out)} configs)")


if __name__ == "__main__":
    main()
