#!/usr/bin/env python3
"""build_universal_monograph.py

Profile-driven monograph compiler for the Autonomous Critical Edition Pipeline. Everything
printed about the witness, the comparison witnesses, the anchors and the sources comes from
the source profile and the pipeline's outputs; a section with no data behind it is left out
rather than filled with boilerplate.

Templates (profile typesetting.template):
  facing_critical      text + apparatus on the verso, translation + reception on the recto;
  diplomatic_document  line-by-line diplomatic transcription per page, then the reading text.

Invariants (AGENTS.md, LEDGER settled decisions):
  Crown Octavo 450 x 666 pt (inner 50, outer 40); LuaLaTeX + HarfBuzz fallback; facing spreads
  begin on a verso (\\checkoddpage \\ifoddpage \\mbox{} \\clearpage \\fi); primitive hangparas
  (no hanging package); no verbatim; LLM sub-documents sanitized; universal shims.

Usage:
  python scripts/build_universal_monograph.py --profile Research/<work>/<witness>/source_profile.json
"""
from __future__ import annotations

import re
import sys
import json
import argparse
import datetime as _dt
import subprocess
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edition_tex import escape_text, strip_markup, font_preamble, RTL_SCRIPTS  # noqa: E402
from edition_profile import (  # noqa: E402
    DEFAULT_EDITOR, BIBLINDEX_TRADITIONS, SCRIPT_NAMES, load_profile, bundle_paths, canon_ref, ref_key,
    obtained_witnesses, uncollated_matcher, main_languages, _resolve, _safe,
)
from format_apparatus_deterministic import format_entry, default_order  # noqa: E402

# Editorial signs printed in the conspectus, per transcription convention.
EDITORIAL_SIGNS = {
    "djd": [("א֯", "very probable reading"), ("א̇", "uncertain reading"), ("◌", "trace of an unidentified letter"),
            ("[ ]", "lacuna"), ("{ }", "scribal deletion"), ("^ ^", "supralinear addition"), ("vacat", "blank space")],
    "leiden": [("[abc]", "lost and restored"), ("[...]", "lost, not restored"), ("ạ", "damaged letter"),
               ("(abc)", "abbreviation expanded"), ("<abc>", "editorial addition"), ("{abc}", "superfluous"),
               ("⟦abc⟧", "erased by the scribe"), ("\\abc/", "interlinear addition"), ("vac.", "blank space")],
    "diplomatic_uncial": [("ϲ", "lunate sigma as written"), ("◌̅", "overline (nomina sacra, numerals)"),
                          ("<add>", "correction added"), ("<del>", "correction deleted")],
    "diplomatic_masoretic": [("פ", "open section (petuḥah)"), ("ס", "closed section (setumah)"),
                             ("׃", "sof pasuq")],
    "semi_diplomatic_early_modern": [("(abc)", "brevigraph or tilde expanded"), ("ſ", "long s as printed")],
    "diplomatic_modern_manuscript": [("<del>", "deleted by the writer"), ("<add>", "inserted by the writer"),
                                     ("[illegible]", "illegible word"), ("[word?]", "doubtful reading")],
    "typescript_transcription": [("<del>", "typed-over strikeout"), ("<add>", "handwritten annotation")],
}

# Standard handbooks, keyed by tradition. Only entries that apply to every text of the tradition.
REFERENCE_SHELF = {
    "hebrew_bible": [
        "Barthélemy, Dominique. \\textit{Critique textuelle de l'Ancien Testament}. 3 vols. OBO 50. Fribourg: Éditions Universitaires, 1982–1992.",
        "Gesenius, Wilhelm, and Emil Kautzsch. \\textit{Gesenius' Hebrew Grammar}. Translated by A. E. Cowley. 2nd ed. Oxford: Clarendon Press, 1910.",
        "Kahle, Paul. \\textit{Masoreten des Westens}. 2 vols. Stuttgart: Kohlhammer, 1927–1930.",
        "Tov, Emanuel. \\textit{Textual Criticism of the Hebrew Bible}. 3rd ed. Minneapolis: Fortress, 2012.",
        "Würthwein, Ernst. \\textit{The Text of the Old Testament}. 2nd ed. Grand Rapids: Eerdmans, 1995.",
        "Yeivin, Israel. \\textit{Introduction to the Tiberian Masorah}. Translated by E. J. Revell. Masoretic Studies 5. Missoula, Mont.: Scholars Press, 1980.",
    ],
    "septuagint": [
        "Jobes, Karen H., and Moisés Silva. \\textit{Invitation to the Septuagint}. 2nd ed. Grand Rapids: Baker Academic, 2015.",
        "Rahlfs, Alfred, and Robert Hanhart, eds. \\textit{Septuaginta: Id est Vetus Testamentum graece iuxta LXX interpretes}. Editio altera. Stuttgart: Deutsche Bibelgesellschaft, 2006.",
        "Tov, Emanuel. \\textit{The Text-Critical Use of the Septuagint in Biblical Research}. 3rd ed. Winona Lake, Ind.: Eisenbrauns, 2015.",
    ],
    "new_testament": [
        "Aland, Kurt, and Barbara Aland. \\textit{The Text of the New Testament}. 2nd ed. Grand Rapids: Eerdmans, 1989.",
        "Metzger, Bruce M., and Bart D. Ehrman. \\textit{The Text of the New Testament: Its Transmission, Corruption, and Restoration}. 4th ed. New York: Oxford University Press, 2005.",
    ],
    "dss": [
        "\\textit{Discoveries in the Judaean Desert}. 40 vols. Oxford: Clarendon Press, 1955–2010.",
        "Tov, Emanuel. \\textit{Scribal Practices and Approaches Reflected in the Texts Found in the Judean Desert}. STDJ 54. Leiden: Brill, 2004.",
    ],
    "pseudepigrapha": [
        "Charlesworth, James H., ed. \\textit{The Old Testament Pseudepigrapha}. 2 vols. Garden City, N.Y.: Doubleday, 1983–1985.",
    ],
    "classical": [
        "West, Martin L. \\textit{Textual Criticism and Editorial Technique Applicable to Greek and Latin Texts}. Stuttgart: Teubner, 1973.",
    ],
    "medieval": [
        "Clemens, Raymond, and Timothy Graham. \\textit{Introduction to Manuscript Studies}. Ithaca: Cornell University Press, 2007.",
    ],
    "early_modern": [
        "Gaskell, Philip. \\textit{A New Introduction to Bibliography}. Oxford: Clarendon Press, 1972.",
    ],
    "modern": [
        "Tanselle, G. Thomas. ``The Editing of Historical Documents.'' \\textit{Studies in Bibliography} 31 (1978): 1–56.",
    ],
}

PAGE_BUDGET_PT = 470.0  # usable body height per spread page after the heading (text height ≈ 532 pt)


# =====================================================================
# Loading
# =====================================================================
def _json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _units_of(page: dict, profile: dict) -> dict[str, str]:
    out = {}
    for k, v in (page.get("units") or page.get("verses") or {}).items():
        ck = canon_ref(k, profile)
        if ck:
            out[ck] = (out[ck] + " " + v).strip() if ck in out else v
    return out


def load_run(profile: dict, out_dir: Path) -> dict:
    pages = {p.stem[len("page_"):-len("_normalized")]: _json(p) for p in sorted(out_dir.glob("page_*_normalized.json"))}
    base = _json(out_dir / "stitched_units.json")
    if not base:
        base = {}
        for lbl in pages:
            for k, v in _units_of(pages[lbl], profile).items():
                base[k] = (base[k] + " " + v).strip() if k in base else v
    base = dict(sorted(base.items(), key=lambda kv: ref_key(kv[0])))
    page_refs = {lbl: list(_units_of(pg, profile)) for lbl, pg in pages.items()}

    tr = _json(out_dir / "translation.json")
    if tr is None and (out_dir / "english_translation.json").exists():  # legacy {ref: text}
        legacy = _json(out_dir / "english_translation.json")
        tr = {"target_language": "English", "style": "literal",
              "units": {canon_ref(k, profile): v for k, v in legacy.items() if canon_ref(k, profile)}}

    anchors = _json(out_dir / "anchor_audit.json")
    if anchors is None and (out_dir / "titulus_audit.json").exists():
        anchors = legacy_anchors(_json(out_dir / "titulus_audit.json"))

    diplomatic = {p.stem[len("page_"):-len("_2_diplomatic")]: p.read_text(encoding="utf-8")
                  for p in sorted(out_dir.glob("page_*_2_diplomatic.md"))}
    run = {
        "base": base, "page_refs": page_refs, "diplomatic": diplomatic,
        "units": _json(out_dir / "collation_units.json", []) if profile.get("apparatus_style") != "none" else [],
        "guard": _json(out_dir / "collation_guard.json"),
        "judge": _json(out_dir / "consistency_audit_report.json"),
        "review": _json(out_dir / "review_required.json"),
        "existing": _json(out_dir / "existing_transcription_check.json"),
        "anchors": anchors or {"anchors": []},
        "translation": tr or {},
        "commentary": sanitize_subdocument((out_dir / "commentary_formatted.tex").read_text(encoding="utf-8"))
        if (out_dir / "commentary_formatted.tex").exists() else "",
        "quotations": biblindex(profile),
    }
    run["commentary_flags"] = commentary_flags(profile, run["commentary"], run["guard"])
    return run


def commentary_flags(profile: dict, tex: str, guard: dict | None) -> list[str]:
    """Commentary sentences that argue from witnesses never supplied to the collation (shown in the appendix)."""
    cites = uncollated_matcher(profile, (guard or {}).get("removed_sigla"), prose=True)
    if not cites or not tex:
        return []
    plain = re.sub(r"\\(?:begin|end)\{[^}]*\}|\\[a-zA-Z]+\*?|[{}]", " ", tex)
    # Sentence ends: punctuation, space, capital (so "v. 4" and "ca. 85" do not split).
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n\s*\n", plain)
    return [re.sub(r"\s+", " ", x).strip() for x in sents if cites(x)]


def legacy_anchors(t: dict) -> dict:
    """Old titulus_audit.json -> anchor_audit form (only fields that are transcriptions)."""
    rows = []
    for key, typ in (("heading_transcription", "titulus"), ("line1_incipit", "incipit"), ("subscriptio", "subscriptio")):
        if t.get(key):
            rows.append({"type": typ, "present": True, "transcription": t[key]})
    return {"anchors": rows, "palaeographical_notes": t.get("palaeographical_notes", ""), "legacy": True}


def biblindex(profile: dict) -> list[dict]:
    if not set(profile["work"].get("traditions") or []) & BIBLINDEX_TRADITIONS:
        return []
    for s in profile.get("commentary", {}).get("sources", []):
        p = _resolve(s.get("path"))
        if s.get("kind") == "biblindex" and p and p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            q = d.get("quotations", []) if isinstance(d, dict) else d
            for row in q:
                row["_ref"] = canon_ref(re.sub(r"^\[.*?\]\s*", "", row.get("Biblical reference", "")), profile)
            return q
    return []


def biblindex_source(profile: dict) -> Path | None:
    for s in profile.get("commentary", {}).get("sources", []):
        p = _resolve(s.get("path"))
        if s.get("kind") == "biblindex" and p and p.exists():
            return p
    return None


def sanitize_subdocument(tex: str) -> str:
    """Strip standalone wrappers from LLM chapter files (AGENTS.md sub-document sanitization)."""
    if r"\begin{document}" in tex:
        tex = tex.split(r"\begin{document}", 1)[1]
    tex = tex.split(r"\end{document}", 1)[0]
    tex = re.sub(r"^```(?:latex|tex)?\s*", "", tex.strip())
    tex = re.sub(r"\s*```$", "", tex)
    tex = re.sub(r"\\(?:documentclass|usepackage)(?:\[[^\]]*\])?\{[^}]*\}", "", tex)
    tex = re.sub(r"\\begin\{abstract\}[\s\S]*?\\end\{abstract\}", "", tex)
    tex = re.sub(r"\\(?:maketitle|tableofcontents)\b", "", tex)
    tex = re.sub(r"\\(begin|end)\{(?:greek|latin|english|hebrew)\}", "", tex)
    tex = re.sub(r"\\begin\{verbatim\}([\s\S]*?)\\end\{verbatim\}", r"\\begin{quote}\1\\end{quote}", tex)
    if re.search(r"\$[^$]*\\(?:alpha|beta|gamma|delta|epsilon|kappa|lambda|mu|nu|omicron|pi|rho|sigma|tau|omega)\b", tex):
        print("  warning: commentary contains math-mode Greek; replace it with Unicode polytonic Greek")
    lines = []
    for line in tex.splitlines():
        diff = line.count("{") - line.count("}")
        if diff > 0 and not line.rstrip().endswith("\\") and not line.lstrip().startswith("%"):
            line += "}" * diff
        lines.append(line)
    return "\n".join(lines).strip()


# =====================================================================
# Script handling for the base text
# =====================================================================
def base_script(profile: dict) -> tuple[str | None, str | None]:
    """(font switch, script code) when the main language is right-to-left, else (None, code)."""
    langs = main_languages(profile)
    code = langs[0].get("script") if langs else None
    if code in RTL_SCRIPTS:
        return f"\\{RTL_SCRIPTS[code][0]}font", code
    return None, code


def num(ref: str) -> str:
    """Reference number set left-to-right even inside a right-to-left paragraph."""
    return f"\\hbox{{\\textdir TLT\\normalfont\\textbf{{\\small {escape_text(ref)}}}}}"


def text_block(units: dict[str, str], profile: dict, size: str = "{9.5pt}{14pt}") -> str:
    font, _ = base_script(profile)
    body = " ".join(f"{num(k)}\\,{escape_text(v)}" for k, v in units.items())
    if font:
        return f"{{\\fontsize{size}\\selectfont\\pardir TRT\\textdir TRT{font}\\noindent {body}\\par}}"
    return f"{{\\fontsize{size}\\selectfont\\noindent {body}\\par}}"


def _visible_len(s: str) -> int:
    return sum(1 for ch in unicodedata.normalize("NFD", s) if not unicodedata.category(ch).startswith("M"))


def _height(chars: int, per_line: int, leading: float, entries: int = 0) -> float:
    return (chars / per_line + entries) * leading


# =====================================================================
# Front matter
# =====================================================================
def title_block(profile: dict, run: dict) -> str:
    w, work = profile["witness"], profile["work"]
    ed = profile.get("editor") or DEFAULT_EDITOR
    year = (profile.get("created") or _dt.date.today().isoformat())[:4]
    kind = "A Critical Edition" if run["units"] else "A Diplomatic Edition"
    extras = [x for x, ok in (("Translation", run["translation"].get("units")),
                              ("Collation", run["units"]), ("Commentary", run["commentary"])) if ok]
    subtitle = kind + (" with " + ", ".join(extras[:-1]) + (" and " if len(extras) > 1 else "") + extras[-1]
                       if extras else "")
    shelf = ", ".join(x for x in (w.get("repository"), w.get("shelfmark"), w.get("date")) if x)
    return rf"""\begin{{titlepage}}
\begin{{center}}
\vspace*{{30pt}}
{{\Huge\textbf{{{escape_text(work['title'])}}}}}\\[10pt]
{{\Large in {escape_text(w['name'])}}}\\[10pt]
{{\normalsize {escape_text(shelf)}}}\\[28pt]
{{\normalsize\textit{{{subtitle}}}}}\\[24pt]
\rule{{0.6\textwidth}}{{0.6pt}}\\[24pt]
{{\large {escape_text(ed.get('name', ''))}}}\\[4pt]
{{\footnotesize {escape_text(ed.get('affiliation', ''))}}}
\vfill
{{\footnotesize {escape_text(ed.get('place', ''))} $\cdot$ {year}}}
\end{{center}}
\end{{titlepage}}
"""


def conspectus(profile: dict, run: dict) -> str:
    w = profile["witness"]
    rows = [f"\\textbf{{{escape_text(w['siglum'])}}}\\quad {escape_text(w['name'])}"
            + (f", {escape_text(w['shelfmark'])}" if w.get("shelfmark") else "")
            + (f" ({escape_text(w['date'])})" if w.get("date") else "") + ". Base text."]
    cited = set(default_order(run["units"], w["siglum"])) if run["units"] else set()
    for x in obtained_witnesses(profile):
        if run["units"] and x["siglum"] not in cited:
            continue
        rows.append(f"\\textbf{{{escape_text(x['siglum'])}}}\\quad {escape_text(x['name'])}"
                    + (f" [{escape_text(x.get('language', ''))}]" if x.get("language") else "") + ".")
    signs = EDITORIAL_SIGNS.get(profile.get("conventions"), [])
    out = ["\\chapter*{Conspectus Siglorum}", "\\addcontentsline{toc}{chapter}{Conspectus Siglorum}",
           "\\begin{hangparas}{2em}{1}", "\n\n".join(rows), "\\end{hangparas}"]
    if signs:
        out += ["\\section*{Editorial Signs}", "\\begin{hangparas}{2em}{1}",
                "\n\n".join(f"{escape_text(a)}\\quad {escape_text(b)}" for a, b in signs), "\\end{hangparas}"]
    return "\n".join(out)


def introduction(profile: dict, run: dict) -> str:
    w, im, work = profile["witness"], profile["images"], profile["work"]
    out = ["\\chapter{Introduction}", "\\section{The Witness}"]
    facts = [("Work", work.get("title")), ("Witness", w.get("name")), ("Repository", w.get("repository")),
             ("Shelfmark", w.get("shelfmark")), ("Date", w.get("date")), ("Material", w.get("medium")),
             ("Hand", w.get("hand")), ("Scribe or author", w.get("scribe_or_author")),
             ("Language", ", ".join(f"{lg['name']} ({SCRIPT_NAMES.get(lg.get('script'), lg.get('script'))})"
                                    for lg in profile.get("languages", [])))]
    out.append("\\begin{description}[leftmargin=7em,style=nextline,itemsep=1pt]")
    out += [f"\\item[{k}] {escape_text(str(v).replace('_', ' '))}" for k, v in facts if v and v != "other"]
    out.append("\\end{description}")
    if w.get("description"):
        out.append(escape_text(w["description"]))
    if work.get("original_language_extant") is False:
        out.append(f"\n\n{escape_text(work['title'])} is not extant in its original language; this edition "
                   "makes no use of a retroverted original.")

    out.append("\\section{Images and Records}")
    src = im.get("manifest") or im.get("url_template") or im.get("pdf") or im.get("local_dir")
    pages = run["page_refs"] or {p: [] for p in im.get("pages", [])}
    term = (w.get("page_term") or "Page").lower()
    out.append(f"The edition was made from {escape_text(str(im.get('kind', '')).replace('_', ' '))} images"
               + (f" (\\url{{{_url(src)}}})" if src and str(src).startswith("http") else
                  f" ({escape_text(Path(str(src)).name)})" if src else "")
               + (f" of {term}s {escape_text(', '.join(pages))}" if pages else "") + "."
               + (f" Rights: {escape_text(im['rights'])}." if im.get("rights") else ""))
    if profile.get("catalogue"):
        out.append("\\begin{itemize}[leftmargin=1.5em,itemsep=1pt]")
        out += [f"\\item {escape_text(c.get('description', ''))}: {_loc(c.get('location'))}" for c in profile["catalogue"]]
        out.append("\\end{itemize}")
    if profile.get("existing_transcriptions"):
        out.append("Existing transcriptions consulted:")
        out.append("\\begin{itemize}[leftmargin=1.5em,itemsep=1pt]")
        for e in profile["existing_transcriptions"]:
            line = f"\\item {escape_text(e.get('description', ''))} ({_loc(e.get('location'))}), used as {escape_text(str(e.get('use_as', '')).replace('_', ' '))}"
            chk = (run["existing"] or {}).get(e.get("location"))
            if chk and chk.get("compared"):
                line += (f"; agreement with this edition over {chk['compared']} units averages "
                         f"{chk['mean_similarity']:.0%}, with {len(chk.get('below_0.85', {}))} units below 85\\%")
            out.append(line + ".")
        out.append("\\end{itemize}")

    anchors = [a for a in run["anchors"].get("anchors", []) if a.get("transcription") or a.get("present") is False]
    if anchors:
        out.append("\\section{Anchors}")
        out.append("Each anchor was transcribed from the image before transcription of the text began.")
        out.append("\\begin{description}[leftmargin=7em,style=nextline,itemsep=2pt]")
        for a in anchors:
            val = escape_text(a["transcription"]).replace("\n", " / ") if a.get("present", True) else "\\textit{absent}"
            note = f" --- {escape_text(a['notes'])}" if a.get("notes") else ""
            out.append(f"\\item[{escape_text(a['type'].replace('_', ' ').capitalize())}] \\mbox{{}}{val}{note}")
        out.append("\\end{description}")
        if run["anchors"].get("palaeographical_notes"):
            out.append(escape_text(run["anchors"]["palaeographical_notes"]))

    rs = profile["reference_system"]
    out.append("\\section{Editorial Method}")
    out.append(
        f"Transcription follows {escape_text(str(profile.get('conventions')).replace('_', ' '))} conventions; "
        f"the reading text is normalized as follows: {escape_text(str(profile.get('normalization')).replace('_', ' '))}. "
        f"The text is divided by {escape_text(str(rs.get('unit')).replace('_', ' '))}"
        + (f" ({escape_text(rs['scope_start'])}–{escape_text(rs['scope_end'])})" if rs.get("scope_start") and rs.get("scope_end") else "")
        + ".")
    obt = obtained_witnesses(profile)
    if run["units"] and obt:
        out.append(f"\n\nThe base text is collated against {len(obt)} witness{'es' if len(obt) > 1 else ''} whose text "
                   "was supplied to the collation stage: " + "; ".join(
                       f"{escape_text(x['siglum'])} ({escape_text(x['name'])})" for x in obt) + ". No other witness is cited.")
    cands = profile.get("witness_candidates") or []
    if cands:
        out.append("\n\nWitnesses not yet obtained, and therefore not cited: " + "; ".join(
            escape_text(c.get("name") or c.get("siglum", "")) for c in cands) + ".")
    g = run["guard"]
    if g:
        out.append(f"\n\nA deterministic check removed {len(g.get('removed_sigla', []))} citation(s) of witnesses not "
                   f"supplied and dropped {len(g.get('dropped_units', []))} unit(s) with unknown references; "
                   f"{len(g.get('reading_not_in_witness', []))} cited reading(s) could not be found verbatim in their "
                   "witness and are listed in the appendix"
                   + (f"; {len(g['notes_citing_uncollated'])} apparatus note(s) arguing from witnesses not supplied "
                      "were withheld" if g.get("notes_citing_uncollated") else "") + ".")
    if run.get("commentary_flags"):
        out.append(f"\n\n{len(run['commentary_flags'])} sentence(s) of the commentary refer to witnesses not "
                   "collated for this edition; they are listed in the appendix and should be checked before publication.")
    return "\n".join(out)


def _url(u: str) -> str:
    return str(u).replace("%", "\\%").replace("#", "\\#")


def _loc(loc) -> str:
    if not loc:
        return ""
    return f"\\url{{{_url(loc)}}}" if str(loc).startswith("http") else escape_text(Path(str(loc)).name)


# =====================================================================
# Edition body
# =====================================================================
def reception_by_unit(run: dict) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for q in run["quotations"]:
        if q.get("_ref"):
            out.setdefault(q["_ref"], []).append(q)
    return out


def reception_note(ref: str, items: list[dict]) -> str:
    authors: dict[str, int] = {}
    for q in items:
        a = (q.get("Author(s)") or "Anonymous").strip()
        authors[a] = authors.get(a, 0) + 1
    top = sorted(authors.items(), key=lambda kv: -kv[1])[:4]
    return (f"\\textbf{{{escape_text(ref)}}} {len(items)} citation{'s' if len(items) != 1 else ''}: "
            + "; ".join(f"{escape_text(a)} ({n})" for a, n in top) + ".")


def facing_spreads(profile: dict, run: dict) -> str:
    base, units = run["base"], run["units"]
    sig = profile["witness"]["siglum"]
    order = [x["siglum"] for x in obtained_witnesses(profile)] or default_order(units, sig)
    positive = profile.get("apparatus_style") != "negative"
    app = {}
    for u in units:
        app.setdefault(u["unit"], []).append(format_entry(u, sig, order, positive=positive))
    trans = run["translation"].get("units", {})
    rec = reception_by_unit(run)
    rtl = base_script(profile)[0] is not None
    per_line = 60 if rtl else 68

    chunks, cur, vh, rh = [], [], 0.0, 0.0
    for ref, txt in base.items():
        v = _height(_visible_len(txt), per_line, 14) + _height(sum(len(e) for e in app.get(ref, [])), 95, 9.2, len(app.get(ref, [])))
        r = _height(len(trans.get(ref, "")), 75, 12.5) + (18 if ref in rec else 0)
        if cur and (vh + v > PAGE_BUDGET_PT or rh + r > PAGE_BUDGET_PT):
            chunks.append(cur)
            cur, vh, rh = [], 0.0, 0.0
        cur.append(ref)
        vh, rh = vh + v, rh + r
    if cur:
        chunks.append(cur)

    wname = escape_text(profile["witness"]["name"])
    tl = escape_text(run["translation"].get("target_language", "Translation"))
    out = []
    for c in chunks:
        span = escape_text(c[0] if len(c) == 1 else f"{c[0]}–{c[-1]}")
        out += ["\\clearpage", r"\checkoddpage \ifoddpage \mbox{}\thispagestyle{empty} \clearpage \fi",
                f"\\markboth{{{wname} {span}}}{{{tl} {span}}}",
                text_block({k: base[k] for k in c}, profile)]
        entries = [e for k in c for e in app.get(k, [])]
        if entries:
            out += ["\\vfill\\noindent\\rule{\\textwidth}{0.4pt}\\par\\vspace{2pt}",
                    "{\\fontsize{7.5pt}{9.2pt}\\selectfont\\begin{hangparas}{1.2em}{1}",
                    "\n\n".join(entries), "\\end{hangparas}}"]
        out.append("\\clearpage")
        if trans:
            out.append("{\\fontsize{9pt}{12.5pt}\\selectfont\\noindent " + " ".join(
                f"\\textbf{{\\small {escape_text(k)}}}\\,{escape_text(trans[k])}" for k in c if k in trans) + "\\par}")
        notes = [reception_note(k, rec[k]) for k in c if k in rec]
        if notes:
            out += ["\\vfill\\noindent\\rule{\\textwidth}{0.4pt}\\par\\vspace{2pt}",
                    "{\\fontsize{7.5pt}{9pt}\\selectfont\\noindent\\textsc{Reception} (BiblIndex)\\par",
                    "\\begin{hangparas}{1.2em}{1}", "\n\n".join(notes), "\\end{hangparas}}"]
        if not trans and not notes:
            out.append("\\mbox{}")
    return "\n".join(out)


def diplomatic_pages(profile: dict, run: dict) -> str:
    term = profile["witness"].get("page_term") or "Page"
    font, _ = base_script(profile)
    out = []
    for lbl, text in run["diplomatic"].items():
        out.append(f"\\section*{{{escape_text(term)} {escape_text(lbl)}}}")
        out.append(f"\\addcontentsline{{toc}}{{section}}{{{escape_text(term)} {escape_text(lbl)}}}")
        lines = []
        for raw in text.splitlines():
            m = re.match(r'\s*<cb n="([^"]+)"/>\s*(.*)', raw)
            if m:
                lines.append(f"\\par\\medskip\\noindent\\textsc{{column {escape_text(m.group(1))}}}\\par")
                raw = m.group(2)
                if not raw.strip():
                    continue
            m = re.match(r'\s*<lb n="([^"]+)"/>\s*(.*)', raw)
            n, body = (m.group(1), m.group(2)) if m else ("", raw)
            body = strip_markup(body).strip()
            if not body and not n:
                continue
            lines.append(f"\\noindent\\hbox to 2em{{\\hfil\\footnotesize {escape_text(n)}}}\\quad {escape_text(body)}\\par")
        block = "\n".join(lines)
        out.append(f"{{\\fontsize{{9.5pt}}{{14pt}}\\selectfont{font + ' ' if font else ''}{block}}}")
    return "\n".join(out)


def reading_text(profile: dict, run: dict) -> str:
    anchors = {a["type"]: a for a in run["anchors"].get("anchors", []) if a.get("transcription") and a.get("present", True)}
    head = next((anchors[t] for t in ("titulus", "heading") if t in anchors), None)
    tail = next((anchors[t] for t in ("subscriptio", "explicit", "colophon", "signature") if t in anchors), None)
    font, _ = base_script(profile)
    out = []
    if head:
        out.append(f"\\begin{{center}}\\large {font + ' ' if font else ''}{escape_text(head['transcription']).replace(chr(10), ' \\\\ ')}\\end{{center}}\\medskip")
    out.append(text_block(run["base"], profile, "{10pt}{15pt}"))
    if tail:
        out.append(f"\\medskip\\begin{{center}}\\small {font + ' ' if font else ''}{escape_text(tail['transcription']).replace(chr(10), ' \\\\ ')}\\end{{center}}")
    trans = run["translation"].get("units", {})
    if trans:
        out.append(f"\\section*{{Translation ({escape_text(run['translation'].get('target_language', ''))})}}")
        out.append("{\\fontsize{9.5pt}{13.5pt}\\selectfont\\noindent " + " ".join(
            f"\\textbf{{\\small {escape_text(k)}}}\\,{escape_text(v)}" for k, v in trans.items()) + "\\par}")
    return "\n".join(out)


def apparatus_chapter(profile: dict, run: dict) -> str:
    sig = profile["witness"]["siglum"]
    order = [x["siglum"] for x in obtained_witnesses(profile)] or default_order(run["units"], sig)
    positive = profile.get("apparatus_style") != "negative"
    return ("\\chapter{Critical Apparatus}\n{\\small\\begin{hangparas}{1.5em}{1}\n"
            + "\n\n".join(format_entry(u, sig, order, positive=positive) for u in run["units"])
            + "\n\\end{hangparas}}")


def reception_chapter(run: dict) -> str:
    by_author: dict[str, list[dict]] = {}
    for q in run["quotations"]:
        by_author.setdefault((q.get("Author(s)") or "Anonymous").strip(), []).append(q)
    out = ["\\chapter{Reception Index}",
           f"Quotations of and allusions to the text recorded in BiblIndex ({len(run['quotations'])} entries), by author."]
    for a, items in sorted(by_author.items()):
        out.append(f"\\subsection*{{{escape_text(a)}}}")
        out.append("{\\small\\begin{hangparas}{1.5em}{1}")
        out += [f"{escape_text(q.get('Biblical reference', ''))}: \\textit{{{escape_text(q.get('Work', ''))}}}"
                + (f", {escape_text(q['Position'])}" if q.get("Position") else "")
                + (f" [{escape_text(q.get('Type', ''))}]" if q.get("Type") else "")
                + (f" ({escape_text(q.get('Edition', ''))})" if q.get("Edition") else "") + "\n" for q in items]
        out.append("\\end{hangparas}}")
    return "\n".join(out)


def review_appendix(run: dict) -> str:
    g, review, judge = run["guard"] or {}, run["review"] or [], run["judge"] or {}
    rows = []
    for it in review:
        rows.append(f"\\item[{escape_text(it.get('stage', ''))}] {escape_text(it.get('unit', ''))}: {escape_text(it.get('problem', ''))}")
    for it in g.get("reading_not_in_witness", []):
        rows.append(f"\\item[collation] {escape_text(it['unit'])}: reading ``{escape_text(it['reading'])}'' "
                    f"not found in {escape_text(it['siglum'])}")
    for it in g.get("lemma_not_in_base", []):
        rows.append(f"\\item[collation] {escape_text(it['unit'])}: lemma ``{escape_text(it.get('lemma', ''))}'' not found "
                    "in the base text; entry withheld")
    for sent in run.get("commentary_flags", []):
        rows.append(f"\\item[commentary] cites a witness not collated for this edition: ``{escape_text(sent[:300])}''")
    for it in g.get("relabelled_units", []):
        rows.append(f"\\item[collation] entry labelled {escape_text(it['from'])} moved to {escape_text(it['to'])}, "
                    f"where its lemma ``{escape_text(it.get('lemma', ''))}'' occurs")
    for it in g.get("units_missing_from_base", []):
        rows.append(f"\\item[transcription] {escape_text(it['unit'])} is attested in {escape_text(it['attested_in'])} "
                    "but absent from the base transcription")
    if not rows and not judge:
        return ""
    out = ["\\chapter{Verification Report}"]
    if judge:
        out.append(f"Cross-stage audit: \\textbf{{{escape_text(judge.get('status', ''))}}}. {escape_text(judge.get('verdict', ''))}")
    if rows:
        out += ["\\begin{description}[leftmargin=6em,style=nextline,itemsep=1pt,font=\\normalfont\\scshape]", *rows[:200],
                "\\end{description}"]
    return "\n".join(out)


def bibliography(profile: dict, run: dict) -> str:
    entries = []
    for t in profile["work"].get("traditions") or []:
        entries += REFERENCE_SHELF.get(t, [])
    w, im = profile["witness"], profile["images"]
    src = im.get("manifest") or im.get("url_template")
    if src and str(src).startswith("http"):
        entries.append(f"{escape_text(w.get('repository') or w['name'])}. Digital images of {escape_text(w['name'])}. "
                       f"\\url{{{_url(src)}}}.")
    for c in profile.get("catalogue", []):
        entries.append(f"{escape_text(c.get('description', ''))}. {_loc(c.get('location'))}.")
    p = biblindex_source(profile)
    if run["quotations"] and p:
        acc = _dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
        entries.append("\\textit{BiblIndex: Index of Biblical Quotations in Early Christian Literature}. "
                       f"Lyon: Sources Chrétiennes (HiSoMA). \\url{{https://www.biblindex.org}}. Accessed {acc}.")
    entries = sorted(dict.fromkeys(entries), key=lambda e: re.sub(r"[\\{}`']|textit", "", e).lower())
    if not entries:
        return ""
    return ("\\chapter*{Bibliography}\n\\addcontentsline{toc}{chapter}{Bibliography}\n"
            "\\begin{hangparas}{1.5em}{1}\n" + "\n\n".join(entries) + "\n\\end{hangparas}")


# =====================================================================
# Assembly
# =====================================================================
PREAMBLE = r"""\documentclass[10pt,twoside,openright]{book}

\usepackage[paperwidth=450pt,paperheight=666pt,top=46pt,bottom=50pt,inner=50pt,outer=40pt,footskip=24pt,headheight=14pt,headsep=14pt]{geometry}
\usepackage{fontspec}
\usepackage{luacode}
\usepackage{microtype}
\usepackage{multicol}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{enumitem}
\usepackage{xcolor}
\usepackage{amsmath}
\usepackage{hyperref}
\usepackage{changepage}
\strictpagecheck

%%FONTS%%
% Universal shims for LLM-generated chapters
\providecommand{\msL}{\textbf{L}}
\providecommand{\msS}{\textbf{S}}
\providecommand{\msQ}{\textbf{Q}}
\providecommand{\msB}{\textbf{B}}
\providecommand{\msA}{\textbf{A}}
\providecommand{\msMT}{\textbf{MT}}
\providecommand{\msDSS}{\textbf{DSS}}
\providecommand{\textgk}[1]{#1}
\providecommand{\textgreek}[1]{#1}
\providecommand{\gk}[1]{#1}
\providecommand{\greek}[1]{#1}
\providecommand{\unc}[1]{\textsc{#1}}
\providecommand{\lat}[1]{\textit{#1}}
\providecommand{\lt}[1]{\textit{#1}}
\providecommand{\tl}[1]{\textit{#1}}
\providecommand{\tg}[1]{#1}
\providecommand{\mpf}[1]{\textsf{#1}}
\providecommand{\mpword}[1]{\textit{#1}}
\providecommand{\texthebrew}[1]{\hb{#1}}
\providecommand{\textbar}{|}
\newenvironment{abstract}{\begin{center}\bfseries\small Abstract\end{center}\begin{quote}\small}{\end{quote}}

% Hanging indents from TeX primitives (never \usepackage{hanging})
\newenvironment{hangparas}[2]{%
  \par
  \everypar{\hangindent=#1\hangafter=#2}%
}{%
  \par
}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[LE]{\small\textsc{\leftmark}}
\fancyhead[RO]{\small\textsc{\rightmark}}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{0.4pt}
% Blank parity pages before a recto chapter carry no running head.
\makeatletter
\renewcommand{\cleardoublepage}{\clearpage\if@twoside\ifodd\c@page\else\hbox{}\thispagestyle{empty}\newpage\fi\fi}
\makeatother
"""


def generate_latex(profile: dict, run: dict) -> str:
    template = profile.get("typesetting", {}).get("template") or "facing_critical"
    trans = bool(run["translation"].get("units"))
    if template == "facing_critical" and not (trans or run["quotations"]):
        print("  note: no translation or reception for the recto; setting text and apparatus continuously")
        template = "continuous"
    body = []
    if template == "facing_critical":
        body += ["\\chapter{Edition}", facing_spreads(profile, run)]
    elif template == "diplomatic_document" and run["diplomatic"]:
        body += ["\\chapter{Diplomatic Transcription}", diplomatic_pages(profile, run)]
    body += ["\\chapter{Reading Text" + (" and Translation" if trans else "") + "}", reading_text(profile, run)]
    if run["units"] and template != "facing_critical":
        body.append(apparatus_chapter(profile, run))
    if run["commentary"]:
        body += ["\\chapter{Commentary}", run["commentary"]]
    if run["quotations"]:
        body.append(reception_chapter(run))
    rev = review_appendix(run)
    return "\n".join([
        PREAMBLE.replace("%%FONTS%%", font_preamble()),
        "\\begin{document}", "\\frontmatter", title_block(profile, run), "\\tableofcontents", "\\clearpage",
        conspectus(profile, run), "\\mainmatter", introduction(profile, run), *body,
        "\\appendix" if rev else "", rev, "\\backmatter", bibliography(profile, run), "\\end{document}", "",
    ])


def compile_monograph(profile: dict, output_dir: Path, monograph_dir: Path) -> Path:
    monograph_dir.mkdir(parents=True, exist_ok=True)
    run = load_run(profile, output_dir)
    if not run["base"]:
        raise RuntimeError(f"no text units in {output_dir}")
    stem = re.sub(r"\s+", "_", f"{_safe(profile['work'].get('short_title') or profile['work']['title'])}_"
                              f"{_safe(profile['witness']['name'])}_Monograph")
    tex_file = monograph_dir / f"{stem}.tex"
    tex_file.write_text(generate_latex(profile, run), encoding="utf-8")
    print(f"Compiling {tex_file.name} with LuaLaTeX...")
    for n in (1, 2):
        res = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", tex_file.name],
                             cwd=monograph_dir, capture_output=True, text=True)
        if res.returncode != 0:
            log = (monograph_dir / f"{stem}.log").read_text(errors="replace")
            err = "\n".join(l for l in log.splitlines() if l.startswith("!") or l.startswith("l."))[:2000]
            raise RuntimeError(f"LuaLaTeX pass {n} failed:\n{err or res.stdout[-1500:]}")
    pdf = monograph_dir / f"{stem}.pdf"
    print(f"Monograph PDF: {pdf}")
    return pdf


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", required=True, help="source_profile.json")
    ap.add_argument("--output-dir", help="pipeline_output directory (default: from the profile)")
    ap.add_argument("--monograph-dir", help="monograph directory (default: from the profile)")
    args = ap.parse_args()
    profile = load_profile(Path(args.profile))
    d = bundle_paths(Path(args.profile), profile)
    compile_monograph(profile, Path(args.output_dir) if args.output_dir else d["output"],
                      Path(args.monograph_dir) if args.monograph_dir else d["monograph"])


if __name__ == "__main__":
    main()
