#!/usr/bin/env python3
"""Reconcile two human transcriptions word-by-word for adjudication.

Compares transcription A against transcription B line by line (words
aligned within each line with :mod:`difflib`) and emits every
disagreement with a stable word ID ``L<line>.<pos>`` (1-based), so an
adjudicator can look each one up against the manuscript image and log
the ruling.  This is the committee ground-truth workflow: two blind
transcribers, machine-generated disagreement list, human adjudication
against the image (see
``docs/conferences/resac2026/ground_truth_committee_protocol.md``).

Word IDs are anchored on transcription A: substitutions and deletions
carry the word's 1-based position in A; an insertion (a word present
only in B) carries the A-position it precedes (``L<line>.<n+1>`` where
n A-words precede it), and ``kind=insertion`` plus the ``pos_a`` /
``pos_b`` fields disambiguate.  Lines present in only one file produce
one deletion/insertion row per word.

Pure, importable helpers: ``parse_lines``, ``word_id``,
``compare_lines``, ``reconcile``, ``reconcile_files``, ``write_tsv``,
``write_json``.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import json
import sys
from pathlib import Path

TSV_FIELDS = ["word_id", "line", "pos_a", "pos_b", "kind",
              "a", "b", "transcriber_a", "transcriber_b"]


def word_id(line_no: int, pos: int) -> str:
    """Stable word ID for adjudication, e.g. ``L3.7``."""
    return f"L{line_no}.{pos}"


def parse_lines(text: str) -> list[list[str]]:
    """Split a transcription into per-line word token lists.

    Internal blank lines are kept (as empty token lists) so line numbers
    stay aligned with the file; a trailing final newline does not add a
    phantom line.
    """
    return [line.split() for line in (text or "").splitlines()]


def compare_lines(a_tokens: list[str], b_tokens: list[str], line_no: int,
                  id_a: str = "A", id_b: str = "B",
                  line_a: str = "", line_b: str = "") -> list[dict]:
    """Word-by-word disagreements between two lines (1-based ``line_no``)."""
    rows: list[dict] = []

    def add(kind, a_pos, b_pos, a_tok, b_tok, wid_pos):
        rows.append({
            "word_id": word_id(line_no, wid_pos),
            "line": line_no,
            "pos_a": a_pos,
            "pos_b": b_pos,
            "kind": kind,
            "a": a_tok,
            "b": b_tok,
            "transcriber_a": id_a,
            "transcriber_b": id_b,
            "line_a": line_a,
            "line_b": line_b,
        })

    matcher = difflib.SequenceMatcher(None, a_tokens, b_tokens, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            paired = min(i2 - i1, j2 - j1)
            for k in range(paired):
                add("substitution", i1 + k + 1, j1 + k + 1,
                    a_tokens[i1 + k], b_tokens[j1 + k], i1 + k + 1)
            for k in range(paired, i2 - i1):
                add("deletion", i1 + k + 1, None, a_tokens[i1 + k], "", i1 + k + 1)
            for k in range(paired, j2 - j1):
                add("insertion", i1 + paired, j1 + k + 1,
                    "", b_tokens[j1 + k], i1 + paired + 1)
        elif tag == "delete":
            for i in range(i1, i2):
                add("deletion", i + 1, None, a_tokens[i], "", i + 1)
        elif tag == "insert":
            for j in range(j1, j2):
                add("insertion", i1, j + 1, "", b_tokens[j], i1 + 1)
    return rows


def reconcile(text_a: str, text_b: str, id_a: str = "A", id_b: str = "B") -> list[dict]:
    """All word disagreements between two transcriptions, in reading order."""
    lines_a = parse_lines(text_a)
    lines_b = parse_lines(text_b)
    rows: list[dict] = []
    for idx in range(max(len(lines_a), len(lines_b))):
        a_tokens = lines_a[idx] if idx < len(lines_a) else []
        b_tokens = lines_b[idx] if idx < len(lines_b) else []
        rows.extend(compare_lines(a_tokens, b_tokens, idx + 1, id_a, id_b,
                                  " ".join(a_tokens), " ".join(b_tokens)))
    return rows


def reconcile_files(path_a: str | Path, path_b: str | Path,
                    id_a: str = "A", id_b: str = "B") -> list[dict]:
    """Read two transcription files and reconcile them."""
    return reconcile(Path(path_a).read_text(encoding="utf-8"),
                     Path(path_b).read_text(encoding="utf-8"), id_a, id_b)


def write_tsv(rows: list[dict], path: str | Path) -> None:
    """Write disagreements as TSV (one adjudication row per word)."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=TSV_FIELDS, delimiter="\t",
                                extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if row.get(k) is None else row.get(k, ""))
                             for k in TSV_FIELDS})


def write_json(rows: list[dict], path: str | Path) -> None:
    """Write disagreements as JSON (full rows, including line context)."""
    Path(path).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare two human transcriptions word-by-word; emit "
                    "disagreements with L<line>.<pos> word IDs for adjudication "
                    "against the manuscript image.")
    parser.add_argument("transcription_a", help="first transcriber's file")
    parser.add_argument("transcription_b", help="second transcriber's file")
    parser.add_argument("--tsv", default=None, help="output TSV path")
    parser.add_argument("--json", default=None, help="output JSON path")
    parser.add_argument("--id-a", default="A", help="transcriber ID for file A (default: A)")
    parser.add_argument("--id-b", default="B", help="transcriber ID for file B (default: B)")
    args = parser.parse_args(argv)
    if not args.tsv and not args.json:
        parser.error("at least one of --tsv or --json is required")

    rows = reconcile_files(args.transcription_a, args.transcription_b, args.id_a, args.id_b)
    if args.tsv:
        write_tsv(rows, args.tsv)
    if args.json:
        write_json(rows, args.json)
    print(f"{len(rows)} disagreement(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
