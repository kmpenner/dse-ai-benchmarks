#!/usr/bin/env python3
"""edition_profile.py: the source profile that drives the critical edition pipeline.

Every stage downstream of intake reads `source_profile.json`, never the manuscript's
name. Intake works in three moves:

  1. gather_evidence(): deterministic probes (IIIF manifest, image URLs, local files
     whose names match the request).
  2. draft_profile(): one LLM call fills the schema below from the request + evidence,
     choosing only from the enum whitelists.
  3. validate_profile(): code checks enums, URLs, pages, reference pattern and
     witness files, and marks which witnesses were actually obtained.

The profile is then saved for the user to review; a run proceeds only when
"confirmed" is true (or --accept-profile is passed).

CLI:
  python scripts/edition_profile.py intake --request "Obadiah in Codex Sinaiticus" [--manifest URL] [--out PATH]
  python scripts/edition_profile.py validate PATH
"""
from __future__ import annotations

import re
import unicodedata
import sys
import json
import argparse
import datetime as _dt
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edition_llm import call_json  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (critical-edition-pipeline)"}

# ---------------------------------------------------------------------------
# Whitelists. The LLM may only choose from these; validate_profile() enforces them.
# ---------------------------------------------------------------------------
ENUMS: dict[str, list[str]] = {
    "genre": ["biblical", "deuterocanonical", "pseudepigraphon", "dead_sea_scroll", "patristic",
              "rabbinic", "classical", "liturgical", "drama", "literary_prose", "poetry",
              "legal_document", "treaty", "proclamation", "letter", "diary",
              "administrative_record", "inscription", "other"],
    "traditions": ["hebrew_bible", "septuagint", "new_testament", "deuterocanon", "pseudepigrapha",
                   "dss", "patristic", "rabbinic", "classical", "medieval", "early_modern",
                   "modern"],
    # ISO 15924
    "script": ["Hebr", "Grek", "Latn", "Syrc", "Copt", "Arab", "Armn", "Ethi", "Cyrl", "Geor", "other"],
    "direction": ["rtl", "ltr"],
    "hand": ["uncial", "minuscule", "square", "cursive", "secretary", "italic", "print",
             "typescript", "mixed", "other"],
    "medium": ["parchment", "papyrus", "paper", "stone", "ostracon", "metal", "other"],
    "images.kind": ["iiif_manifest", "iiif_image", "tile_server", "direct_jpg", "pdf",
                    "web_canvas", "local", "none"],
    "reference.unit": ["verse", "fragment_line", "column_line", "page_line", "paragraph",
                       "article", "clause", "scene_line", "folio", "entry"],
    "conventions": ["djd", "leiden", "diplomatic_masoretic", "diplomatic_uncial",
                    "semi_diplomatic_early_modern", "diplomatic_modern_manuscript",
                    "typescript_transcription"],
    "normalization": ["none", "standard_polytonic", "tiberian_masoretic", "modernized_spelling",
                      "expanded_abbreviations"],
    "anchors": ["titulus", "incipit", "explicit", "subscriptio", "masoretic_count", "colophon",
                "running_head", "catchword", "signature_mark", "heading", "date_line",
                "address", "salutation", "signature", "seal", "docket", "stichometry"],
    "apparatus_style": ["none", "negative", "positive"],
    "commentary.sources": ["biblindex", "rahlfs", "logos_mt", "tipnr", "wikidata", "viaf",
                           "geonames", "local_file"],
    "witness.format": ["units_json", "rahlfs_tokens", "logos_wordbyword", "line_text",
                       "plain_text", "docx"],
    "existing.use_as": ["witness", "ground_truth", "reference"],
    "typesetting.template": ["facing_critical", "diplomatic_document"],
}

BIBLINDEX_TRADITIONS = {"hebrew_bible", "septuagint", "new_testament", "deuterocanon", "pseudepigrapha"}

SCRIPT_NAMES = {"Hebr": "Hebrew square script", "Grek": "Greek script", "Latn": "Latin script",
                "Syrc": "Syriac script", "Copt": "Coptic script", "Arab": "Arabic script",
                "Armn": "Armenian script", "Ethi": "Ethiopic script", "Cyrl": "Cyrillic script",
                "Geor": "Georgian script", "other": "script"}
RTL_SCRIPTS = {"Hebr", "Syrc", "Arab"}

# Transcription rules per convention: fed verbatim into the transcription prompt.
CONVENTION_RULES: dict[str, str] = {
    "djd": (
        "Dead Sea Scrolls DJD conventions (DJD I pp. 46-48; DJD 31 p. xviii):\n"
        "- circle above a letter (U+05AF) = very probable reading; dot above (U+0307) = uncertain reading;\n"
        "- ◌ (U+25CC) = trace of an unidentifiable letter, one per letter;\n"
        "- [ ] = lacuna; restore inside brackets only what the ink and spacing require, else [ -- ];\n"
        "- { } = superfluous letter / scribal deletion; ^ ^ = supralinear addition; 〚 〛 or vacat = blank space;\n"
        "- one output line per manuscript line, prefixed with its line number."
    ),
    "leiden": (
        "Leiden conventions: [abc] lost and restored; [...] lost, unrestored (one dot per letter if countable);\n"
        "ạ (dot below) = damaged/uncertain letter; (abc) = expansion of an abbreviation; <abc> = editorial addition;\n"
        "{abc} = superfluous; ⟦abc⟧ = erased by the scribe; \\abc/ = interlinear addition; vac. = vacat.\n"
        "One output line per line of the original, prefixed with its line number."
    ),
    "diplomatic_masoretic": (
        "Diplomatic Masoretic transcription: exact consonants with full Tiberian vocalization (niqqud) and\n"
        "cantillation accents (te'amim) as written, maqqef, sof pasuq, petuḥah/setumah breaks (פ / ס).\n"
        "Masorah parva/magna go in separate notes, not in the text. One output line per manuscript line;\n"
        "mark columns <cb n=\"N\"/> and lines <lb n=\"M\"/>."
    ),
    "diplomatic_uncial": (
        "Diplomatic uncial transcription: exact letters as written (lunate sigma ϲ, iota adscript as written),\n"
        "no accents, breathings, word division or punctuation unless written; keep nomina sacra with their\n"
        "overline (combining U+0305); keep diaeresis, ekthesis and itacisms; corrections as <add>/<del> with\n"
        "the hand if discernible. One output line per manuscript line; mark columns <cb n=\"N\"/>."
    ),
    "semi_diplomatic_early_modern": (
        "Semi-diplomatic early modern transcription: keep original spelling, capitalization, punctuation,\n"
        "u/v and i/j, long s (ſ) and italic/roman shifts as written; expand brevigraphs and tildes in (parentheses);\n"
        "record catchwords, signature marks and running heads separately, not in the text; one output line per line."
    ),
    "diplomatic_modern_manuscript": (
        "Diplomatic transcription of a modern handwritten document: keep spelling, slips, capitalization,\n"
        "punctuation and line breaks exactly; deletions as <del>…</del>, insertions as <add place=\"above\">…</add>,\n"
        "underlining as <hi rend=\"underline\">…</hi>; illegible words as [illegible], doubtful readings as [word?].\n"
        "Never correct the writer. One output line per line of the original."
    ),
    "typescript_transcription": (
        "Transcription of a typescript: keep the typed text, spelling and layout; typed-over strikeouts (xxxx)\n"
        "as <del>…</del>; handwritten annotations as <add hand=\"manuscript\">…</add> where they occur;\n"
        "letterhead, date line, address and signature block on their own lines."
    ),
}

NORMALIZATION_RULES: dict[str, str] = {
    "none": "Do not normalize: each unit carries the diplomatic text exactly (sigla included), only segmented.",
    "standard_polytonic": ("Normalize to polytonic Greek (breathings, accents, word division, capitalization, "
                           "punctuation) and resolve nomina sacra, but keep this manuscript's own readings, "
                           "including itacisms and singular readings; never correct toward a critical text."),
    "tiberian_masoretic": "Keep the fully pointed Tiberian text; only segment into units.",
    "modernized_spelling": "Modernize spelling and punctuation; keep every word and its order.",
    "expanded_abbreviations": "Expand abbreviations and drop editorial sigla; keep original spelling.",
}

ANCHOR_HELP = {
    "titulus": "title written above the text", "incipit": "opening words of the work",
    "explicit": "closing words of the work", "subscriptio": "closing title/subscription",
    "masoretic_count": "Masoretic verse-count note", "colophon": "scribe's colophon",
    "running_head": "running head", "catchword": "catchword at foot of page",
    "signature_mark": "printer's signature mark", "heading": "document heading",
    "date_line": "date line", "address": "address / addressee block", "salutation": "salutation",
    "signature": "author's signature", "seal": "seal or seal impression", "docket": "docket / endorsement",
    "stichometry": "stichometric count",
}

DEFAULT_EDITOR = {
    "name": "Ken M. Penner",
    "affiliation": "Department of Religious Studies, St. Francis Xavier University",
    "place": "Antigonish, Nova Scotia",
}

SCHEMA_SKELETON = {
    "work": {"title": "str", "short_title": "str", "genre": "enum:genre",
             "traditions": ["enum:traditions"], "original_language_extant": "bool|null",
             "notes": "str"},
    "witness": {"name": "str", "siglum": "str (1-4 chars)", "shelfmark": "str|null",
                "repository": "str|null", "date": "str|null", "medium": "enum:medium",
                "hand": "enum:hand", "scribe_or_author": "str|null", "page_term": "Folio|Page|Fragment|Sheet|Plate",
                "description": "str|null"},
    "languages": [{"code": "ISO 639-3", "name": "str", "script": "enum:script",
                   "direction": "enum:direction", "role": "main|secondary"}],
    "images": {"kind": "enum:images.kind", "manifest": "url|null", "url_template": "url with {label} or {file}|null",
               "dimension_url": "url with {file}|null", "tile_template": "url with {file},{x},{y}|null",
               "tile_size": "int|null", "local_dir": "path|null", "pdf": "path or url|null",
               "page_map": {"<page label>": "file name or pdf page number"},
               "pages": ["page labels in reading order"], "rights": "str|null"},
    "existing_transcriptions": [{"description": "str", "location": "path or url",
                                 "format": "enum:witness.format", "use_as": "enum:existing.use_as"}],
    "catalogue": [{"description": "str", "location": "url or citation"}],
    "reference_system": {"unit": "enum:reference.unit", "pattern": "regex for one reference",
                         "example": "str", "scope_start": "str|null", "scope_end": "str|null"},
    "layout": {"columns_per_page": "int|null", "reading_order": "enum:direction", "notes": "str"},
    "anchors": ["enum:anchors"],
    "conventions": "enum:conventions",
    "normalization": "enum:normalization",
    "witnesses": [{"siglum": "str", "name": "str", "language": "ISO 639-3",
                   "format": "enum:witness.format", "path": "local path from the evidence"}],
    "witness_candidates": [{"siglum": "str", "name": "str", "how_to_obtain": "str"}],
    "apparatus_style": "enum:apparatus_style",
    "translation": {"needed": "bool", "target_language": "str|null", "style": "literal|idiomatic"},
    "commentary": {"sections": "int", "focus": "str",
                   "sources": [{"kind": "enum:commentary.sources", "path": "path|null", "note": "str"}]},
    "typesetting": {"template": "enum:typesetting.template"},
    "unknowns": ["what could not be determined and who should supply it"],
}

INTAKE_SYSTEM = (
    "You are the intake librarian for an automated scholarly-edition pipeline. From a user's request and "
    "machine-gathered evidence you fill a source profile describing the text, its witness, images, existing "
    "transcriptions, catalogue records, reference system, conventions and comparison witnesses. "
    "You may use your own knowledge for facts about the work and witness (language, script, date, "
    "shelfmark, genre, layout), but NEVER invent URLs, file paths or page labels: use only those in the "
    "request or the evidence, otherwise null, and say so in `unknowns`. "
    "Only files listed in the evidence may appear in `witnesses`; anything you know exists but that the "
    "evidence does not contain goes in `witness_candidates`. Output strict JSON only."
)


# ---------------------------------------------------------------------------
# Evidence gathering (deterministic)
# ---------------------------------------------------------------------------
def _label(v) -> str:
    """IIIF v2 string/list or v3 language map -> plain string."""
    if isinstance(v, str):
        return v.strip()
    if isinstance(v, list):
        return " ".join(_label(x) for x in v)
    if isinstance(v, dict):
        if "@value" in v:
            return str(v["@value"]).strip()
        for k in ("en", "none", *v.keys()):
            if k in v:
                return _label(v[k])
    return str(v or "").strip()


def manifest_canvases(manifest: dict) -> list[dict]:
    """[{label, id, service, image}] for IIIF Presentation v2 or v3."""
    out = []
    if "sequences" in manifest:  # v2
        for c in manifest.get("sequences", [{}])[0].get("canvases", []):
            res = (c.get("images") or [{}])[0].get("resource", {})
            svc = res.get("service", {})
            svc = svc[0] if isinstance(svc, list) and svc else svc
            out.append({"label": _label(c.get("label")), "id": c.get("@id"),
                        "service": (svc or {}).get("@id") or (svc or {}).get("id"),
                        "image": res.get("@id")})
    else:  # v3
        for c in manifest.get("items", []):
            body = {}
            try:
                body = c["items"][0]["items"][0]["body"]
            except (KeyError, IndexError, TypeError):
                pass
            svc = body.get("service") or []
            svc = svc[0] if isinstance(svc, list) and svc else svc
            out.append({"label": _label(c.get("label")), "id": c.get("id"),
                        "service": (svc or {}).get("id") or (svc or {}).get("@id"),
                        "image": body.get("id")})
    return out


def manifest_ranges(manifest: dict, canvases: list[dict]) -> list[dict]:
    """Table of contents from `structures`: [{label, first, last}] with canvas labels."""
    by_id = {c["id"]: c["label"] for c in canvases}
    out = []
    for r in manifest.get("structures", []):
        ids = r.get("canvases") or [i.get("id") for i in r.get("items", []) if isinstance(i, dict)]
        ids = [i for i in ids if i in by_id]
        out.append({"label": _label(r.get("label")),
                    "first": by_id.get(ids[0]) if ids else None,
                    "last": by_id.get(ids[-1]) if ids else None})
    return out


def probe_manifest(url: str) -> dict:
    try:
        r = httpx.get(url, headers=UA, timeout=60.0, follow_redirects=True)
        r.raise_for_status()
        m = r.json()
    except Exception as e:  # noqa: BLE001
        return {"url": url, "ok": False, "error": str(e)[:200]}
    canv = manifest_canvases(m)
    meta = m.get("metadata", [])
    return {
        "url": url, "ok": True,
        "version": 2 if "sequences" in m else 3,
        "label": _label(m.get("label")),
        "metadata": [{"label": _label(x.get("label")), "value": _label(x.get("value"))[:300]} for x in meta][:30],
        "canvas_count": len(canv),
        "canvas_labels_sample": [c["label"] for c in canv[:15]] + (["…"] if len(canv) > 30 else []) +
                                [c["label"] for c in canv[-15:]] if len(canv) > 30 else [c["label"] for c in canv],
        "ranges": manifest_ranges(m, canv)[:80],
    }


def probe_url(url: str) -> dict:
    try:
        r = httpx.get(url, headers={**UA, "Range": "bytes=0-1023"}, timeout=30.0, follow_redirects=True)
        return {"url": url, "status": r.status_code, "content_type": r.headers.get("content-type", "")}
    except Exception as e:  # noqa: BLE001
        return {"url": url, "status": None, "error": str(e)[:200]}


STOP = {"the", "of", "in", "and", "a", "an", "from", "to", "for", "with", "codex", "manuscript", "ms", "mss",
        "folio", "folios", "page", "pages", "edition", "letter", "text", "book", "scroll", "fragment", "on",
        "critical", "make", "edit", "transcribe", "by"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "archive", "lxx_rahlfs_1935"}
TEXT_EXT = {".json", ".txt", ".md", ".xml", ".csv", ".docx", ".tsv"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".jp2", ".pdf"}


def search_terms(*texts: str) -> list[str]:
    toks = []
    for t in texts:
        for w in re.findall(r"[\w]+", (t or "").lower()):
            if len(w) >= 3 and w not in STOP and w not in toks:
                toks.append(w)
    return toks


def search_local(terms: list[str], roots: list[Path], limit: int = 80) -> list[dict]:
    """Files whose path mentions a request term (case-insensitive): candidate witnesses/images."""
    hits = []
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if any(part in SKIP_DIRS for part in p.parts) or not p.is_file():
                continue
            if p.suffix.lower() not in TEXT_EXT | IMG_EXT:
                continue
            rel = str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p)
            low = rel.lower()
            score = sum(1 for t in terms if t in low)
            if score:
                hits.append({"path": rel, "bytes": p.stat().st_size, "score": score,
                             "kind": "image" if p.suffix.lower() in IMG_EXT else "text",
                             "head": _head(p) if p.suffix.lower() in TEXT_EXT - {".docx"} else None})
    hits.sort(key=lambda h: (-h["score"], h["path"]))
    return hits[:limit]


def _head(p: Path, n: int = 240) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")[:n]
    except Exception:  # noqa: BLE001
        return ""


def gather_evidence(request: str, hints: dict, search_roots: list[Path] | None = None) -> dict:
    ev: dict = {"request": request, "hints": {k: v for k, v in hints.items() if v}}
    if hints.get("manifest"):
        ev["manifest"] = probe_manifest(hints["manifest"])
    for u in hints.get("urls") or []:
        ev.setdefault("urls", []).append(probe_url(u))
    terms = search_terms(request, hints.get("work", ""), hints.get("witness", ""))
    roots = search_roots or [REPO / "Research", REPO / "transcription", REPO / "editio-bench" / "data"]
    ev["search_terms"] = terms
    ev["local_files"] = search_local(terms, roots)
    # Top-level repo files (not recursive: the repo root is large).
    top = [{"path": p.name, "bytes": p.stat().st_size, "kind": "image" if p.suffix.lower() in IMG_EXT else "text",
            "head": _head(p) if p.suffix.lower() in TEXT_EXT - {".docx"} else None}
           for p in REPO.iterdir() if p.is_file() and p.suffix.lower() in TEXT_EXT | IMG_EXT
           and any(t in p.name.lower() for t in terms)]
    ev["local_files"] += top[:30]
    return ev


# ---------------------------------------------------------------------------
# LLM fill + validation
# ---------------------------------------------------------------------------
def draft_profile(model: str, request: str, evidence: dict, web: bool = False) -> dict:
    user = (
        f"REQUEST: {request}\n\n"
        f"EVIDENCE (machine-gathered; the only source of URLs and paths you may use):\n"
        f"{json.dumps(evidence, ensure_ascii=False, indent=1)[:60000]}\n\n"
        f"ENUM WHITELISTS (choose only these values):\n{json.dumps(ENUMS, ensure_ascii=False)}\n\n"
        f"CONVENTIONS available: {json.dumps({k: v.splitlines()[0] for k, v in CONVENTION_RULES.items()}, ensure_ascii=False)}\n\n"
        "Guidance:\n"
        "- reference_system.pattern is a Python regex matching ONE reference exactly as you will write "
        "units (e.g. ^\\d+:\\d+$ for chapter:verse, ^f\\d+[ivx]*(?:\\+\\d+)?:\\d+$ for DSS fragment:line, "
        "^\\d+$ for paragraph numbers). scope_start/scope_end bound the requested passage.\n"
        "- anchors: the codicological features that should be checked on the images before transcription "
        "(e.g. titulus/subscriptio for a biblical book, date_line/salutation/signature for a letter).\n"
        "- witnesses: comparison texts present in the evidence files, with the matching `format`. "
        "Put the witness being edited in `witness`, not in `witnesses`.\n"
        "- existing_transcriptions: any evidence file that already transcribes THIS witness.\n"
        "- translation.needed is false when the text is already in the reader's language (English).\n"
        "- commentary.sources: `biblindex` only for biblical/deuterocanonical/pseudepigraphal works, "
        "with `path` set if a BiblIndex export is in the evidence; letters and documents use wikidata/"
        "viaf/geonames for people and places.\n"
        "- typesetting.template: facing_critical when there is a translation; diplomatic_document otherwise.\n\n"
        f"SCHEMA (return exactly these keys):\n{json.dumps(SCHEMA_SKELETON, ensure_ascii=False, indent=1)}"
    )
    extra = {"plugins": [{"id": "web", "max_results": 5}]} if web else None
    return call_json(model, INTAKE_SYSTEM, user, stage="intake", max_tokens=8192, extra=extra)


def _enum_errors(profile: dict) -> list[str]:
    errs = []

    def chk(path: str, val, key: str | None = None):
        allowed = ENUMS[key or path]
        if val is None:
            return
        for v in (val if isinstance(val, list) else [val]):
            if v not in allowed:
                errs.append(f"{path}: {v!r} not in {allowed}")

    w = profile.get("work", {})
    chk("genre", w.get("genre"))
    chk("traditions", w.get("traditions"))
    for i, lang in enumerate(profile.get("languages", [])):
        chk(f"languages[{i}].script", lang.get("script"), "script")
        chk(f"languages[{i}].direction", lang.get("direction"), "direction")
    chk("witness.medium", profile.get("witness", {}).get("medium"), "medium")
    chk("witness.hand", profile.get("witness", {}).get("hand"), "hand")
    chk("images.kind", profile.get("images", {}).get("kind"))
    chk("reference.unit", profile.get("reference_system", {}).get("unit"))
    chk("anchors", profile.get("anchors"))
    chk("conventions", profile.get("conventions"))
    chk("normalization", profile.get("normalization"))
    chk("apparatus_style", profile.get("apparatus_style"))
    for i, w2 in enumerate(profile.get("witnesses", [])):
        chk(f"witnesses[{i}].format", w2.get("format"), "witness.format")
    for i, s in enumerate(profile.get("commentary", {}).get("sources", [])):
        chk(f"commentary.sources[{i}].kind", s.get("kind"), "commentary.sources")
    chk("typesetting.template", profile.get("typesetting", {}).get("template"))
    return errs


def _resolve(path: str | None) -> Path | None:
    if not path:
        return None
    p = Path(path)
    return p if p.is_absolute() else REPO / p


def validate_profile(profile: dict, probe: bool = True) -> dict:
    """Fill code-owned fields and return {"errors": [...], "warnings": [...]} (also stored in the profile)."""
    errors = _enum_errors(profile)
    warnings: list[str] = []
    profile.setdefault("editor", dict(DEFAULT_EDITOR))
    profile.setdefault("profile_version", 1)
    profile.setdefault("confirmed", False)

    if not profile.get("work", {}).get("title"):
        errors.append("work.title missing")
    wit = profile.get("witness", {})
    if not wit.get("name") or not wit.get("siglum"):
        errors.append("witness.name / witness.siglum missing")
    if not any(lang.get("role") == "main" for lang in profile.get("languages", [])):
        errors.append("languages: no main language")
    for lang in profile.get("languages", []):
        exp = "rtl" if lang.get("script") in RTL_SCRIPTS else "ltr"
        if lang.get("script") != "other" and lang.get("direction") != exp:
            warnings.append(f"languages: {lang.get('name')} script {lang.get('script')} usually {exp}; set to {exp}")
            lang["direction"] = exp

    # Reference system
    rs = profile.get("reference_system", {})
    try:
        pat = re.compile(rs.get("pattern") or "")
        if not rs.get("pattern"):
            errors.append("reference_system.pattern missing")
        for k in ("example", "scope_start", "scope_end"):
            if rs.get(k) and not pat.fullmatch(rs[k]):
                errors.append(f"reference_system.{k} {rs[k]!r} does not match pattern {rs['pattern']!r}")
    except re.error as e:
        errors.append(f"reference_system.pattern invalid regex: {e}")

    # Images
    im = profile.get("images", {})
    kind = im.get("kind")
    pages = im.get("pages") or []
    if kind == "iiif_manifest":
        if not im.get("manifest"):
            errors.append("images.kind iiif_manifest but images.manifest is null")
        elif probe:
            m = probe_manifest(im["manifest"])
            if not m.get("ok"):
                errors.append(f"manifest does not resolve: {m.get('error')}")
            elif pages:
                labels = set()
                try:
                    labels = {c["label"] for c in manifest_canvases(httpx.get(im["manifest"], headers=UA, timeout=60.0,
                                                                              follow_redirects=True).json())}
                except Exception:  # noqa: BLE001
                    pass
                missing = [p for p in pages if labels and p not in labels]
                if missing:
                    errors.append(f"images.pages not in manifest canvases: {missing}")
    elif kind == "direct_jpg":
        if not im.get("url_template"):
            errors.append("images.kind direct_jpg needs images.url_template")
        if not pages:
            errors.append("images.pages required for direct_jpg")
        elif probe:
            u = image_url_for(profile, pages[0])
            r = probe_url(u)
            if r.get("status") not in (200, 206) or "image" not in r.get("content_type", ""):
                errors.append(f"first page image does not resolve as an image: {r}")
    elif kind == "tile_server":
        for k in ("dimension_url", "tile_template"):
            if not im.get(k):
                errors.append(f"images.kind tile_server needs images.{k}")
        if not pages:
            errors.append("images.pages required for tile_server")
    elif kind == "local":
        d = _resolve(im.get("local_dir"))
        if not d or not d.is_dir():
            errors.append(f"images.local_dir not a directory: {im.get('local_dir')}")
        elif not pages:
            errors.append("images.pages required for local images")
        else:
            for p in pages:
                if not local_image_for(profile, p):
                    errors.append(f"no local image for page {p!r} in {d}")
    elif kind == "pdf":
        if not im.get("pdf"):
            errors.append("images.kind pdf needs images.pdf")
        if not pages:
            errors.append("images.pages required for pdf")
    elif kind == "web_canvas":
        warnings.append("images.kind web_canvas: capture the page images in a browser into a local folder, "
                        "then set kind=local and local_dir")
    elif kind == "none":
        errors.append("no images: the pipeline needs page images (or set images.kind)")

    # Witnesses actually obtained
    for w2 in profile.get("witnesses", []):
        p = _resolve(w2.get("path"))
        w2["obtained"] = False
        if not p or not p.exists():
            warnings.append(f"witness {w2.get('siglum')}: file not found ({w2.get('path')}); excluded from collation")
            continue
        try:
            units = load_witness_units(w2, profile)
            w2["obtained"] = bool(units)
            w2["unit_count"] = len(units)
            if not units:
                warnings.append(f"witness {w2.get('siglum')}: no units parsed as {w2.get('format')}; excluded")
        except Exception as e:  # noqa: BLE001
            warnings.append(f"witness {w2.get('siglum')}: cannot parse as {w2.get('format')}: {e}; excluded")
    sig = [w2.get("siglum") for w2 in profile.get("witnesses", [])] + [wit.get("siglum")]
    dupes = {s for s in sig if s and sig.count(s) > 1}
    if dupes:
        errors.append(f"duplicate sigla: {sorted(dupes)}")

    # Commentary sources
    trads = set(profile.get("work", {}).get("traditions") or [])
    for s in profile.get("commentary", {}).get("sources", []):
        if s.get("kind") == "biblindex" and not trads & BIBLINDEX_TRADITIONS:
            warnings.append("commentary: BiblIndex listed for a non-biblical work; it will be ignored")
            s["usable"] = False
            continue
        p = _resolve(s.get("path"))
        s["usable"] = bool(p and p.exists())
        if s.get("path") and not s["usable"]:
            warnings.append(f"commentary source {s.get('kind')}: file not found ({s.get('path')})")

    tr = profile.setdefault("translation", {"needed": False})
    if tr.get("needed") and not tr.get("target_language"):
        tr["target_language"] = "English"
    tmpl = profile.setdefault("typesetting", {}).get("template")
    if tmpl == "facing_critical" and not tr.get("needed"):
        warnings.append("typesetting: facing_critical without a translation; the recto carries reception notes if any, "
                        "otherwise text and apparatus are set continuously")

    profile["validation"] = {"errors": errors, "warnings": warnings,
                             "checked": _dt.datetime.now().isoformat(timespec="seconds")}
    return profile["validation"]


# ---------------------------------------------------------------------------
# Image helpers used by validation and acquisition
# ---------------------------------------------------------------------------
def image_url_for(profile: dict, label: str) -> str:
    im = profile["images"]
    f = (im.get("page_map") or {}).get(label, label)
    return im["url_template"].format(label=label, file=f)


def local_image_for(profile: dict, label: str) -> Path | None:
    im = profile["images"]
    d = _resolve(im.get("local_dir"))
    if not d:
        return None
    f = (im.get("page_map") or {}).get(label)
    if f and (d / f).exists():
        return d / f
    for ext in (".jpg", ".jpeg", ".png", ".tif", ".tiff"):
        if (d / f"{label}{ext}").exists():
            return d / f"{label}{ext}"
    return None


# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
def _numeric_example(rs: dict) -> tuple[int, str] | None:
    ex = rs.get("example") or ""
    if re.fullmatch(r"\d+(?:[^\d\s]\d+)*", ex):
        nums = re.findall(r"\d+", ex)
        seps = re.findall(r"[^\d]", ex)
        return len(nums), (seps[0] if seps else "")
    return None


def canon_ref(raw: str, profile: dict) -> str | None:
    """Map a raw unit key ("1", "Obad.1.1", "4Q530 f1i:2") to the profile's reference form, or None."""
    rs = profile.get("reference_system", {})
    pattern = rs.get("pattern") or ""
    s = str(raw).strip()
    if not pattern:
        return None
    if re.fullmatch(pattern, s):
        return s
    ne = _numeric_example(rs)
    if ne:
        n, sep = ne
        nums = re.findall(r"\d+", s)
        if not nums:
            return None
        if len(nums) >= n:
            nums = nums[-n:]
        else:
            pad = re.findall(r"\d+", rs.get("scope_start") or rs.get("example") or "")
            nums = pad[: n - len(nums)] + nums
        cand = sep.join(str(int(x)) for x in nums)
        if re.fullmatch(pattern, cand):
            return cand
        return None
    # Non-numeric systems (e.g. DSS "f1i:2"): find the reference inside a longer key ("4Q530 f1i:2").
    inner = pattern.lstrip("^").rstrip("$")
    for m in re.finditer(inner, s):
        if re.fullmatch(pattern, m.group(0)):
            return m.group(0)
    return None


def ref_key(ref: str) -> tuple:
    """Natural sort key: digits compare as numbers, other runs as text."""
    return tuple((0, int(t)) if t.isdigit() else (1, t) for t in re.findall(r"\d+|[^\d]+", str(ref)))


def in_scope(ref: str, profile: dict) -> bool:
    rs = profile.get("reference_system", {})
    k = ref_key(ref)
    if rs.get("scope_start") and k < ref_key(rs["scope_start"]):
        return False
    if rs.get("scope_end") and k > ref_key(rs["scope_end"]):
        return False
    return True


# ---------------------------------------------------------------------------
# Witness loaders: every format returns {canonical_ref: text}
# ---------------------------------------------------------------------------
def load_witness_units(w: dict, profile: dict) -> dict[str, str]:
    p = _resolve(w.get("path"))
    fmt = w.get("format")
    raw: dict[str, str] = {}
    if fmt == "units_json":
        d = json.loads(p.read_text(encoding="utf-8"))
        d = d.get("units") or d.get("verses") or d if isinstance(d, dict) else d
        if isinstance(d, list):
            d = {str(x.get("ref") or x.get("verse") or i): x.get("text", "") for i, x in enumerate(d)}
        raw = {k: v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for k, v in d.items()}
    elif fmt == "rahlfs_tokens":
        d = json.loads(p.read_text(encoding="utf-8"))
        raw = {k: " ".join(t.get("form", "") for t in toks) for k, toks in d.get("verses", {}).items()}
    elif fmt == "logos_wordbyword":
        d = json.loads(p.read_text(encoding="utf-8"))
        for item in d:
            words = []
            for sec in item.get("data", {}).get("sections", []):
                for v in sec.get("content", {}).get("wordByWord", {}).get("verses", []):
                    words += [g.get("text", "") for g in v.get("wordGroups", [])]
            raw[item.get("verse", "")] = " ".join(words)
    elif fmt in ("line_text", "plain_text", "docx"):
        if fmt == "docx":
            from docx import Document  # python-docx
            text = "\n".join(par.text for par in Document(str(p)).paragraphs)
        else:
            text = p.read_text(encoding="utf-8", errors="replace")
        if fmt == "plain_text":
            return {"*": text}
        for line in text.splitlines():
            parts = re.split(r"\t|\s{2,}", line.strip(), maxsplit=1)
            if len(parts) == 2:
                raw[parts[0]] = parts[1].strip()
        if not raw and text.strip():
            return {"*": text}
    out: dict[str, str] = {}
    for k, v in raw.items():
        ck = canon_ref(k, profile)
        if ck:
            out[ck] = (out.get(ck, "") + " " + v).strip() if ck in out else v
    return out


def obtained_witnesses(profile: dict) -> list[dict]:
    return [w for w in profile.get("witnesses", []) if w.get("obtained")]


def allowed_sigla(profile: dict) -> list[str]:
    return [profile["witness"]["siglum"]] + [w["siglum"] for w in obtained_witnesses(profile)]


def _bare(text: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", text) if not unicodedata.combining(ch))


def uncollated_matcher(profile: dict, removed_sigla: list[dict] | None = None, prose: bool = False):
    """Predicate: does a text cite a witness that was not supplied (a candidate by siglum or name, or a
    siglum the collation guard removed)? Sigla of four or more letters also match as prefixes
    (Vulg -> Vulgate); diacritics are ignored. prose=True skips one-letter sigla, which read as words
    ("Scribe A") in running text. Returns None when there is nothing to look for."""
    allowed = set(allowed_sigla(profile))
    sigla = {(r.get("siglum") or "").split()[0] for r in removed_sigla or [] if (r.get("siglum") or "").strip()}
    sigla |= {c["siglum"] for c in profile.get("witness_candidates", []) if c.get("siglum")}
    sigla -= allowed
    if prose:
        sigla = {x for x in sigla if len(x) > 1}
    # A candidate's name counts by its first distinctive word (Targum, Vaticanus, Murabbaʿat).
    generic = set(re.findall(r"\w+", f"{profile['witness'].get('name', '')} {profile['work'].get('title', '')}"))
    names = set()
    for c in profile.get("witness_candidates", []):
        if c.get("siglum") in allowed:
            continue
        word = next((w for w in re.findall(r"\w+", _bare(c.get("name") or ""))
                     if len(w) >= 5 and w[0].isupper() and w not in generic), None)
        if word:
            names.add(word)
    alts = [re.escape(_bare(t)) + ("" if len(t) >= 4 else r"(?!\w)") for t in sorted(sigla, key=len, reverse=True)]
    alts += [re.escape(n) + r"(?!\w)" for n in sorted(names, key=len, reverse=True)]
    if not alts:
        return None
    pat = re.compile(r"(?<!\w)(?:" + "|".join(alts) + ")")
    return lambda text: bool(pat.search(_bare(text or "")))


# ---------------------------------------------------------------------------
# Prompt material derived from the profile
# ---------------------------------------------------------------------------
def main_languages(profile: dict) -> list[dict]:
    return [lang for lang in profile.get("languages", []) if lang.get("role") == "main"] or profile.get("languages", [])


def lang_phrase(profile: dict) -> str:
    return ", ".join(f"{lang['name']} in {SCRIPT_NAMES.get(lang.get('script'), 'script')}"
                     for lang in main_languages(profile))


def witness_phrase(profile: dict) -> str:
    w = profile["witness"]
    bits = [w["name"]]
    if w.get("shelfmark"):
        bits.append(w["shelfmark"])
    if w.get("date"):
        bits.append(w["date"])
    return ", ".join(bits)


def corpus_guards(profile: dict) -> list[str]:
    g = []
    work = profile.get("work", {})
    if work.get("original_language_extant") is False:
        g.append(f"{work['title']} has no extant text in its original language: do not retrovert, "
                 "reconstruct or cite an original-language text.")
    g.append("Cite only these witnesses, whose text has been supplied: " + ", ".join(allowed_sigla(profile)) +
             ". Do not cite any other manuscript, version or edition.")
    return g


def system_prompt(profile: dict) -> str:
    w = profile["witness"]
    work = profile["work"]
    hand = w.get("hand")
    medium = w.get("medium")
    desc = ", ".join(x for x in (f"{hand} hand" if hand and hand != "other" else "",
                                 medium if medium and medium != "other" else "") if x)
    return (
        "You are an expert textual scholar, palaeographer and digital editor preparing a scholarly edition of "
        f"{work['title']} ({work.get('genre', 'text').replace('_', ' ')}) as preserved in {witness_phrase(profile)}"
        f"{' (' + desc + ')' if desc else ''}. The text is in {lang_phrase(profile)}. "
        "Preserve the witness's readings exactly; never harmonize to another witness or a standard edition, "
        "never extrapolate beyond what is visible or supplied, never confabulate readings, witnesses or "
        "references. " + " ".join(corpus_guards(profile)) +
        " Output publication-grade scholarly text with no chat preamble."
    )


def bundle_paths(profile_path: Path | None, profile: dict) -> dict[str, Path]:
    """Run directories keyed off the work and witness names (unchanged layout: Research/<work>/<witness>/...)."""
    root = REPO / "Research" / _safe(profile["work"]["title"]) / _safe(profile["witness"]["name"])
    return {"root": root, "pages": root / "page", "scratch": root / "scratch",
            "output": root / "pipeline_output", "monograph": root / "monograph"}


def _safe(s: str) -> str:
    return re.sub(r"[\\/:*?\"<>|]+", "_", s).strip()


def load_profile(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_profile(profile: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def run_intake(request: str, hints: dict, model: str, out: Path | None = None, web: bool = False,
               search_roots: list[Path] | None = None) -> tuple[dict, Path]:
    evidence = gather_evidence(request, hints, search_roots)
    profile = draft_profile(model, request, evidence, web=web)
    profile["request"] = request
    profile["created"] = _dt.date.today().isoformat()
    profile["confirmed"] = False
    validate_profile(profile)
    out = out or bundle_paths(None, profile)["root"] / "source_profile.json"
    save_profile(profile, out)
    save_profile(evidence, out.with_name("source_evidence.json"))
    return profile, out


def report(profile: dict) -> str:
    v = profile.get("validation", {})
    w = profile.get("witness", {})
    lines = [
        f"Work: {profile.get('work', {}).get('title')} [{profile.get('work', {}).get('genre')}]",
        f"Witness: {w.get('name')} ({w.get('siglum')}) {w.get('shelfmark') or ''} {w.get('date') or ''}",
        f"Languages: {lang_phrase(profile)}",
        f"Images: {profile.get('images', {}).get('kind')} pages={profile.get('images', {}).get('pages')}",
        f"Reference: {profile.get('reference_system', {}).get('unit')} "
        f"{profile.get('reference_system', {}).get('scope_start')}–{profile.get('reference_system', {}).get('scope_end')}",
        f"Conventions: {profile.get('conventions')} | normalization: {profile.get('normalization')}",
        f"Collation witnesses obtained: {[x['siglum'] for x in obtained_witnesses(profile)]}",
        f"Candidates (not used): {[x.get('siglum') for x in profile.get('witness_candidates', [])]}",
        f"Existing transcriptions: {[x.get('location') for x in profile.get('existing_transcriptions', [])]}",
        f"Translation: {profile.get('translation')}",
        f"Template: {profile.get('typesetting', {}).get('template')}",
    ]
    for e in v.get("errors", []):
        lines.append(f"  ERROR: {e}")
    for wn in v.get("warnings", []):
        lines.append(f"  warning: {wn}")
    for u in profile.get("unknowns", []):
        lines.append(f"  unknown: {u}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("intake")
    a.add_argument("--request", required=True)
    a.add_argument("--work")
    a.add_argument("--witness")
    a.add_argument("--manifest")
    a.add_argument("--url", action="append", default=[])
    a.add_argument("--search-dir", action="append", default=[])
    a.add_argument("--out")
    a.add_argument("--model", default="google/gemini-3.8-flash")
    a.add_argument("--web", action="store_true", help="let the intake model search the web (OpenRouter web plugin)")
    v = sub.add_parser("validate")
    v.add_argument("path")
    v.add_argument("--no-probe", action="store_true")
    args = ap.parse_args()

    if args.cmd == "intake":
        hints = {"work": args.work, "witness": args.witness, "manifest": args.manifest, "urls": args.url}
        roots = [Path(d).resolve() for d in args.search_dir] or None
        profile, out = run_intake(args.request, hints, args.model, Path(args.out) if args.out else None,
                                  web=args.web, search_roots=roots)
        print(report(profile))
        print(f"\nProfile written to {out}\nReview it, set \"confirmed\": true, then run the pipeline with --profile.")
    else:
        p = load_profile(Path(args.path))
        validate_profile(p, probe=not args.no_probe)
        save_profile(p, Path(args.path))
        print(report(p))
        sys.exit(1 if p["validation"]["errors"] else 0)


if __name__ == "__main__":
    main()
