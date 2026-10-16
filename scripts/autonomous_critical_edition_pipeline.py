#!/usr/bin/env python3
"""Autonomous Critical Edition & Monograph Pipeline (profile-driven).

Every stage reads a source profile (scripts/edition_profile.py), never the manuscript's
name, so the same pipeline serves a biblical codex, a Dead Sea Scroll, a Shakespeare quarto,
a French proclamation, a treaty or a twentieth-century letter.

  0. Intake            request -> source_profile.json (LLM within whitelists, validated by code);
                       the run stops for review unless the profile is confirmed or --accept-profile.
  1. Images            adapter by images.kind (IIIF, direct JPG, tiles, PDF, local); page mapping
                       from IIIF labels/ranges when the pages are not known.
  2. Region plan       vision LLM locates text columns, anchors and margins per page (cached JSON).
  3. Anchor gate       anchors listed in the profile (titulus, subscriptio, date line, signature...)
                       transcribed from their crops before anything downstream.
  4. Transcription     per target region, under the profile's transcription conventions.
  5. Normalization     -> {"units": {ref: text}} validated against the reference pattern and scope.
  6. Stitch            natural reference order; units split across pages are joined.
  7. Collation         only against witnesses actually obtained, whose text is supplied per unit;
                       deterministic guard strips unsupplied sigla and checks readings.
  8. Judge + triage    collation faults are re-run once; transcription faults stop for human review.
  9. Apparatus         deterministic LaTeX.
 10. Commentary        from the profile's sources only.
 11. Translation       only if the profile asks for one.
 12. Monograph         build_universal_monograph.py (Crown Octavo, LuaLaTeX).

Usage:
  python scripts/autonomous_critical_edition_pipeline.py --request "Obadiah in Codex Sinaiticus" [--manifest URL]
  python scripts/autonomous_critical_edition_pipeline.py --profile PATH/source_profile.json
  python scripts/autonomous_critical_edition_pipeline.py --profile PATH --rebuild    # no LLM calls
"""
from __future__ import annotations

import re
import sys
import json
import difflib
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edition_llm import call_model, call_json, image_part, USAGE  # noqa: E402
from edition_profile import (  # noqa: E402
    uncollated_matcher, CONVENTION_RULES, NORMALIZATION_RULES, ANCHOR_HELP, BIBLINDEX_TRADITIONS, REPO,
    load_profile, save_profile, validate_profile, run_intake, report, bundle_paths, system_prompt,
    canon_ref, ref_key, in_scope, load_witness_units, obtained_witnesses, allowed_sigla, main_languages,
    _resolve,
)
from edition_images import (  # noqa: E402
    acquire_pages, map_pages, plan_regions, crop_region, target_regions, anchor_regions,
)
from edition_tex import fold, strip_markup  # noqa: E402

LATEX_RULES = (
    "TYPOGRAPHICAL INVARIANTS: output LaTeX body code only (\\section, \\subsection, quote, itemize); "
    "no markdown, no code fences, no \\documentclass or preamble, no verbatim; never put Greek or any "
    "other script in math mode; wrap Hebrew in \\hb{...}, Syriac in \\syr{...}, Arabic in \\ar{...}."
)


def _write(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) if not isinstance(data, str) else data,
                    encoding="utf-8")


def _strip_fences(t: str) -> str:
    t = re.sub(r"^```(?:latex|tex|text|markdown)?\s*", "", t.strip())
    return re.sub(r"\s*```$", "", t)


def _scope_phrase(profile: dict) -> str:
    rs = profile["reference_system"]
    if rs.get("scope_start") or rs.get("scope_end"):
        return f"{rs.get('unit', 'unit')} {rs.get('scope_start') or '…'} to {rs.get('scope_end') or '…'}"
    return "the whole text"


def _ask(model: str, profile: dict, prompt, stage: str, **kw) -> str:
    res = call_model(model, [{"role": "system", "content": system_prompt(profile)},
                             {"role": "user", "content": prompt}], stage=stage, **kw)
    return res["text"].strip()


def _ask_json(model: str, profile: dict, prompt, stage: str, **kw):
    return call_json(model, system_prompt(profile), prompt, stage=stage, **kw)


# =====================================================================
# 3. ANCHOR GATE
# =====================================================================
def run_anchor_gate(model: str, profile: dict, pages: dict[str, Path], regions: dict[str, list],
                    scratch: Path, out_dir: Path) -> dict:
    out = out_dir / "anchor_audit.json"
    if out.exists():
        return json.loads(out.read_text())
    anchors = profile.get("anchors") or []
    if not anchors:
        data = {"anchors": [], "note": "profile lists no anchors"}
        _write(out, data)
        return data
    print(f"  [Anchor gate] {', '.join(anchors)}")
    parts, legend = [], []
    for lbl, regs in regions.items():
        for r in anchor_regions(regs):
            crop = crop_region(pages[lbl], r, scratch / f"anchor_{lbl}_{r['id']}.jpg")
            parts.append(image_part(crop, max_side=2400))
            legend.append(f"Image {len(parts)}: page {lbl}, region {r['id']} ({r.get('anchor_type') or 'anchor'}): "
                          f"{r.get('description', '')}")
    if not parts:  # no anchor regions found: give the first and last pages whole
        for lbl in dict.fromkeys([next(iter(pages)), list(pages)[-1]]):
            parts.append(image_part(pages[lbl], max_side=3000))
            legend.append(f"Image {len(parts)}: page {lbl} (whole page)")
    prompt = (
        f"ANCHOR AUDIT for {profile['work']['title']} in {profile['witness']['name']}.\n"
        + "\n".join(legend) + "\n\n"
        f"For each anchor type below, transcribe exactly what is written (letter by letter, under the "
        f"conventions that follow), or report it absent. Do not supply what you expect to see.\n"
        + "\n".join(f"- {a}: {ANCHOR_HELP.get(a, a)}" for a in anchors) + "\n\n"
        f"Conventions:\n{CONVENTION_RULES.get(profile.get('conventions'), '')}\n\n"
        'Output JSON: {"anchors": [{"type": "...", "present": true, "page": "...", "transcription": "...", '
        '"normalized": "...", "notes": "..."}], "palaeographical_notes": "..."}'
    )
    data = _ask_json(model, profile, [{"type": "text", "text": prompt}, *parts], "anchors", max_tokens=6000)
    if isinstance(data, list):
        data = {"anchors": data}
    data["anchors"] = [a for a in data.get("anchors", []) if a.get("type") in anchors]
    _write(out, data)
    for a in data["anchors"]:
        print(f"    {a['type']}: {'—' if not a.get('present') else a.get('transcription')}")
    return data


# =====================================================================
# 4–5. TRANSCRIPTION AND NORMALIZATION (per page)
# =====================================================================
def run_transcription(model: str, profile: dict, lbl: str, img: Path, regs: list[dict],
                      scratch: Path, out_dir: Path) -> str:
    out = out_dir / f"page_{lbl}_2_diplomatic.md"
    if out.exists() and out.stat().st_size > 10:
        return out.read_text()
    targets = target_regions(regs)
    print(f"    [Page {lbl}] diplomatic transcription of {len(targets) or 'the whole page'}"
          f"{' region(s)' if targets else ''}")
    conv = CONVENTION_RULES.get(profile.get("conventions"), "")
    chunks = []
    for r in targets or [{"id": "1", "box": [0, 0, 1, 1], "description": "whole page"}]:
        crop = crop_region(img, r, scratch / f"page_{lbl}_{r['id']}.jpg") if targets else img
        prompt = (
            f"DIPLOMATIC TRANSCRIPTION, page {lbl} of {profile['witness']['name']}, region {r['id']}: "
            f"{r.get('description', '')}\n"
            f"Transcribe only the text of {profile['work']['title']} ({_scope_phrase(profile)}); "
            "skip any other work sharing this region, and skip running heads and margin notes unless they "
            "belong to the text.\n"
            f"Conventions:\n{conv}\n\n"
            f"Begin with <cb n=\"{r['id']}\"/> and mark each line <lb n=\"N\"/>. Output the transcription only."
        )
        chunks.append(_strip_fences(_ask(model, profile, [{"type": "text", "text": prompt},
                                                         image_part(crop, max_side=3000)], "transcribe")))
    text = "\n\n".join(chunks)
    out.write_text(text, encoding="utf-8")
    return text


def run_normalization(model: str, profile: dict, lbl: str, diplomatic: str, out_dir: Path) -> dict:
    out = out_dir / f"page_{lbl}_normalized.json"
    if out.exists() and out.stat().st_size > 10:
        return json.loads(out.read_text())
    print(f"    [Page {lbl}] segmentation/normalization ({profile.get('normalization')})")
    rs = profile["reference_system"]
    prompt = (
        f"SEGMENTATION AND NORMALIZATION, page {lbl} of {profile['witness']['name']} "
        f"({profile['work']['title']}).\n"
        f"Reference system: {rs.get('unit')}; each reference must match the regex {rs.get('pattern')} "
        f"(example: {rs.get('example')}); scope {_scope_phrase(profile)}.\n"
        f"Rule: {NORMALIZATION_RULES.get(profile.get('normalization'), NORMALIZATION_RULES['none'])}\n"
        "Drop <cb>/<lb> markers and join units split across lines or columns. If the first unit on the page "
        "began on the previous page, name it in partial_start; if the last continues on the next page, name "
        "it in partial_end. Leave out text outside the scope.\n\n"
        f"Diplomatic transcription:\n{diplomatic}\n\n"
        'Output JSON: {"units": {"<ref>": "<text>"}, "partial_start": null, "partial_end": null, "notes": []}'
    )
    data = _ask_json(model, profile, prompt, "normalize", max_tokens=16384)
    raw = data.get("units") or data.get("verses") or {}
    units, rejected = {}, {}
    for k, v in raw.items():
        ck = canon_ref(k, profile)
        if ck and in_scope(ck, profile):
            units[ck] = (units[ck] + " " + v).strip() if ck in units else v
        else:
            rejected[k] = v
    data.update({"page": lbl, "units": units, "rejected": rejected})
    data.pop("verses", None)
    if rejected:
        print(f"      rejected {len(rejected)} unit(s) outside pattern/scope: {list(rejected)[:6]}")
    _write(out, data)
    return data


def page_units(data: dict, profile: dict) -> dict[str, str]:
    """Units of one normalized page, canonicalized (accepts legacy {"verses": ...} files)."""
    out = {}
    for k, v in (data.get("units") or data.get("verses") or {}).items():
        ck = canon_ref(k, profile)
        if ck:
            out[ck] = (out[ck] + " " + v).strip() if ck in out else v
    return out


def stitch(pages: dict[str, dict], profile: dict) -> dict[str, str]:
    units: dict[str, str] = {}
    for lbl in pages:
        for k, v in page_units(pages[lbl], profile).items():
            units[k] = (units[k] + " " + v).strip() if k in units else v
    return dict(sorted(units.items(), key=lambda kv: ref_key(kv[0])))


def stitched_string(units: dict[str, str]) -> str:
    return " ".join(f"({k}) {v}" for k, v in units.items())


# =====================================================================
# Existing transcription check (deterministic)
# =====================================================================
def check_existing(profile: dict, units: dict[str, str], out_dir: Path) -> dict | None:
    refs = [e for e in profile.get("existing_transcriptions", []) if e.get("use_as") in ("ground_truth", "reference")]
    if not refs:
        return None
    report_ = {}
    for e in refs:
        try:
            gt = load_witness_units({"path": e["location"], "format": e.get("format")}, profile)
        except Exception as ex:  # noqa: BLE001
            report_[e["location"]] = {"error": str(ex)}
            continue
        rows = {}
        for k, v in units.items():
            if k in gt:
                rows[k] = round(difflib.SequenceMatcher(None, fold(v), fold(gt[k])).ratio(), 3)
        low = {k: s for k, s in rows.items() if s < 0.85}
        report_[e["location"]] = {"compared": len(rows), "mean_similarity":
                                  round(sum(rows.values()) / len(rows), 3) if rows else None,
                                  "below_0.85": low, "missing_from_base": sorted(set(gt) - set(units), key=ref_key)
                                  if any(in_scope(k, profile) for k in gt) else []}
    _write(out_dir / "existing_transcription_check.json", report_)
    for loc, r in report_.items():
        print(f"    existing transcription {Path(loc).name}: {r}")
    return report_


# =====================================================================
# 7. COLLATION + GUARD
# =====================================================================
def witness_texts(profile: dict, base: dict[str, str]) -> dict[str, dict[str, str]]:
    out = {}
    for w in obtained_witnesses(profile):
        u = load_witness_units(w, profile)
        out[w["siglum"]] = {k: v for k, v in u.items() if k in base or in_scope(k, profile)}
    return out


def run_collation(model: str, profile: dict, base: dict[str, str], wits: dict[str, dict[str, str]],
                  out_dir: Path, feedback: str = "", chunk: int = 25) -> list[dict]:
    sig = profile["witness"]["siglum"]
    names = {w["siglum"]: f"{w['name']} ({w.get('language', '')})" for w in obtained_witnesses(profile)}
    refs = list(base)
    print(f"  [Collation] {sig} against {', '.join(wits)} over {len(refs)} units")
    units: list[dict] = []
    for i in range(0, len(refs), chunk):
        block = {r: {"base": base[r], **{s: t.get(r) for s, t in wits.items() if t.get(r)}} for r in refs[i:i + chunk]}
        prompt = (
            f"COLLATION of {profile['work']['title']}: base {sig} = {profile['witness']['name']} against "
            + "; ".join(f"{s} = {n}" for s, n in names.items()) + ".\n"
            "For every reference you are given the base text and the text of each witness that has it (a "
            "witness missing from a reference does not preserve it there: do not cite it).\n"
            "Record each substantive variation: wording, word order, addition, omission, grammatical form, "
            "proper names. Ignore differences only of accents, breathings, vowel points, punctuation, "
            "capitalization or line division. Across languages, compare what the translation presupposes and "
            "say so in notes only when the equivalence is clear.\n"
            f"Cite only the sigla {list(wits)}. Quote readings exactly as they stand in the text given.\n"
            + (f"\nREVIEWER FEEDBACK on the previous attempt (fix these):\n{feedback}\n" if feedback else "") +
            f"\nTEXTS:\n{json.dumps(block, ensure_ascii=False, indent=1)}\n\n"
            'Output a JSON list: [{"unit": "<ref>", "lemma": "<base words>", "base_reading": "<base words>", '
            '"variants": {"<siglum>": "<reading or om.>"}, "agreements": ["<sigla agreeing with base>"], '
            '"notes": "..."}]'
        )
        res = _ask_json(model, profile, prompt, "collate", max_tokens=16384)
        units += res if isinstance(res, list) else res.get("units", [])
    _write(out_dir / "collation_units.raw.json", units)
    return units


def guard_collation(profile: dict, units: list[dict], base: dict[str, str],
                    wits: dict[str, dict[str, str]], out_dir: Path) -> tuple[list[dict], dict]:
    """Deterministic checks: known references, allowed sigla, lemma in base, reading in witness."""
    allowed = set(allowed_sigla(profile))
    sig = profile["witness"]["siglum"]
    log = {"dropped_units": [], "removed_sigla": [], "lemma_not_in_base": [], "reading_not_in_witness": [],
           "units_missing_from_base": [], "notes_citing_uncollated": [], "relabelled_units": []}
    base_f = {k: fold(v) for k, v in base.items()}
    clean = []
    for u in units:
        ref = canon_ref(str(u.get("unit", "")), profile)
        if not ref or ref not in base:
            log["dropped_units"].append(u.get("unit"))
            continue
        u["unit"] = ref
        lem = fold(re.sub(r"\(.*?\)", "", u.get("lemma") or ""))
        if lem and lem not in base_f[ref]:
            # Mislabelled unit (e.g. off by one verse): move it if the lemma occurs in exactly one other unit.
            hits = [k for k, v in base_f.items() if lem in v]
            if len(hits) == 1:
                log["relabelled_units"].append({"from": ref, "to": hits[0], "lemma": u.get("lemma")})
                u["unit"] = ref = hits[0]
                u["base_reading"] = u.get("lemma")
            else:
                log["lemma_not_in_base"].append({"unit": ref, "lemma": u.get("lemma"), "withheld": True})
                continue
        u.setdefault("base_reading", u.get(f"{sig.lower()}_reading") or u.get("lemma", ""))
        for s in list(u.get("variants", {})):
            if s == sig:
                continue
            if s not in allowed:
                log["removed_sigla"].append({"unit": ref, "siglum": s, "reading": u["variants"].pop(s)})
                continue
            rd = u["variants"][s]
            if s in wits and rd and not re.fullmatch(r"\s*om\.?\s*", rd):
                rd_f = fold(re.sub(r"\(.*?\)", "", rd))
                if rd_f and rd_f not in fold(wits[s].get(ref, "")):
                    log["reading_not_in_witness"].append({"unit": ref, "siglum": s, "reading": rd})
        u["agreements"] = [s for s in u.get("agreements", []) if s in allowed and s != sig]
        clean.append(u)
    # Free-text notes may still argue from witnesses that were never supplied; drop those notes.
    cites = uncollated_matcher(profile, log["removed_sigla"])
    if cites:
        for u in clean:
            if u.get("notes") and cites(u["notes"]):
                log["notes_citing_uncollated"].append({"unit": u["unit"], "notes": u.pop("notes")})
    for s, t in wits.items():
        for r in t:
            if r not in base and in_scope(r, profile) and r != "*":
                log["units_missing_from_base"].append({"unit": r, "attested_in": s})
    clean.sort(key=lambda u: ref_key(u["unit"]))
    _write(out_dir / "collation_units.json", clean)
    _write(out_dir / "collation_guard.json", log)
    print(f"    guard: kept {len(clean)} units; removed {len(log['removed_sigla'])} unsupplied sigla; "
          f"{len(log['reading_not_in_witness'])} readings not found in their witness; "
          f"{len(log['relabelled_units'])} units relabelled; {len(log['lemma_not_in_base'])} withheld (lemma not in base); "
          f"{len(log['units_missing_from_base'])} witness units absent from base; "
          f"{len(log['notes_citing_uncollated'])} notes citing uncollated witnesses dropped")
    return clean, log


# =====================================================================
# 8. JUDGE + TRIAGE
# =====================================================================
def run_judge(model: str, profile: dict, anchors: dict, base: dict[str, str], units: list[dict],
              guard: dict, out_dir: Path) -> dict:
    print("  [Judge] cross-stage consistency audit")
    prompt = (
        f"CONSISTENCY AUDIT of the edition of {profile['work']['title']} in {profile['witness']['name']}.\n"
        f"Anchor audit:\n{json.dumps(anchors, ensure_ascii=False)[:4000]}\n\n"
        f"Base text by unit:\n{json.dumps(base, ensure_ascii=False)[:20000]}\n\n"
        f"Collation units:\n{json.dumps(units, ensure_ascii=False)[:20000]}\n\n"
        f"Deterministic guard findings:\n{json.dumps(guard, ensure_ascii=False)[:8000]}\n\n"
        "Find real problems only, and attribute each to the stage that caused it:\n"
        "- transcription: base text implausible or incomplete for this witness (missing units, garbled words);\n"
        "- normalization: units mis-segmented or mislabelled;\n"
        "- collation: lemma/base reading not matching the base text, readings not in the witness, "
        "wrong or missing variants;\n"
        "- anchor: anchor audit inconsistent with the text.\n"
        'Output JSON: {"status": "PASS" | "FAIL", "issues": [{"stage": "...", "unit": "...", '
        '"problem": "...", "fix": "..."}], "verdict": "..."}'
    )
    data = _ask_json(model, profile, prompt, "judge", max_tokens=8192)
    data.setdefault("issues", [])
    print(f"    {data.get('status')}: {data.get('verdict', '')[:200]}")
    return data


# =====================================================================
# 10–11. COMMENTARY AND TRANSLATION
# =====================================================================
def biblindex_quotations(profile: dict) -> list[dict]:
    if not set(profile["work"].get("traditions") or []) & BIBLINDEX_TRADITIONS:
        return []
    for s in profile.get("commentary", {}).get("sources", []):
        p = _resolve(s.get("path"))
        if s.get("kind") == "biblindex" and p and p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            return d.get("quotations", d if isinstance(d, list) else [])
    return []


def source_material(profile: dict) -> str:
    out = []
    q = biblindex_quotations(profile)
    if q:
        by_unit: dict[str, list[str]] = {}
        for row in q:
            ref = canon_ref(re.sub(r"^\[.*?\]\s*", "", row.get("Biblical reference", "")), profile) or "?"
            by_unit.setdefault(ref, []).append(f"{row.get('Author(s)', '')}, {row.get('Work', '')}")
        out.append(f"BiblIndex ({len(q)} quotations/allusions), by unit:\n" + "\n".join(
            f"- {k}: " + "; ".join(sorted(set(v)))[:600] for k, v in sorted(by_unit.items(), key=lambda kv: ref_key(kv[0]))))
    for s in profile.get("commentary", {}).get("sources", []):
        p = _resolve(s.get("path"))
        if s.get("kind") == "local_file" and p and p.exists() and p.suffix in (".txt", ".md", ".json"):
            out.append(f"{s.get('note') or p.name}:\n{p.read_text(encoding='utf-8', errors='replace')[:6000]}")
    return "\n\n".join(out) or "(no external sources supplied)"


def run_commentary(model: str, profile: dict, anchors: dict, base: dict[str, str], units: list[dict],
                   out_dir: Path) -> str:
    out = out_dir / "commentary_formatted.tex"
    if out.exists() and out.stat().st_size > 10:
        return out.read_text()
    c = profile.get("commentary", {})
    print(f"  [Commentary] {c.get('sections', 4)} sections")
    prompt = (
        f"SCHOLARLY COMMENTARY on {profile['work']['title']} as preserved in {profile['witness']['name']}.\n"
        f"Write {c.get('sections', 4)} sections. Focus: {c.get('focus') or 'text, language, context and transmission'}.\n"
        f"Anchor audit: {json.dumps(anchors.get('anchors', []), ensure_ascii=False)[:3000]}\n\n"
        f"Text:\n{stitched_string(base)[:12000]}\n\n"
        f"Collation highlights:\n{json.dumps(units[:40], ensure_ascii=False)[:10000]}\n\n"
        f"External sources (use only these for reception, quotation and citation claims):\n{source_material(profile)[:12000]}\n\n"
        f"Witnesses collated for this edition: {', '.join(allowed_sigla(profile))}. Make no claim about the "
        "readings of any other manuscript, version or edition (you may say that it was not consulted).\n"
        "Rules: discuss only what the text, collation and sources above support; mark uncertain "
        "identifications of people, places and dates as uncertain; do not invent bibliography, page numbers, "
        "manuscript sigla or quotations.\n" + LATEX_RULES
    )
    tex = _strip_fences(_ask(model, profile, prompt, "commentary", max_tokens=16384))
    out.write_text(tex, encoding="utf-8")
    return tex


def run_translation(model: str, profile: dict, base: dict[str, str], out_dir: Path) -> dict:
    tr = profile.get("translation", {})
    out = out_dir / "translation.json"
    if not tr.get("needed"):
        return {}
    if out.exists():
        return json.loads(out.read_text())
    lang = tr.get("target_language") or "English"
    print(f"  [Translation] {tr.get('style', 'literal')} {lang}")
    prompt = (
        f"TRANSLATION into {lang} ({tr.get('style', 'literal')}) of {profile['work']['title']} as it stands in "
        f"{profile['witness']['name']}: translate this witness's readings, not a standard text. Keep lacunae "
        "and uncertain readings visible ([...], ?).\n"
        f"Text by unit:\n{json.dumps(base, ensure_ascii=False, indent=1)}\n\n"
        'Output JSON: {"<ref>": "<translation>"} with exactly the same references.'
    )
    raw = _ask_json(model, profile, prompt, "translate", max_tokens=16384)
    units = {}
    for k, v in raw.items():
        ck = canon_ref(k, profile)
        if ck in base:
            units[ck] = v
    missing = [k for k in base if k not in units]
    data = {"target_language": lang, "style": tr.get("style", "literal"), "units": units, "missing": missing}
    _write(out, data)
    if missing:
        print(f"    translation missing units: {missing}")
    return data


# =====================================================================
# DRIVER
# =====================================================================
def load_or_intake(args) -> tuple[dict, Path]:
    if args.profile:
        path = Path(args.profile)
        profile = load_profile(path)
        validate_profile(profile, probe=not args.rebuild)
        save_profile(profile, path)
        return profile, path
    if not args.request:
        sys.exit("give --profile or --request")
    hints = {"work": args.work, "witness": args.witness, "manifest": args.manifest, "urls": args.url or []}
    profile, path = run_intake(args.request, hints, args.model_text, web=args.intake_web)
    return profile, path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="source_profile.json (skips intake)")
    ap.add_argument("--request", help='what to edit, in words, e.g. "4Q530 frags 1-2 (Book of Giants)"')
    ap.add_argument("--work", help="intake hint: work title")
    ap.add_argument("--witness", help="intake hint: witness name / shelfmark")
    ap.add_argument("--manifest", help="intake hint: IIIF manifest URL")
    ap.add_argument("--url", action="append", help="intake hint: other URL (catalogue, image)")
    ap.add_argument("--intake-web", action="store_true", help="intake model may search the web")
    ap.add_argument("--intake-only", action="store_true", help="stop after writing the profile")
    ap.add_argument("--accept-profile", action="store_true", help="run without the confirmation stop")
    ap.add_argument("--pages", nargs="+", help="override images.pages")
    ap.add_argument("--rebuild", action="store_true",
                    help="no LLM calls: re-guard existing collation, re-format apparatus, rebuild monograph")
    ap.add_argument("--continue-on-review", action="store_true",
                    help="typeset even when the judge attributes faults to transcription")
    ap.add_argument("--no-monograph", action="store_true")
    ap.add_argument("--model-vision", default="google/gemini-3.8-flash")
    ap.add_argument("--model-text", default="google/gemini-3.8-flash")
    args = ap.parse_args()

    profile, profile_path = load_or_intake(args)
    print(report(profile))
    if profile["validation"]["errors"]:
        sys.exit(f"\nProfile has errors; fix {profile_path} and rerun with --profile.")
    if args.intake_only or not (profile.get("confirmed") or args.accept_profile or args.rebuild):
        print(f"\nProfile written to {profile_path}. Review it, set \"confirmed\": true, then rerun with "
              f"--profile {profile_path}")
        return

    d = bundle_paths(profile_path, profile)
    for k in ("pages", "scratch", "output", "monograph"):
        d[k].mkdir(parents=True, exist_ok=True)
    out_dir = d["output"]
    sig = profile["witness"]["siglum"]
    print("=" * 75)
    print(f"{profile['work']['title']} in {profile['witness']['name']} ({sig}) -> {out_dir}")
    print("=" * 75)

    if args.rebuild:
        norm = {p.stem[len("page_"):-len("_normalized")]: json.loads(p.read_text())
                for p in sorted(out_dir.glob("page_*_normalized.json"))}
        base = stitch(norm, profile)
        anchors = json.loads((out_dir / "anchor_audit.json").read_text()) if (out_dir / "anchor_audit.json").exists() else {}
        check_existing(profile, base, out_dir)
        wits = witness_texts(profile, base)
        if (out_dir / "collation_units.json").exists():
            raw = json.loads((out_dir / "collation_units.json").read_text())
            if not (out_dir / "collation_units.raw.json").exists():
                _write(out_dir / "collation_units.raw.json", raw)
            raw = json.loads((out_dir / "collation_units.raw.json").read_text())
            units, guard = guard_collation(profile, raw, base, wits, out_dir)
        else:
            units = []
    else:
        # 1. Images
        pages = args.pages or profile["images"].get("pages") or []
        if not pages and profile["images"].get("kind") == "iiif_manifest":
            pages = map_pages(args.model_text, profile, out_dir)
            profile["images"]["pages"] = pages
            save_profile(profile, profile_path)
        imgs = acquire_pages(profile, d["pages"], pages)

        # 2. Region plan
        regions = {lbl: plan_regions(args.model_vision, profile, lbl, p, out_dir) for lbl, p in imgs.items()}

        # 3. Anchor gate
        anchors = run_anchor_gate(args.model_vision, profile, imgs, regions, d["scratch"], out_dir)

        # 4–6. Transcription, normalization, stitch
        norm = {}
        for lbl, img in imgs.items():
            dip = run_transcription(args.model_vision, profile, lbl, img, regions[lbl], d["scratch"], out_dir)
            norm[lbl] = run_normalization(args.model_text, profile, lbl, dip, out_dir)
        base = stitch(norm, profile)
        if not base:
            sys.exit("No units survived normalization; check the reference pattern and the transcriptions.")
        check_existing(profile, base, out_dir)

        # 7–8. Collation, guard, judge
        wits = witness_texts(profile, base)
        units, guard = [], {}
        if wits:
            raw = run_collation(args.model_text, profile, base, wits, out_dir)
            units, guard = guard_collation(profile, raw, base, wits, out_dir)
        else:
            print("  [Collation] no comparison witnesses obtained: single-witness edition")
            _write(out_dir / "collation_units.json", [])
        judge = run_judge(args.model_text, profile, anchors, base, units, guard, out_dir)
        coll_issues = [i for i in judge["issues"] if i.get("stage") == "collation"]
        if judge.get("status") == "FAIL" and coll_issues and wits:
            print("  [Triage] re-running collation with the judge's feedback")
            raw = run_collation(args.model_text, profile, base, wits, out_dir,
                                feedback=json.dumps(coll_issues, ensure_ascii=False))
            units, guard = guard_collation(profile, raw, base, wits, out_dir)
            judge = run_judge(args.model_text, profile, anchors, base, units, guard, out_dir)
        _write(out_dir / "consistency_audit_report.json", judge)
        upstream = [i for i in judge["issues"] if i.get("stage") in ("transcription", "normalization", "anchor")]
        if upstream:
            _write(out_dir / "review_required.json", upstream)
            print(f"  [Review] {len(upstream)} issue(s) traced to transcription/normalization/anchors "
                  f"(see review_required.json). Downstream models must not paper over these.")
            if not args.continue_on_review:
                _report_usage(out_dir)
                sys.exit("Stopped for human review. Correct the page files, delete the downstream outputs, "
                         "and rerun; or pass --continue-on-review.")

        # 10–11. Commentary, translation
        run_commentary(args.model_text, profile, anchors, base, units, out_dir)
        run_translation(args.model_text, profile, base, out_dir)

    _write(out_dir / "stitched_units.json", base)
    (out_dir / "stitched_clean_text.txt").write_text(stitched_string(base), encoding="utf-8")

    # 9. Apparatus (deterministic)
    from format_apparatus_deterministic import format_apparatus
    app = out_dir / "apparatus_formatted.tex"
    if units and profile.get("apparatus_style") != "none":
        format_apparatus(out_dir / "collation_units.json", app, sig, [w["siglum"] for w in obtained_witnesses(profile)],
                         positive=profile.get("apparatus_style") != "negative")
    elif app.exists() and not args.rebuild:
        app.unlink()

    # 12. Monograph
    if not args.no_monograph:
        from build_universal_monograph import compile_monograph
        pdf = compile_monograph(profile, out_dir, d["monograph"])
        print(f"Monograph: {pdf}")
    _report_usage(out_dir)


def _report_usage(out_dir: Path) -> None:
    if not USAGE:
        return
    total = round(sum(u["cost"] for u in USAGE), 4)
    _write(out_dir / "run_usage.json", {"calls": USAGE, "total_cost": total,
                                        "total_latency": round(sum(u["latency"] for u in USAGE), 1)})
    print(f"LLM calls: {len(USAGE)}  cost ${total}")


if __name__ == "__main__":
    main()
