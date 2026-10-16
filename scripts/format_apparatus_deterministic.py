#!/usr/bin/env python3
"""format_apparatus_deterministic.py

Deterministically converts structured collation JSON into camera-ready LaTeX apparatus
entries (one hangparas paragraph per unit): bold reference, lemma], base reading and
siglum, then each witness's variant with its small-caps siglum. Witness order and the
base siglum come from the caller (the source profile), not from a fixed list.
"""
from __future__ import annotations

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edition_tex import escape_text  # noqa: E402


def base_reading(u: dict, base_siglum: str) -> str:
    return (u.get("base_reading") or u.get(f"{base_siglum.lower()}_reading")
            or u.get("variants", {}).get(base_siglum) or u.get("lemma", ""))


def default_order(units: list[dict], base_siglum: str) -> list[str]:
    order = []
    for u in units:
        for s in list(u.get("variants", {})) + list(u.get("agreements", [])):
            if s != base_siglum and s not in order:
                order.append(s)
    return order


def format_entry(u: dict, base_siglum: str, sigla_order: list[str], italic_sigla: tuple[str, ...] = (),
                 positive: bool = True) -> str:
    """One apparatus entry. positive: cite the witnesses agreeing with the lemma; negative: only the variants."""
    base_rdg = base_reading(u, base_siglum)
    variants = u.get("variants", {})
    head = f"\\textbf{{{escape_text(u.get('unit', ''))}}} {escape_text(u.get('lemma') or base_rdg)}]"
    agree = [s for s in u.get("agreements", []) if s in sigla_order]
    if positive:
        head += " " + " ".join(f"\\textsc{{{escape_text(s.lower())}}}" for s in [base_siglum] + agree)
    parts = [head]
    for s in sigla_order:
        v = variants.get(s)
        if v and v != base_rdg and s not in agree:
            v_fmt = f"\\textit{{{escape_text(v)}}}" if s in italic_sigla else escape_text(v)
            parts.append(f"{v_fmt} \\textsc{{{escape_text(s.lower())}}}")
    entry = "; ".join(parts) + "."
    if u.get("notes"):
        entry += f" {escape_text(u['notes'])}"
    return entry


def format_apparatus(collate_json_path: Path, out_tex_path: Path, base_siglum: str,
                     sigla_order: list[str] | None = None, italic_sigla: tuple[str, ...] = (),
                     positive: bool = True) -> str:
    """sigla_order: comparison witnesses in citation order (default: order of first appearance)."""
    units = json.loads(Path(collate_json_path).read_text(encoding="utf-8"))
    sigla_order = sigla_order or default_order(units, base_siglum)
    tex = "\n".join(format_entry(u, base_siglum, sigla_order, italic_sigla, positive) + "\n" for u in units)
    Path(out_tex_path).write_text(tex, encoding="utf-8")
    print(f"Formatted {len(units)} apparatus units to {out_tex_path} ({len(tex)} bytes).")
    return tex


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit("usage: format_apparatus_deterministic.py COLLATION.json OUT.tex BASE_SIGLUM [SIGLUM ...]")
    format_apparatus(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or None)
