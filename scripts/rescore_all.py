"""Single rescore command: recompute CER from the ground truth ON FILE.

Paleo Bench lesson (2026-12-15): the old scorers took the ground-truth copy
embedded in each results file, so three versions of the Latin GT stayed in
circulation at once. This command ignores the embedded copy, loads the
current ground truth from its file of record, and rescores the saved model
answers — no model calls, no judge calls.

    python3 scripts/rescore_all.py --corpus latin benchmark_results/<run>.json
    python3 scripts/rescore_all.py --corpus greek benchmark_results/<run>.json --gt <file>
    python3 scripts/rescore_all.py --corpus aramaic benchmark_results/<run>.json --dry-run

Defaults (GT on file per corpus):
    greek    transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m_correct.xml
             (diplomatic div text; fingerprint 1287 chars = State C as
             adopted — _reference.xml's diplomatic div fingerprints 1280
             and is NOT the adopted state, so never substitute it silently)
    latin    transcription/data/latin_isidore_transcriptions.json
             (diplomatic_ground_truth by page_id; corrected 2026-12-15)
    aramaic  aramaic_4q530_transcriptions.json (repo root)

--gt accepts .json (list of {page_id, diplomatic_ground_truth} or dict
page_id->text), TEI .xml (diplomatic div, else body text), or plain .txt.
Output defaults to <results>_rescored.json — it never overwrites the
existing *_scored.json files in place. Each scored row records
rescore_gt_source / rescore_gt_chars / embedded_gt_chars (stream-length
fingerprints of the on-file and embedded GTs).
"""
import argparse
import json
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import score_greek_q as gq          # noqa: E402
import score_transcription as st    # noqa: E402

TEI_NS = {"t": "http://www.tei-c.org/ns/1.0"}
DEFAULT_GT = {
    "greek": ROOT / "transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m_correct.xml",
    "latin": ROOT / "transcription/data/latin_isidore_transcriptions.json",
    "aramaic": ROOT / "aramaic_4q530_transcriptions.json",
}


def fingerprint(text, corpus):
    """Comparable-stream length of a GT text — the GT-state fingerprint."""
    if corpus == "greek":
        return len(gq.greek_stream(text or ""))
    if corpus == "latin":
        return len(st.latin_stream(text or "", fold=True))
    return len(st.hebrew_stream(text or "", fold_finals=True))


def load_gt_file(path):
    """Return {page_id: gt_text} plus optional '__single__' for one-GT files."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        out = {}
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
        for e in data:
            text = e.get("diplomatic_ground_truth") or e.get("ground_truth") or ""
            if e.get("page_id"):
                out[e["page_id"]] = text
        if len(out) == 1:
            out["__single__"] = next(iter(out.values()))
        return out
    if suffix in (".xml",):
        root = ET.parse(path).getroot()
        divs = root.findall('.//t:div[@subtype="diplomatic"]', TEI_NS)
        if divs:
            text = "\n".join("".join(d.itertext()) for d in divs)
        else:
            body = root.find(".//t:body", TEI_NS)
            text = "".join(body.itertext()) if body is not None else "".join(root.itertext())
        return {"__single__": text}
    return {"__single__": path.read_text(encoding="utf-8")}


def pick_gt(entry, gtmap):
    pid = entry.get("page_id")
    if pid and pid in gtmap:
        return gtmap[pid]
    return gtmap.get("__single__", "")


def rescore_file(results_path, corpus, gt_path=None, out_path=None, dry_run=False):
    results_path = Path(results_path)
    gt_path = Path(gt_path) if gt_path else DEFAULT_GT[corpus]
    gtmap = load_gt_file(gt_path)
    data = json.loads(results_path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("per_unit") or []
    if not data or "result" not in data[0]:
        raise SystemExit(
            f"{results_path}: no raw entries with result/output found — "
            "pass a raw *_results_*.json file, not a *_scored.json")
    if corpus == "greek":
        gq._RESULTS_PATH = str(results_path)

    embedded_fps, onfile_fps = set(), set()
    prepared = []
    for e in data:
        embedded = e.get("ground_truth") or ""
        onfile = pick_gt(e, gtmap)
        embedded_fps.add(fingerprint(embedded, corpus))
        onfile_fps.add(fingerprint(onfile, corpus))
        e2 = dict(e)
        e2["ground_truth"] = onfile
        prepared.append((e2, embedded))

    summary = {
        "corpus": corpus, "results": str(results_path), "gt_source": str(gt_path),
        "embedded_gt_fingerprint_chars": sorted(embedded_fps),
        "onfile_gt_fingerprint_chars": sorted(onfile_fps),
        "entries": len(data),
    }
    if dry_run:
        summary["dry_run"] = True
        return summary

    rows = []
    for e2, embedded in prepared:
        if corpus == "greek":
            row = gq.score(e2)
        else:
            row = st.score(e2, st.PROFILES[corpus])
        row["rescore_gt_source"] = str(gt_path)
        row["rescore_gt_chars"] = fingerprint(e2["ground_truth"], corpus)
        row["embedded_gt_chars"] = fingerprint(embedded, corpus)
        rows.append(row)

    if corpus == "greek":
        rows_sorted = sorted(rows, key=lambda r: (not r.get("scored"), r.get("CER", 9)))
        payload = rows_sorted
    else:
        payload = {"per_unit": rows, "per_model": st.aggregate(rows)}
    out_path = Path(out_path) if out_path else results_path.with_name(
        results_path.name.replace(".json", "_rescored.json"))
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    cers = [r["CER"] for r in rows if r.get("scored") and r.get("CER") is not None]
    summary.update({
        "out": str(out_path), "n_scored": len(cers),
        "CER_mean": round(statistics.mean(cers), 4) if cers else None,
        "CER_median": round(statistics.median(cers), 4) if cers else None,
    })
    return summary


def infer_corpus(path):
    n = Path(path).name.lower()
    for c in ("greek", "latin", "aramaic"):
        if c in n:
            return c
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", nargs="+", help="raw *_results_*.json file(s)")
    ap.add_argument("--corpus", choices=["greek", "latin", "aramaic"])
    ap.add_argument("--gt", help="ground-truth file (.json/.xml/.txt); "
                                  "default per corpus (see docstring)")
    ap.add_argument("--out", help="output JSON (single results file only)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print GT fingerprints only; score and write nothing")
    args = ap.parse_args()
    if args.out and len(args.results) > 1:
        ap.error("--out is only valid with a single results file")
    for p in args.results:
        corpus = args.corpus or infer_corpus(p)
        if not corpus:
            ap.error(f"cannot infer corpus from {p}; pass --corpus")
        s = rescore_file(p, corpus, args.gt, args.out, args.dry_run)
        print(f"{s['corpus']}: {Path(s['results']).name}  entries={s['entries']}")
        print(f"  GT on file: {s['gt_source']} "
              f"(stream fingerprint {s['onfile_gt_fingerprint_chars']} chars)")
        print(f"  GT embedded in results: {s['embedded_gt_fingerprint_chars']} chars"
              + ("  <-- MISMATCH: embedded copies are stale"
                 if s["embedded_gt_fingerprint_chars"] != s["onfile_gt_fingerprint_chars"]
                 else ""))
        if not args.dry_run:
            print(f"  scored {s['n_scored']}: CER mean {s['CER_mean']}, "
                  f"median {s['CER_median']}  ->  {s['out']}")


if __name__ == "__main__":
    main()
