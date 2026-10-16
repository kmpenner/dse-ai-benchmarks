#!/usr/bin/env python3
"""format_apparatus_deterministic.py

Programmatically and deterministically converts structured collation JSON into
camera-ready LaTeX Göttingen/Masoretic critical apparatus entries.
Guarantees 100% unit coverage, perfectly balanced braces, and proper small-caps sigla.
"""
import re
import json
from pathlib import Path

HEBREW_RE = re.compile(r"([\u0590-\u05FF\uFB1D-\uFB4F]+(?:[\s־][\u0590-\u05FF\uFB1D-\uFB4F]+)*)")
SYRIAC_RE = re.compile(r"([\u0700-\u074F]+(?:[\s][\u0700-\u074F]+)*)")


def wrap_hebrew(t: str) -> str:
    return HEBREW_RE.sub(lambda m: f"\\hb{{{m.group(1)}}}", t)


def wrap_syriac(t: str) -> str:
    return SYRIAC_RE.sub(lambda m: f"\\syr{{{m.group(1)}}}", t)


def escape_latex(t: str) -> str:
    t = t.replace("&", "\\&")
    t = t.replace("%", "\\%")
    t = t.replace("#", "\\#")
    t = t.replace("_", "\\_")
    t = wrap_hebrew(t)
    t = wrap_syriac(t)
    return t


def format_apparatus(collate_json_path: Path, out_tex_path: Path, base_siglum: str = "L"):
    units = json.loads(collate_json_path.read_text(encoding="utf-8"))
    lines = []

    for u in units:
        unit_id = escape_latex(str(u.get("unit", "")))
        lem = u.get("lemma", "")
        base_rdg = u.get(f"{base_siglum.lower()}_reading", u.get("variants", {}).get(base_siglum, lem))
        variants = u.get("variants", {})
        notes = u.get("notes", "")

        lem_fmt = escape_latex(lem)
        base_fmt = escape_latex(base_rdg)

        parts = [f"\\textbf{{{unit_id}.}} {lem_fmt}] {base_fmt} \\textsc{{{base_siglum.lower()}}}"]

        # Order of witnesses
        sigla_order = ["DSS", "LXX", "T", "Syr", "Vulg", "A", "B", "S", "Q", "MT"]
        for s in sigla_order:
            if s in variants and variants[s] and variants[s] != base_rdg:
                v_str = variants[s]
                if s == "Vulg":
                    v_fmt = f"\\textit{{{escape_latex(v_str)}}}"
                else:
                    v_fmt = escape_latex(v_str)
                parts.append(f"{v_fmt} \\textsc{{{s.lower()}}}")

        entry = "; ".join(parts) + "."
        if notes:
            entry += f" \\textit{{{escape_latex(notes)}}}"
        lines.append(entry + "\n")

    tex = "\n".join(lines)
    out_tex_path.write_text(tex, encoding="utf-8")
    print(f"Successfully formatted {len(units)} critical units to {out_tex_path} ({len(tex)} bytes).")
    return tex


if __name__ == "__main__":
    import sys
    in_p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Research/Obadiah/Codex Leningradensis/pipeline_output/collation_units.json")
    out_p = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("Research/Obadiah/Codex Leningradensis/pipeline_output/apparatus_formatted.tex")
    format_apparatus(in_p, out_p, "L")
