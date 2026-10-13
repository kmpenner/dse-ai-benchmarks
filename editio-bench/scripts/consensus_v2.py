#!/usr/bin/env python3
"""Ground truth for v2 steps 1 (catalogue) and 7 (named entities) by majority of three models.

Ken's ruling (2026-10-13): run the task prompt through the three best models of the
clean suite and accept the majority opinion for each element, as long as it is valid
TEI. A model whose answer fails RELAX NG validation (data/v2/schema/msdesc.rng) has
no vote. Where no two valid answers agree, the field is flagged for Gate 1: for text
the answer closest to the other two (chrF) stands in, for an attribute the
best-ranked model's value.

Writes data/v2/consensus/{step1_catalogue,step7_ner}.json and the raw answers under
data/v2/consensus/raw/. Rebuild the benchmark afterwards:

    python3 scripts/consensus_v2.py [--steps 1 7]
    python3 scripts/build_benchmarks_v2.py
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "scripts"))

import httpx  # noqa: E402
from lxml import etree  # noqa: E402

from editio_bench.phase_bench import _answer, load_benchmarks  # noqa: E402
from editio_bench.translate import OpenRouterClient  # noqa: E402
from editio_bench.cache import Cache  # noqa: E402
import score_v2 as S  # noqa: E402

# The three best distinct models of the clean suite (resac2026/clean_suite_master.csv,
# included rows by quality, 2026-10-13), each at its best effort: none.
MODELS = ["anthropic/claude-fable-5.1", "openai/gpt-6-astra", "google/gemini-3.1-pro-preview"]
EFFORT = "none"
OUT = HERE / "data/v2/consensus"
TASKS = {1: "v2-q175-catalogue", 7: "v2-q175-ner"}


async def ask(benches: list[dict]) -> dict[tuple[str, str], dict]:
    client, cache = OpenRouterClient(), Cache(HERE / ".editio_cache.sqlite")
    async with httpx.AsyncClient(timeout=600) as http:
        jobs = [(b, m) for b in benches for m in MODELS]
        res = await asyncio.gather(*[
            _answer(client, http, m, b["prompt"], cache, 0.0, max_tokens=32000,
                    image_path=b.get("_image"), reasoning_effort=EFFORT) for b, m in jobs])
    out = {}
    for (b, m), (text, cost, cached, err, lat, eff) in zip(jobs, res):
        out[(b["id"], m)] = {"text": text, "cost": cost, "cached": cached, "error": err,
                             "latency_s": round(lat, 1), "effort": eff}
    return out


def majority(values: dict[str, str | None], kind: str) -> dict:
    """values: model -> raw value. Majority on the normalized form."""
    norm = {m: S.norm_value(v) for m, v in values.items()}
    top, n = Counter(norm.values()).most_common(1)[0] if norm else (None, 0)
    if n >= 2:
        winner = next(m for m in values if norm[m] == top)
        return {"value": values[winner], "agree": n, "of": len(values), "votes": values}
    if kind == "text" and len(values) > 1:
        def closeness(m):
            return sum(S.chrf(values[o] or "", values[m] or "") for o in values if o != m)
        winner = max(values, key=closeness)
    else:
        winner = next(iter(values), None)        # MODELS order = rank order
    return {"value": values.get(winner), "agree": 1 if values else 0, "of": len(values), "votes": values,
            "flag": "no majority: " + ("closest to the others (chrF)" if kind == "text" else "best-ranked model")}


def fill_skeleton(skeleton: str, fields: dict) -> str:
    root = etree.fromstring(skeleton.encode("utf-8"))
    tree = root.getroottree()
    for el in list(root.iter()):
        if not isinstance(el.tag, str):
            continue
        path = re.sub(r"\{[^}]*\}", "", tree.getelementpath(el)) if el is not root else "."
        for a in list(el.attrib):
            k = f"{path}@{S._local(a)}"
            if k in fields:
                v = fields[k]["value"]
                if v is None:
                    del el.attrib[a]
                else:
                    el.set(a, v)
        if path in fields and len(el) == 0:
            el.text = fields[path]["value"] or None
    return etree.tostring(root, encoding="unicode")


def catalogue(bench: dict, answers: dict, skeleton: str) -> dict:
    slots = S.skeleton_fields(skeleton)
    per_model = {}
    for m in MODELS:
        a = answers[(bench["id"], m)]
        xml = S.xml_block(a["text"] or "", "msDesc")
        valid, msg = S.tei_valid(xml, "sourceDesc") if xml else (False, "no <msDesc>")
        f = S.fields_of(xml) if xml else None
        per_model[m] = {"valid": valid, "schema_errors": msg or None, "fields": f,
                        "skeleton_kept": bool(xml) and S.element_paths(xml) >= S.element_paths(skeleton)}
    voters = [m for m in MODELS if per_model[m]["valid"]]
    fields = {k: majority({m: per_model[m]["fields"].get(k) for m in voters}, kind) for k, kind in slots.items()}
    gt_xml = fill_skeleton(skeleton, fields)
    gt_valid, gt_msg = S.tei_valid(gt_xml, "sourceDesc")
    return {"voters": voters,
            "models": {m: {k: v for k, v in d.items() if k != "fields"} for m, d in per_model.items()},
            "fields": fields, "gt_xml": gt_xml, "gt_valid": gt_valid, "gt_schema_errors": gt_msg or None,
            "flags": {k: f["flag"] for k, f in fields.items() if f.get("flag")}}


def wikidata_label(uri: str) -> str | None:
    qid = uri.rstrip("/").rsplit("/", 1)[-1]
    if not re.fullmatch(r"Q\d+", qid):
        return None
    url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "editio-bench/2 (research benchmark)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            ent = json.load(r)["entities"]
    except Exception:
        return None
    e = next(iter(ent.values()))
    return (e.get("labels", {}).get("en") or {}).get("value")


def insert_tags(text: str, ents: list[dict]) -> str:
    """Put entity tags into a verse at letter offsets (letters as score_v2.letters counts them)."""
    pos = [i for i, c in enumerate(text) if S.letters(c)]         # char index of the k-th letter
    opens, closes = {}, {}
    for e in ents:
        attrs = f' ref="{e["ref"]}"' if e.get("ref") else ""
        opens.setdefault(pos[e["start"]], []).append(f"<{e['tag']}{attrs}>")
        closes.setdefault(pos[e["end"] - 1] + 1, []).insert(0, f"</{e['tag']}>")
    out = []
    for i, c in enumerate(text + " "):
        out += closes.get(i, []) + opens.get(i, [])
        out.append(c)
    return "".join(out)[:-1]


def ner(bench: dict, answers: dict, verses: dict[str, str]) -> dict:
    per_model = {}
    for m in MODELS:
        a = answers[(bench["id"], m)]
        div = S.xml_block(a["text"] or "", "div")
        valid, msg = S.tei_valid(div, "body") if div else (False, "no <div>")
        parsed = S.entities_of(div) if div else None
        texts, ents = parsed if parsed else ({}, [])
        kept = all(S.letters(texts.get(v, "")) == S.letters(t) for v, t in verses.items())
        per_model[m] = {"valid": valid and parsed is not None, "schema_errors": msg or None,
                        "text_preserved": kept, "entities": ents}
    voters = [m for m in MODELS if per_model[m]["valid"]]
    spans = {}
    for m in voters:
        for e in per_model[m]["entities"]:
            spans.setdefault((e["verse"], e["start"], e["end"]), {})[m] = e
    labels = {}
    for m in voters:
        for e in per_model[m]["entities"]:
            if e["ref"] and e["ref"] not in labels:
                labels[e["ref"]] = wikidata_label(e["ref"])
    entities, minority = [], []
    order = list(verses)
    for (v, s, t), by in sorted(spans.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1])):
        rec = {"verse": v, "start": s, "end": t, "surface": next(iter(by.values()))["surface"],
               "tagged_by": sorted(by)}
        if len(by) < 2:
            minority.append({**rec, "tag": next(iter(by.values()))["tag"], "ref": next(iter(by.values()))["ref"]})
            continue
        tag = majority({m: e["tag"] for m, e in by.items()}, "attr")
        ref = majority({m: e["ref"] for m, e in by.items()}, "attr")
        rec.update({"tag": tag["value"], "tag_votes": tag["votes"], "ref": ref["value"], "ref_votes": ref["votes"]})
        if tag.get("flag") or ref.get("flag"):
            rec["flag"] = "; ".join(f"{n}: {d['flag']}" for n, d in (("tag", tag), ("ref", ref)) if d.get("flag"))
        if rec["ref"]:
            rec["ref_label"] = labels.get(rec["ref"])
        entities.append(rec)
    gt_xml = '<div type="chapter" n="1">\n' + "\n".join(
        f'  <p n="{v}">{insert_tags(verses[v], [e for e in entities if e["verse"] == v])}</p>'
        for v in verses) + "\n</div>"
    gt_valid, gt_msg = S.tei_valid(gt_xml, "body")
    check = S.entities_of(gt_xml)
    assert check and sorted((e["verse"], e["start"], e["end"]) for e in check[1]) == \
        sorted((e["verse"], e["start"], e["end"]) for e in entities), "tag insertion moved a span"
    return {"voters": voters,
            "models": {m: {k: v for k, v in d.items() if k != "entities"} | {"n_entities": len(d["entities"])}
                       for m, d in per_model.items()},
            "entities": entities, "minority": minority, "wikidata_labels": labels,
            "gt_xml": gt_xml, "gt_valid": gt_valid, "gt_schema_errors": gt_msg or None,
            "flags": [e for e in entities if e.get("flag")]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--steps", type=int, nargs="+", default=[1, 7])
    args = ap.parse_args()
    bpath = HERE / "data/benchmarks_v2.json"
    doc = load_benchmarks(bpath)
    gt = json.loads((HERE / "data/v2/p175_gt.json").read_text(encoding="utf-8"))
    benches = []
    for st in args.steps:
        b = next(x for x in doc["benchmarks"] if x["id"] == TASKS[st])
        if b.get("image_path"):                  # load_benchmarks resolved it to an absolute path
            b["_image"] = b["image_path"]
        benches.append(b)
    answers = asyncio.run(ask(benches))
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    for (bid, m), a in answers.items():
        (OUT / "raw" / f"{bid}__{m.replace('/', '__')}.txt").write_text(a["text"] or f"ERROR: {a['error']}", encoding="utf-8")
    meta = {"method": "per-element majority of three models; invalid TEI has no vote (Ken ruling 2026-10-13)",
            "date": date.today().isoformat(), "effort": EFFORT,
            "runs": {f"{bid} {m}": {k: v for k, v in a.items() if k != "text"} for (bid, m), a in answers.items()}}
    for b in benches:
        res = (catalogue(b, answers, gt["step1_catalogue"]["skeleton"]) if b["id"] == TASKS[1]
               else ner(b, answers, gt["step7_ner"]["input"]))
        name = "step1_catalogue" if b["id"] == TASKS[1] else "step7_ner"
        (OUT / f"{name}.json").write_text(json.dumps({**meta, **res}, ensure_ascii=False, indent=1) + "\n",
                                          encoding="utf-8")
        print(f"{name}: voters {res['voters']}; GT valid {res['gt_valid']}; flags {len(res['flags'])}")
    print(f"cost ${sum(a['cost'] or 0 for a in answers.values()):.4f}")


if __name__ == "__main__":
    main()
