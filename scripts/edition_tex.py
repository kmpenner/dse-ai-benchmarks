#!/usr/bin/env python3
"""edition_tex.py: LaTeX helpers shared by the apparatus formatter and the monograph builder.

Scripts are handled by Unicode range, not by tradition: right-to-left runs (Hebrew, Syriac,
Arabic) get their own direction-switching macro; everything else is set in Gentium Book Plus
with the HarfBuzz fallback chain covering Coptic, Armenian, Georgian, Ethiopic and symbols.
"""
from __future__ import annotations

import re
import unicodedata

# macro, font family, Unicode ranges (RTL scripts only: LTR scripts need no direction switch)
RTL_SCRIPTS = {
    "Hebr": ("hb", "Noto Serif Hebrew", "Hebrew", "\u0590-\u05FF\uFB1D-\uFB4F"),
    "Syrc": ("syr", "Noto Sans Syriac", "Syriac", "\u0700-\u074F"),
    "Arab": ("ar", "Noto Naskh Arabic", "Arabic", "\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF"),
}
# Marks and punctuation that may sit inside an RTL run (combining marks, maqaf, geresh, sof pasuq).
_JOIN = "\u0300-\u036F\u05BE\u05C0\u05C3\u05F3\u05F4\u25CC"
_RUN = {k: re.compile(rf"([{rng}][{rng}{_JOIN}]*(?:[ \u05BE][{rng}{_JOIN}][{rng}{_JOIN}]*)*)")
        for k, (_, _, _, rng) in RTL_SCRIPTS.items()}

FALLBACK_FONTS = ["NotoSerifHebrew", "NotoSansSyriac", "NotoNaskhArabic", "NotoSansCoptic",
                  "NotoSerifArmenian", "NotoSerifGeorgian", "NotoSerifEthiopic", "NotoSansSymbols2",
                  "DejaVuSans"]

_SPECIALS = {
    "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "&": r"\&", "%": r"\%", "#": r"\#",
    "_": r"\_", "$": r"\$", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
}
_SPECIAL_RE = re.compile(r"[\\{}&%#_$^~]")


def wrap_scripts(tex: str) -> str:
    """Wrap bare RTL runs in \\hb{} / \\syr{} / \\ar{}, leaving runs already inside such a macro alone."""
    macros = "|".join(m for m, *_ in RTL_SCRIPTS.values())
    parts = re.split(rf"(\\(?:{macros})\{{[^{{}}]*\}})", tex)
    out = []
    for p in parts:
        if re.match(rf"\\(?:{macros})\{{", p):
            out.append(p)
            continue
        for key, (macro, *_rest) in RTL_SCRIPTS.items():
            p = _RUN[key].sub(lambda m, mc=macro: f"\\{mc}{{{m.group(1)}}}", p)
        out.append(p)
    return "".join(out)


def escape_text(text: str) -> str:
    """Plain text (transcriptions, readings, notes) -> safe LaTeX with RTL runs wrapped."""
    t = _SPECIAL_RE.sub(lambda m: _SPECIALS[m.group(0)], str(text or ""))
    return wrap_scripts(t)


def strip_markup(text: str) -> str:
    """Remove the pipeline's XML-ish layout markers (<cb n="1"/>, <lb n="2"/>) from diplomatic text."""
    return re.sub(r"<(?:cb|lb|pb)\b[^>]*/?>", "", text)


def fold(text: str) -> str:
    """Comparison form for guards: no diacritics, punctuation, case, spaces or sigla; lunate/final sigma unified."""
    t = unicodedata.normalize("NFD", str(text or ""))
    t = "".join(ch for ch in t if not unicodedata.category(ch).startswith(("M", "P", "Z", "S", "C")))
    t = t.lower().replace("ϲ", "σ").replace("ς", "σ")
    for a, b in (("ך", "כ"), ("ם", "מ"), ("ן", "נ"), ("ף", "פ"), ("ץ", "צ")):
        t = t.replace(a, b)
    return re.sub(r"\d+", "", t)


def font_preamble() -> str:
    """fontspec + luaotfload fallback block (LuaLaTeX + HarfBuzz; settled invariant).

    RTL families use their regular face for bold/italic (faked): Noto Serif Hebrew Bold fails to load in LuaTeX."""
    fb = ",\n    ".join(f'"{f}:mode=harfbuzz;"' for f in FALLBACK_FONTS)
    fams = "\n".join(
        f"\\newfontfamily\\{macro}font{{{family}}}[Renderer=HarfBuzz,Script={script},"
        f"BoldFont={{{family}}},BoldFeatures={{FakeBold=1.5}},ItalicFont={{{family}}},ItalicFeatures={{FakeSlant=0.15}}]\n"
        f"\\newcommand{{\\{macro}}}[1]{{\\bgroup\\textdir TRT\\{macro}font #1\\egroup}}"
        for macro, family, script, _ in RTL_SCRIPTS.values())
    return (
        "\\begin{luacode*}\nluaotfload.add_fallback(\n  \"hebrewfallback\",\n  {\n    " + fb + "\n  }\n)\n\\end{luacode*}\n\n"
        "\\setmainfont{Gentium Book Plus}[\n  RawFeature={fallback=hebrewfallback},\n  Ligatures=TeX\n]\n\n"
        + fams + "\n\\let\\hebrewfont\\hbfont\n\\let\\syriacfont\\syrfont\n"
    )
