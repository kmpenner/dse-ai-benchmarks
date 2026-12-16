#!/usr/bin/env python3
"""Build a self-contained per-line HTML viewer: model output vs ground truth.

Inputs (one or more, detected by suffix):
  * Raw benchmark JSON -- a list of entries shaped
    ``{page_id, ground_truth, result: {model, output, ...}}``
    (the ``benchmark_results/*_gt20261215.json`` shape; scored files lack
    the answer text, so point this at the raw files).
  * editio-bench CSV -- rows with a task-id column (``benchmark`` /
    ``task_id`` / ``id``), a ``model`` column and an ``answer`` column.
    Ground truth is looked up by task id in ``--benchmarks``
    (default: ``editio-bench/data/benchmarks.json`` relative to the
    current directory or to this script's repository).

The output HTML is fully self-contained (inline CSS/JS).  Lines are
aligned with :mod:`difflib`; differing words are marked in the GT and
model columns, and hovering/clicking a line highlights that line's
region on the page image (equal horizontal strips by default, or
``--regions`` percentages ``{line: [x, y, w, h]}`` with x/y/w/h in
0-100 percent of the image).

Pure, importable helpers: ``split_lines``, ``align_lines``,
``word_diff_ops``, ``equal_strip_regions``, ``normalize_regions``,
``resolve_image_url``, ``load_raw_results``, ``load_editio_csv``,
``render_html``.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import html
import json
import re
import sys
from pathlib import Path

IIIF_EXAMPLES = """\
Verified IIIF image URLs found in this repo (use as --image examples, or
adapt as --iiif templates with an {id} placeholder):

  Vat.lat.629 f. 3v (Latin, Isidore):
    https://digi.vatlib.it/iiifimage/MSS_Vat.lat.629/Vat.lat.629_0016_fa_0003v.jp2/full/full/0/default.jpg
    manifest: https://digi.vatlib.it/iiif/MSS_Vat.lat.629/manifest.json

  Vat.gr.2125 p. 11 (Greek Marchalianus, the editio-bench page):
    https://digi.vatlib.it/iiifimage/MSS_Vat.gr.2125/Vat.gr.2125_0029_pa_0011.jp2/full/full/0/default.jpg
    manifest: https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json

  Vat.gr.2125 p. 175 (editio-bench v2 page, as recorded in-tree):
    https://digi.vatlib.it/iiifimage/MSS_Vat.gr.2125/Vat.gr.2125_0357_pa_0175.jp2/full/3103,/0/default.jpg

Template form (--iiif '.../{id}/full/full/0/default.jpg'): {id} is
replaced with the record's page_id verbatim, so {id} must be whatever
identifier your records carry (e.g. a jp2 basename), not a folio label.
"""


# ---------------------------------------------------------------------------
# Pure line / word alignment
# ---------------------------------------------------------------------------

def split_lines(text: str | None) -> list[str]:
    """Split text into stripped, non-empty lines."""
    if not text:
        return []
    return [line.strip() for line in str(text).splitlines() if line.strip()]


def word_diff_ops(gt_line: str, model_line: str) -> list[dict]:
    """Word-level diff of one GT line against one model line.

    Returns a list of ``{tag, gt, model, gt_pos, model_pos}`` dicts where
    tag is ``equal`` / ``replace`` / ``delete`` (GT only) / ``insert``
    (model only) and positions are 1-based word positions (``None`` on
    the absent side).
    """
    gt_tokens = (gt_line or "").split()
    model_tokens = (model_line or "").split()
    ops: list[dict] = []
    matcher = difflib.SequenceMatcher(None, gt_tokens, model_tokens, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                ops.append({"tag": "equal", "gt": gt_tokens[i1 + k],
                            "model": model_tokens[j1 + k],
                            "gt_pos": i1 + k + 1, "model_pos": j1 + k + 1})
        elif tag == "replace":
            paired = min(i2 - i1, j2 - j1)
            for k in range(paired):
                ops.append({"tag": "replace", "gt": gt_tokens[i1 + k],
                            "model": model_tokens[j1 + k],
                            "gt_pos": i1 + k + 1, "model_pos": j1 + k + 1})
            for k in range(paired, i2 - i1):
                ops.append({"tag": "delete", "gt": gt_tokens[i1 + k], "model": "",
                            "gt_pos": i1 + k + 1, "model_pos": None})
            for k in range(paired, j2 - j1):
                ops.append({"tag": "insert", "gt": "", "model": model_tokens[j1 + k],
                            "gt_pos": None, "model_pos": j1 + k + 1})
        elif tag == "delete":
            for i in range(i1, i2):
                ops.append({"tag": "delete", "gt": gt_tokens[i], "model": "",
                            "gt_pos": i + 1, "model_pos": None})
        elif tag == "insert":
            for j in range(j1, j2):
                ops.append({"tag": "insert", "gt": "", "model": model_tokens[j],
                            "gt_pos": None, "model_pos": j + 1})
    return ops


def align_lines(gt_lines: list[str], model_lines: list[str]) -> list[dict]:
    """Align GT lines to model lines with difflib.SequenceMatcher.

    Each row: ``{index, gt_line, model_line, gt, model, status, word_ops}``
    with 1-based line numbers (``None`` where a side is absent) and status
    one of ``equal`` / ``replace`` / ``delete`` / ``insert``.
    """
    rows: list[dict] = []
    matcher = difflib.SequenceMatcher(None, gt_lines, model_lines, autojunk=False)

    def add(gt_line, model_line, gt, model, status):
        rows.append({
            "index": len(rows) + 1,
            "gt_line": gt_line,
            "model_line": model_line,
            "gt": gt,
            "model": model,
            "status": status,
            "word_ops": word_diff_ops(gt, model) if (gt and model) else [],
        })

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                add(i1 + k + 1, j1 + k + 1, gt_lines[i1 + k], model_lines[j1 + k], "equal")
        elif tag == "replace":
            paired = min(i2 - i1, j2 - j1)
            for k in range(paired):
                add(i1 + k + 1, j1 + k + 1, gt_lines[i1 + k], model_lines[j1 + k], "replace")
            for k in range(paired, i2 - i1):
                add(i1 + k + 1, None, gt_lines[i1 + k], "", "delete")
            for k in range(paired, j2 - j1):
                add(None, j1 + k + 1, "", model_lines[j1 + k], "insert")
        elif tag == "delete":
            for i in range(i1, i2):
                add(i + 1, None, gt_lines[i], "", "delete")
        elif tag == "insert":
            for j in range(j1, j2):
                add(None, j + 1, "", model_lines[j], "insert")
    return rows


# ---------------------------------------------------------------------------
# Image regions
# ---------------------------------------------------------------------------

def equal_strip_regions(n_lines: int, x: float = 0.0, y: float = 0.0,
                          w: float = 100.0, h: float = 100.0) -> dict[int, list[float]]:
    """Equal horizontal strips: line i (1-based) -> [x, y, w, h] in percent."""
    if n_lines <= 0:
        return {}
    strip_h = h / n_lines
    return {i + 1: [round(x, 4), round(y + i * strip_h, 4), round(w, 4), round(strip_h, 4)]
            for i in range(n_lines)}


def normalize_regions(raw: dict) -> dict[int, list[float]]:
    """Validate/coerce a regions mapping {line: [x, y, w, h]} (percent 0-100).

    Keys may be ints or strings like ``"1"``, ``"L1"`` or ``"line1"``.
    """
    regions: dict[int, list[float]] = {}
    for key, value in (raw or {}).items():
        match = re.search(r"(\d+)", str(key))
        if not match:
            raise ValueError(f"region key {key!r} has no line number")
        line_no = int(match.group(1))
        if not isinstance(value, (list, tuple)) or len(value) != 4:
            raise ValueError(f"region for line {line_no} must be [x, y, w, h], got {value!r}")
        coords = [float(v) for v in value]
        x, y, w, h = coords
        if not (0.0 <= x <= 100.0 and 0.0 <= y <= 100.0 and w > 0 and h > 0
                and x + w <= 100.001 and y + h <= 100.001):
            raise ValueError(
                f"region for line {line_no} {coords} outside 0-100 percent image bounds")
        regions[line_no] = coords
    return regions


def resolve_image_url(page_id: str, iiif_template: str | None = None,
                      image: str | None = None) -> str | None:
    """Resolve the image URL/path for one record.

    ``--image`` wins over ``--iiif``.  A template containing ``{id}``
    (or ``{page_id}``) is formatted with the record's page_id; a plain
    --image value is used verbatim.
    """
    for template in (image, iiif_template):
        if template:
            if "{id}" in template or "{page_id}" in template:
                return template.replace("{page_id}", str(page_id)).replace("{id}", str(page_id))
            if template is iiif_template:
                raise ValueError("--iiif template must contain an {id} placeholder")
            return template
    return None


# ---------------------------------------------------------------------------
# Input loading
# ---------------------------------------------------------------------------

def _first(row: dict, names: tuple[str, ...], default: str = "") -> str:
    for name in names:
        value = row.get(name)
        if value not in (None, ""):
            return str(value)
    return default


def load_raw_results(path: str | Path) -> list[dict]:
    """Load raw benchmark JSON into normalized records.

    Accepts a list of ``{page_id, ground_truth, result: {model, output}}``
    entries, or a dict wrapping such a list under ``results`` / ``entries``
    / ``per_unit``.  Each record: ``{page_id, model, ground_truth, output,
    source}``.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        entries = None
        for key in ("results", "entries", "per_unit", "data"):
            if isinstance(data.get(key), list):
                entries = data[key]
                break
        if entries is None:
            entries = [data]
    elif isinstance(data, list):
        entries = data
    else:
        raise ValueError(f"{path}: expected a JSON list or object, got {type(data).__name__}")

    records = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        result = entry.get("result") if isinstance(entry.get("result"), dict) else entry
        records.append({
            "page_id": _first(entry, ("page_id", "id", "benchmark", "task_id"), "unknown"),
            "model": _first(result, ("model",), _first(entry, ("model",), "")),
            "ground_truth": _first(entry, ("ground_truth", "gt", "groundTruth")),
            "output": _first(result, ("output", "answer", "text"),
                             _first(entry, ("output", "answer", "text"))),
            "image_path": _first(entry, ("image_path", "image_url", "image")),
            "source": str(path),
        })
    return records


def _load_benchmark_records(path: str | Path) -> dict[str, dict]:
    """Load a benchmarks file into {task_id: {ground_truth, image_path}}."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    entries: list = []
    if isinstance(data, dict) and isinstance(data.get("benchmarks"), list):
        entries = data["benchmarks"]
    elif isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        entries = [{"id": k, "ground_truth": v} if isinstance(v, str)
                   else {"id": k, **v} for k, v in data.items()]
    records = {}
    for entry in entries:
        if isinstance(entry, dict) and entry.get("id"):
            records[str(entry["id"])] = {
                "ground_truth": _first(entry, ("ground_truth", "gt")),
                "image_path": _first(entry, ("image_path", "image_url", "image")),
            }
    return records


def load_benchmarks(path: str | Path) -> dict[str, str]:
    """Load a benchmarks file into {task_id: ground_truth}."""
    return {task_id: rec["ground_truth"]
            for task_id, rec in _load_benchmark_records(path).items()}


def find_default_benchmarks(explicit: str | Path | None = None) -> Path | None:
    """Locate editio-bench/data/benchmarks.json (or an explicit path)."""
    if explicit:
        return Path(explicit)
    candidates = [
        Path.cwd() / "editio-bench" / "data" / "benchmarks.json",
        Path(__file__).resolve().parent.parent / "editio-bench" / "data" / "benchmarks.json",
        Path.cwd() / "data" / "benchmarks.json",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def load_editio_csv(path: str | Path, benchmarks: dict | Path | None = None) -> list[dict]:
    """Load an editio-bench CSV (``answer`` column) into normalized records.

    ``benchmarks`` may be a {task_id: ground_truth} mapping, a benchmarks
    JSON path, or None (ground truth then left blank unless a default
    benchmarks file is found).
    """
    bench_records: dict[str, dict] = {}
    if isinstance(benchmarks, (str, Path)):
        bench_records = _load_benchmark_records(benchmarks)
    elif isinstance(benchmarks, dict):
        bench_records = {str(k): {"ground_truth": str(v), "image_path": ""}
                         for k, v in benchmarks.items()}
    else:
        default = find_default_benchmarks()
        if default is not None:
            bench_records = _load_benchmark_records(default)

    csv.field_size_limit(10 ** 9)  # answers exceed the 128 KB default
    records = []
    with open(path, newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if "answer" not in fields and not ({"model_answer", "output"} & set(fields)):
            raise ValueError(f"{path}: no answer column (looked for answer/model_answer/output)")
        for row in reader:
            task_id = _first(row, ("benchmark", "task_id", "id", "task"))
            bench = bench_records.get(task_id, {})
            records.append({
                "page_id": task_id or "unknown",
                "model": _first(row, ("model",)),
                "ground_truth": _first(row, ("ground_truth", "gt"))
                                or bench.get("ground_truth", ""),
                "output": _first(row, ("answer", "model_answer", "output")),
                "image_path": bench.get("image_path", ""),
                "source": str(path),
            })
    return records


def load_input(path: str | Path, benchmarks=None) -> list[dict]:
    """Dispatch on suffix: .csv -> editio CSV, otherwise raw JSON."""
    if Path(path).suffix.lower() == ".csv":
        return load_editio_csv(path, benchmarks)
    return load_raw_results(path)


# ---------------------------------------------------------------------------
# HTML rendering (self-contained: inline CSS/JS, no external assets
# other than the page image itself)
# ---------------------------------------------------------------------------

_CSS = """
body { font-family: system-ui, sans-serif; margin: 1.5rem; color: #1a1a1a; }
h1 { font-size: 1.3rem; } h2 { font-size: 1.1rem; }
.meta { color: #555; font-size: .85rem; margin-bottom: 1rem; }
.page { display: flex; gap: 1.5rem; align-items: flex-start; margin-bottom: 3rem; }
.image-pane { position: relative; flex: 1 1 45%; max-width: 640px; }
.image-pane img { width: 100%; display: block; border: 1px solid #999; }
.image-placeholder { border: 1px dashed #999; padding: 2rem 1rem; color: #555; text-align: center; }
.line-highlight { position: absolute; border: 3px solid #d00; background: rgba(255,60,0,.18);
  display: none; pointer-events: none; box-sizing: border-box; }
.lines-pane { flex: 1 1 55%; }
table { border-collapse: collapse; width: 100%; font-size: .9rem; }
th, td { border: 1px solid #ccc; padding: .25rem .5rem; vertical-align: top; text-align: left; }
tr.line-row { cursor: pointer; }
tr.line-row:hover, tr.line-row.active { background: #fff3cd; }
tr.status-replace td, tr.status-delete td { background: #fdecea; }
tr.status-insert td { background: #e8f5e9; }
td.lineno { white-space: nowrap; color: #555; font-family: ui-monospace, monospace; }
.diff-del, .diff-rep-gt { background: #f8bbd0; }
.diff-ins, .diff-rep-model { background: #b9f6ca; }
.stats { font-size: .85rem; color: #444; margin: .4rem 0 .8rem; }
select { margin: .4rem 0 .8rem; font-size: .95rem; }
"""

_JS = """
document.querySelectorAll('section.page-viewer').forEach(function (section) {
  var highlight = section.querySelector('.line-highlight');
  var select = section.querySelector('select.model-select');
  function setHighlight(row) {
    section.querySelectorAll('tr.line-row.active').forEach(function (r) { r.classList.remove('active'); });
    if (!highlight || !row.dataset.x) { if (highlight) highlight.style.display = 'none'; return; }
    row.classList.add('active');
    highlight.style.display = 'block';
    highlight.style.left = row.dataset.x + '%';
    highlight.style.top = row.dataset.y + '%';
    highlight.style.width = row.dataset.w + '%';
    highlight.style.height = row.dataset.h + '%';
  }
  section.querySelectorAll('tr.line-row').forEach(function (row) {
    row.addEventListener('mouseenter', function () { setHighlight(row); });
    row.addEventListener('click', function () { setHighlight(row); });
  });
  if (select) {
    select.addEventListener('change', function () {
      section.querySelectorAll('.model-panel').forEach(function (p) {
        p.hidden = p.dataset.model !== select.value;
      });
      if (highlight) highlight.style.display = 'none';
      section.querySelectorAll('tr.line-row.active').forEach(function (r) { r.classList.remove('active'); });
    });
  }
});
"""


def _render_word_spans(gt_cell: str, model_cell: str) -> tuple[str, str]:
    """Render GT/model cells with differing words wrapped in spans."""
    gt_parts: list[str] = []
    model_parts: list[str] = []
    for op in word_diff_ops(gt_cell, model_cell):
        if op["tag"] == "equal":
            gt_parts.append(html.escape(op["gt"]))
            model_parts.append(html.escape(op["model"]))
        elif op["tag"] == "replace":
            gt_parts.append(f'<span class="diff-rep-gt">{html.escape(op["gt"])}</span>')
            model_parts.append(f'<span class="diff-rep-model">{html.escape(op["model"])}</span>')
        elif op["tag"] == "delete":
            gt_parts.append(f'<span class="diff-del">{html.escape(op["gt"])}</span>')
        elif op["tag"] == "insert":
            model_parts.append(f'<span class="diff-ins">{html.escape(op["model"])}</span>')
    # Lines present on only one side: show the raw text unmarked.
    if gt_cell and not model_cell:
        gt_parts = [html.escape(gt_cell)]
    if model_cell and not gt_cell:
        model_parts = [html.escape(model_cell)]
    return " ".join(gt_parts), " ".join(model_parts)


def _row_region(row: dict, regions: dict[int, list[float]], n_gt_lines: int) -> list[float] | None:
    line_no = row["gt_line"] if row["gt_line"] is not None else row["model_line"]
    if line_no is None:
        return None
    if line_no in regions:
        return regions[line_no]
    clamped = min(max(line_no, 1), n_gt_lines) if n_gt_lines else line_no
    return regions.get(clamped)


def render_html(records: list[dict], iiif_template: str | None = None,
                image: str | None = None, regions: dict | None = None,
                title: str = "Line viewer — model vs ground truth") -> str:
    """Render normalized records as a self-contained HTML string.

    Records sharing a ``page_id`` are grouped under one image with a
    model selector.  ``regions`` maps GT line numbers to [x, y, w, h]
    percents; missing lines fall back to equal horizontal strips over
    the group's GT line count.
    """
    custom_regions = normalize_regions(regions) if regions else {}
    groups: dict[str, list[dict]] = {}
    for record in records:
        groups.setdefault(record.get("page_id") or "unknown", []).append(record)

    sections: list[str] = []
    for page_id, group in groups.items():
        first = group[0]
        n_gt = len(split_lines(first.get("ground_truth", "")))
        merged_regions = {**equal_strip_regions(n_gt), **custom_regions}
        image_url = resolve_image_url(page_id, iiif_template, image) or first.get("image_path") or None

        if image_url:
            image_html = (f'<img src="{html.escape(str(image_url), quote=True)}" '
                          f'alt="Page image for {html.escape(str(page_id))}">')
        else:
            image_html = ('<div class="image-placeholder">No page image supplied '
                          '(pass --iiif or --image).</div>')

        panels: list[str] = []
        selector_options: list[str] = []
        for idx, record in enumerate(group):
            model = record.get("model") or f"record {idx + 1}"
            selector_options.append(
                f'<option value="{html.escape(model, quote=True)}">{html.escape(model)}</option>')
            gt_lines = split_lines(record.get("ground_truth", ""))
            model_lines = split_lines(record.get("output", ""))
            rows = align_lines(gt_lines, model_lines)
            counts = {s: sum(1 for r in rows if r["status"] == s)
                      for s in ("equal", "replace", "delete", "insert")}
            hidden = " hidden" if idx else ""
            body_rows: list[str] = []
            for row in rows:
                region = _row_region(row, merged_regions, len(gt_lines))
                data_attrs = ""
                if region:
                    data_attrs = (f' data-x="{region[0]}" data-y="{region[1]}" '
                                  f'data-w="{region[2]}" data-h="{region[3]}"')
                gt_html, model_html = _render_word_spans(row["gt"], row["model"])
                label = f'L{row["gt_line"] or "—"}' + (f' / M{row["model_line"]}' if row["model_line"] else "")
                body_rows.append(
                    f'<tr class="line-row status-{row["status"]}"{data_attrs}>'
                    f'<td class="lineno">{html.escape(label)}</td>'
                    f'<td>{gt_html}</td><td>{model_html}</td></tr>')
            panels.append(
                f'<div class="model-panel" data-model="{html.escape(model, quote=True)}"{hidden}>'
                f'<div class="stats">GT lines: {len(gt_lines)} · model lines: {len(model_lines)} · '
                f'equal: {counts["equal"]} · replaced: {counts["replace"]} · '
                f'GT-only: {counts["delete"]} · model-only: {counts["insert"]} · '
                f'source: {html.escape(str(record.get("source", "")))}</div>'
                f'<table><thead><tr><th>Line</th><th>Ground truth</th><th>Model</th></tr></thead>'
                f'<tbody>{"".join(body_rows)}</tbody></table></div>')

        selector = ""
        if len(group) > 1:
            selector = ('<label>Model: <select class="model-select">'
                        + "".join(selector_options) + "</select></label>")
        sections.append(
            f'<section class="page-viewer" data-page-id="{html.escape(str(page_id), quote=True)}">'
            f'<h2>{html.escape(str(page_id))}</h2>'
            f'<div class="page"><div class="image-pane">{image_html}'
            f'<div class="line-highlight"></div></div>'
            f'<div class="lines-pane">{selector}{"".join(panels)}</div></div></section>')

    meta = f"{len(records)} record(s), {len(groups)} page(s)"
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<title>{html.escape(title)}</title><style>{_CSS}</style></head><body>"
            f"<h1>{html.escape(title)}</h1><div class=\"meta\">{meta}. "
            "Hover or click a line to highlight it on the page image; "
            "pink = ground-truth words that differ or are missing in the model, "
            "green = model words that differ or are extra.</div>"
            + "".join(sections)
            + f"<script>{_JS}</script></body></html>\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a self-contained per-line HTML viewer (model vs ground truth) "
                    "from raw benchmark JSON and/or editio-bench CSV.",
        epilog=IIIF_EXAMPLES, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inputs", nargs="+",
                        help="raw benchmark JSON file(s) and/or editio-bench CSV file(s)")
    parser.add_argument("--out", default="line_viewer.html", help="output HTML path (default: line_viewer.html)")
    parser.add_argument("--iiif", default=None,
                        help="IIIF image template containing {id} (replaced by page_id)")
    parser.add_argument("--image", default=None,
                        help="page image file or URL (plain, or a template containing {id})")
    parser.add_argument("--regions", default=None,
                        help="JSON file {line: [x,y,w,h]} in percent of image (default: equal strips)")
    parser.add_argument("--benchmarks", default=None,
                        help="benchmarks.json for CSV ground truth "
                             "(default: editio-bench/data/benchmarks.json if found)")
    parser.add_argument("--title", default="Line viewer — model vs ground truth")
    args = parser.parse_args(argv)

    regions = None
    if args.regions:
        regions = normalize_regions(json.loads(Path(args.regions).read_text(encoding="utf-8")))

    bench_path = find_default_benchmarks(args.benchmarks)
    records: list[dict] = []
    for path in args.inputs:
        loaded = load_input(path, bench_path or args.benchmarks)
        if not loaded:
            print(f"warning: {path}: no records loaded", file=sys.stderr)
        records.extend(loaded)

    out = Path(args.out)
    out.write_text(render_html(records, iiif_template=args.iiif, image=args.image,
                               regions=regions, title=args.title), encoding="utf-8")
    print(f"wrote {out} ({len(records)} record(s))", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
