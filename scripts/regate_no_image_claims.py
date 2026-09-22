"""Apply phase_bench's no-image-claim gate to already-scored clean-suite runs.

An image-task answer that claims no image was attached is re-labelled
`declined: claims no image attached` and scored 0: the image was sent, so
denying it is a failed task. The judges' own scores stay in their columns as
the record of what they said. Each touched config's quality / n_scored in
resac2026_clean_sweep.json is recomputed. Cost and latency are
unchanged: those calls were made and paid for. Idempotent.
"""
import csv
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EB = ROOT / "editio-bench"
sys.path.insert(0, str(EB))
from editio_bench.phase_bench import NO_IMAGE_STATUS, claims_no_image  # noqa: E402

SWEEP_JSON = EB / "resac2026_clean_sweep.json"
csv.field_size_limit(10**9)


def numeric(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main() -> None:
    image_tasks = {b["id"] for b in json.loads((EB / "data" / "benchmarks.json").read_text())["benchmarks"]
                   if b.get("image_path")}
    sweep = json.loads(SWEEP_JSON.read_text())
    for key, v in sweep.items():
        if not v.get("csv") or v.get("quality") is None:
            continue
        path = Path(v["csv"])
        with path.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            fields, rows = reader.fieldnames, list(reader)
        scores = [s for s in (numeric(r.get("score_consensus")) for r in rows) if s is not None]
        if round(statistics.mean(scores), 2) != v["quality"] or len(scores) != v["n_scored"]:
            sys.exit(f"{key}: CSV does not reproduce the sweep entry; not touching it")

        hits = [r for r in rows if r["benchmark"] in image_tasks
                and r.get("answer_status") in ("ok", NO_IMAGE_STATUS)
                and claims_no_image(r.get("answer", "")) and numeric(r.get("score_consensus")) != 0]
        if not hits:
            continue
        for r in hits:
            print(f"{key}: {r['benchmark']} consensus {r['score_consensus']} -> 0 ({NO_IMAGE_STATUS})")
            r["answer_status"] = NO_IMAGE_STATUS
            r["score_consensus"] = "0.0"
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        scores = [s for s in (numeric(r.get("score_consensus")) for r in rows) if s is not None]
        old = v["quality"]
        v["quality"] = round(statistics.mean(scores), 2)
        v["n_scored"] = len(scores)
        print(f"{key}: quality {old} -> {v['quality']} ({v['n_scored']}/{v['n_tasks']} scored)")
    SWEEP_JSON.write_text(json.dumps(sweep, indent=2))


if __name__ == "__main__":
    main()
