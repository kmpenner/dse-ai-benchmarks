"""CLI: run | pairwise | report | review | agreement | tokentax"""
from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from .runner import run, load_config
from .pairwise import run_pairwise
from .report import make_report
from .human_review import make_review_html, agreement
from .cache import Cache


def main() -> None:
    p = argparse.ArgumentParser(prog="dss-bench")
    sub = p.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser(
        "run",
        help="Translate + rubric-score all (model × protocol) candidates "
             "and external baselines",
    )
    pr.add_argument("--config", type=Path, default=Path("config.yaml"))
    pr.add_argument("--passages", type=Path, default=Path("data/passages.jsonl"))
    pr.add_argument("--out", type=Path, required=True)

    pw = sub.add_parser(
        "pairwise",
        help="Anonymized A/B tournament over the candidates from a `run` output",
    )
    pw.add_argument("--results", type=Path, required=True)
    pw.add_argument("--config", type=Path, default=Path("config.yaml"))
    pw.add_argument("--passages", type=Path, default=Path("data/passages.jsonl"))
    pw.add_argument("--out", type=Path, required=True)
    pw.add_argument("--judge", type=str, default=None)
    pw.add_argument("--seed", type=int, default=42)
    pw.add_argument("--max-pairs-per-passage", type=int, default=None)

    pp = sub.add_parser("report", help="Aggregate into a Markdown report")
    pp.add_argument("inputs", type=Path, nargs="+")
    pp.add_argument("--comparisons", type=Path, default=None)
    pp.add_argument("--out", type=Path, default=Path("report.md"))

    rv = sub.add_parser("review", help="Blind A/B HTML for human raters")
    rv.add_argument("--comparisons", type=Path, required=True)
    rv.add_argument("--results", type=Path, required=True)
    rv.add_argument("--passages", type=Path, default=Path("data/passages.jsonl"))
    rv.add_argument("--out", type=Path, default=Path("review.html"))
    rv.add_argument("--n", type=int, default=40)
    rv.add_argument("--seed", type=int, default=42)

    ag = sub.add_parser(
        "agreement",
        help="Judge–human + inter-rater agreement from one or more votes files",
    )
    ag.add_argument("votes", type=Path, nargs="+")

    tt = sub.add_parser(
        "tokentax",
        help="Tokenization-tax analysis of the corpus (offline, no API cost)",
    )
    tt.add_argument("--passages", type=Path, default=Path("data/passages.jsonl"))
    tt.add_argument("--out", type=Path, default=Path("tokentax.md"))
    tt.add_argument(
        "--hf", type=str, nargs="*", default=[],
        help="Optional HuggingFace tokenizer names (requires transformers)",
    )

    args = p.parse_args()

    if args.cmd == "run":
        asyncio.run(run(args.config, args.passages, args.out))
    elif args.cmd == "pairwise":
        cfg = load_config(args.config)
        judge = args.judge or cfg.get("judge_model", "anthropic/claude-opus-4.7")
        cache = Cache(Path(cfg.get("cache_path", ".dss_cache.sqlite")))
        asyncio.run(run_pairwise(
            results_path=args.results,
            passages_path=args.passages,
            out_path=args.out,
            judge_model=judge,
            concurrency=cfg.get("concurrency", 4),
            seed=args.seed,
            max_pairs_per_passage=args.max_pairs_per_passage,
            cache=cache,
        ))
    elif args.cmd == "report":
        make_report(args.inputs, args.out, comparisons_path=args.comparisons)
        print(f"wrote {args.out}")
    elif args.cmd == "review":
        make_review_html(
            args.comparisons, args.results, args.passages, args.out,
            n_samples=args.n, seed=args.seed,
        )
        print(f"wrote {args.out} — open in a browser; each rater downloads "
              f"their own votes_<name>.json")
    elif args.cmd == "agreement":
        print(json.dumps(agreement(args.votes), indent=2))
    elif args.cmd == "tokentax":
        from .tokentax import analyse, to_markdown
        result = analyse(args.passages, hf_tokenizers=args.hf)
        args.out.write_text(to_markdown(result), encoding="utf-8")
        print(f"wrote {args.out}")
        for s in result["summary"]:
            print(s)


if __name__ == "__main__":
    main()
