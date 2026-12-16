#!/usr/bin/env python3
"""Draft-then-vote transcription pipeline (Paleo Bench `pipeline.py` pattern).

A low-effort draft is transcribed from the image, then checked three times
by word ID (L<line>.<pos>) against the image; a correction is kept only when
at least 2 of 3 checks propose the same correction. Flood's reported result
on his Greek minuscule pages: CER 1.93% -> 1.22%, better than a single
high-thinking draft. Whether that transfers to the IDG corpora is what this
configuration exists to measure; it is NOT yet a measured claim here.

Modes:
  Mock (offline, no API spend):
    python3 scripts/run_draft_vote.py --mock checks.json --draft-file draft.txt --out report.json
    checks.json: {"checks": ["<check1 text>", "<check2 text>", "<check3 text>"]}
  Real:
    python3 scripts/run_draft_vote.py --task trans-latin-vatlat629-f3v \
        --model <slug> --draft-effort low --out-dir results/draftvote_<model>/
    Draft effort defaults low, checks default 3 at the same effort. The
    transcription prompt gains the corpus scribe-habit notes
    (editio_bench/scribe_habits.py), and the check prompt names the same
    habits plus the {original / correction} format by word ID.

Pure core (assign_word_ids / parse_corrections / vote_corrections) is
importable and unit-tested in tests/test_draft_vote.py.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "editio-bench"))
try:
    from editio_bench.scribe_habits import draft_vote_check_prompt, prompt_with_habits
except Exception:  # pragma: no cover - editio-bench not on path in some layouts
    prompt_with_habits = None
    draft_vote_check_prompt = None

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# ---------------------------------------------------------------- pure core

WORD_ID_RE = re.compile(r"^L(\d+)\.(\d+)$")
CORRECTION_RES = [
    # L3.7: {original / correction}
    re.compile(r"(L\d+\.\d+)\s*[:\-]?\s*\{\s*([^}/]+?)\s*/\s*([^}]+?)\s*\}"),
    # L3.7 original -> correction
    re.compile(r"(L\d+\.\d+)\s*[:\-]?\s*(\S+)\s*->\s*(\S+)"),
]


def assign_word_ids(text: str):
    """Split draft text into lines/words with L<line>.<pos> ids (1-based).

    Returns (rendered, words): rendered is the draft with ids inline
    ("L1.1 word L1.2 word / L2.1 ...") for check prompts; words is a list of
    {id, line, pos, word} in reading order.
    """
    words, rendered_lines = [], []
    for ln, line in enumerate((text or "").splitlines(), 1):
        toks = line.split()
        ids = []
        for pos, tok in enumerate(toks, 1):
            wid = f"L{ln}.{pos}"
            words.append({"id": wid, "line": ln, "pos": pos, "word": tok})
            ids.append(f"{wid} {tok}")
        rendered_lines.append(" ".join(ids))
    return "\n".join(rendered_lines), words


def parse_corrections(response: str) -> dict:
    """Parse one checker's response into {word_id: correction_word}."""
    out = {}
    for line in (response or "").splitlines():
        for rx in CORRECTION_RES:
            m = rx.search(line)
            if m:
                wid, correction = m.group(1), m.group(3)
                if WORD_ID_RE.match(wid) and correction.strip():
                    out[wid] = correction.strip()
                break
    return out


def vote_corrections(words, checks, votes_needed=2):
    """Apply 2-of-3 (or votes_needed) voting over parsed checker dicts.

    A correction wins when at least votes_needed checkers propose the SAME
    correction string for a word id. Returns (corrected_text, changes) where
    changes are {id, from, to, votes} sorted by line/pos — named changes, so
    the editor sees every accepted fix as ι→η-style pairs.
    """
    by_id = {w["id"]: w for w in words}
    tally = {}
    for chk in checks:
        for wid, corr in (chk or {}).items():
            if wid in by_id and corr != by_id[wid]["word"]:
                tally.setdefault(wid, Counter())[corr] += 1
    winners = {}
    changes = []
    for wid, counter in tally.items():
        corr, votes = counter.most_common(1)[0]
        if votes >= votes_needed:
            winners[wid] = corr
            changes.append({"id": wid, "from": by_id[wid]["word"],
                            "to": corr, "votes": votes})
    changes.sort(key=lambda c: (by_id[c["id"]]["line"], by_id[c["id"]]["pos"]))
    lines = {}
    for w in words:
        lines.setdefault(w["line"], []).append(winners.get(w["id"], w["word"]))
    corrected = "\n".join(" ".join(lines[k]) for k in sorted(lines))
    return corrected, changes


def run_vote(draft_text: str, check_texts, votes_needed=2):
    """Full pure pipeline: draft + raw checker responses -> report dict."""
    _, words = assign_word_ids(draft_text)
    parsed = [parse_corrections(c) for c in check_texts]
    corrected, changes = vote_corrections(words, parsed, votes_needed)
    return {"draft": draft_text, "checks_parsed": parsed,
            "changes": changes, "corrected": corrected}


# ------------------------------------------------------------------- calling

def call_model(model, messages, api_key, effort="low", max_tokens=16384):
    import httpx
    payload = {
        "model": model, "messages": messages, "temperature": 0.0,
        "max_tokens": max_tokens, "usage": {"include": True},
        "reasoning": {"effort": effort},
    }
    headers = {"Authorization": f"Bearer {api_key}",
               "Content-Type": "application/json"}
    t0 = time.monotonic()
    with httpx.Client(timeout=300.0) as client:
        r = client.post(OPENROUTER_URL, headers=headers, json=payload)
        r.raise_for_status()
        data = r.json()
    choice = data["choices"][0]
    msg = choice.get("message") or {}
    usage = data.get("usage") or {}
    return {
        "text": (msg.get("content") or "").strip(),
        "cost": float(usage.get("cost", 0.0) or 0.0),
        "latency_s": round(time.monotonic() - t0, 2),
        "finish_reason": choice.get("finish_reason"),
    }


def image_part(image_path: Path):
    b64 = base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")
    return {"type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--task", help="benchmark id in editio-bench/data/benchmarks.json "
                                    "(supplies prompt + image)")
    ap.add_argument("--benchmarks", type=Path,
                    default=ROOT / "editio-bench/data/benchmarks.json")
    ap.add_argument("--prompt", help="transcription prompt (overrides --task)")
    ap.add_argument("--image", type=Path)
    ap.add_argument("--model", help="OpenRouter slug for draft and checks")
    ap.add_argument("--draft-effort", default="low")
    ap.add_argument("--check-effort", default="low")
    ap.add_argument("--checks", type=int, default=3)
    ap.add_argument("--votes-needed", type=int, default=2)
    ap.add_argument("--draft-file", type=Path, help="skip the draft call; use this text")
    ap.add_argument("--mock", type=Path, help="JSON {checks:[...]} — vote only, no API calls")
    ap.add_argument("--out", type=Path, help="report JSON (mock mode)")
    ap.add_argument("--out-dir", type=Path, help="report dir (real mode)")
    args = ap.parse_args()

    if args.mock:
        mock = json.loads(Path(args.mock).read_text(encoding="utf-8"))
        draft = (Path(args.draft_file).read_text(encoding="utf-8")
                 if args.draft_file else mock.get("draft", ""))
        report = run_vote(draft, mock["checks"], args.votes_needed)
        report["mode"] = "mock"
        out = args.out or Path("draft_vote_report.json")
        out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{len(report['changes'])} correction(s) kept "
              f"(>= {args.votes_needed} votes) -> {out}")
        for c in report["changes"]:
            print(f"  {c['id']}: {c['from']} -> {c['to']} ({c['votes']} votes)")
        return

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        sys.exit("OPENROUTER_API_KEY not set (source the repo .env first).")
    if not args.model:
        sys.exit("--model is required in real mode")
    bench = {}
    prompt = args.prompt or ""
    image = args.image
    if args.task:
        doc = json.loads(Path(args.benchmarks).read_text(encoding="utf-8"))
        benches = doc["benchmarks"] if isinstance(doc, dict) else doc
        bench = next((b for b in benches if b["id"] == args.task), None)
        if bench is None:
            sys.exit(f"task {args.task} not found in {args.benchmarks}")
        prompt = bench["prompt"]
        if image is None and bench.get("image_path"):
            image = Path(bench["image_path"])
    if prompt_with_habits:
        prompt = prompt_with_habits(
            {"id": bench.get("id", ""), "task_type": "transcription", "prompt": prompt})

    calls = []
    if args.draft_file:
        draft_text = Path(args.draft_file).read_text(encoding="utf-8")
    else:
        content = [{"type": "text", "text": prompt}]
        if image:
            content.append(image_part(image))
        r = call_model(args.model, [{"role": "user", "content": content}],
                       api_key, args.draft_effort)
        calls.append({"stage": "draft", **r})
        draft_text = r["text"]

    rendered, _words = assign_word_ids(draft_text)
    from editio_bench.scribe_habits import corpus_key as _ck
    corpus = _ck(bench) if bench else None
    check_prompt = (draft_vote_check_prompt(rendered, corpus)
                    if draft_vote_check_prompt else rendered)
    check_texts = []
    for i in range(args.checks):
        content = [{"type": "text", "text": check_prompt}]
        if image:
            content.append(image_part(image))
        r = call_model(args.model, [{"role": "user", "content": content}],
                       api_key, args.check_effort)
        calls.append({"stage": f"check{i + 1}", **r})
        check_texts.append(r["text"])

    report = run_vote(draft_text, check_texts, args.votes_needed)
    report.update({"mode": "real", "task": bench.get("id"), "corpus": corpus,
                   "model": args.model, "draft_effort": args.draft_effort,
                   "check_effort": args.check_effort, "calls": calls,
                   "total_cost_usd": round(sum(c["cost"] for c in calls), 6)})
    out_dir = args.out_dir or Path("results/draft_vote")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"draft + {args.checks} checks, ${report['total_cost_usd']:.4f} -> {out}")
    print(f"{len(report['changes'])} correction(s) kept "
          f"(>= {args.votes_needed} votes)")


if __name__ == "__main__":
    main()
