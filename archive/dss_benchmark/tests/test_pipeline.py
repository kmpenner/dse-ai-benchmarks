"""Offline unit tests — no API calls. Run: python -m pytest tests/ -q"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import pipeline as p  # noqa: E402


def test_parse_score_fenced_markdown():
    assert p.parse_score("```markdown\n85\n```") == 85
    assert p.parse_score("```\n100\n```") == 100


def test_parse_score_fallback_no_fence():
    assert p.parse_score("I would say Score: 72/100 overall.") == 72


def test_parse_score_out_of_range_and_missing():
    assert p.parse_score("nothing numeric here") is None
    assert p.parse_score(None) is None
    assert p.parse_score("999") is None  # out of 0-100 bound


def test_validate_inputs_ok():
    models_doc, bench_doc = p.validate_inputs()
    assert models_doc["models"] and bench_doc["benchmarks"]


def test_dry_run_produces_na_for_refusal_and_scores(tmp_path, monkeypatch):
    models_doc, bench_doc = p.validate_inputs()
    # inject a refusing target to exercise the N/A path
    models_doc["models"].append(
        {"id": "vendor/REFUSE-model", "label": "Refuser", "role": "target", "scorer": False}
    )
    cfg = p.RunConfig(concurrency=2, dry_run=True)
    df = asyncio.run(p.run(models_doc, bench_doc, cfg))
    assert not df.empty
    score_cols = [c for c in df.columns if c.startswith("score::")]
    assert score_cols
    ref = df[df.model == "Refuser"]
    assert (ref[score_cols] == p.NA).all().all()   # refusals -> N/A, no crash
    # summarize must not raise on N/A
    summ = p.summarize(df)
    assert "Refuser" in summ.index


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-q"]))
