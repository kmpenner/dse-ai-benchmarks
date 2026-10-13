# Handoff: editio-bench v2 (2026-10-13, from Claude Code to Antigravity)

Read `LEDGER.md` first (§2 items 1–8 are Ken's v2 rulings; §6 has today's log). Design:
`docs/editio_bench_v2_design.md`. Everything below is committed locally on `master`
(latest `1affa2b`), **not pushed**. Do not run the IDG rclone/Drive sync: it waits on Ken.

## What v2 is

The RELS 398 pipeline on Codex Marchalianus (Q), p. 175 = Isa 1:16b–24a. GT is Ken's edition.
27 tasks in `editio-bench/data/benchmarks_v2.json`:

- 13 **K** (knowledge) tasks, `v2-q175-<step>-k`: what the model knows (catalogue with nothing
  given; other steps get the previous step's GT).
- 12 **S** (structure) tasks, `v2-q175-<step>-s`: given information + skeleton → full TEI document
  with `teiHeader`, valid against `data/v2/schema/tei_all.rng`.
- 2 memorization probes.

All v2 GT is `*_GATE1`: **no v2 score may be cited** until Demarquis's Gate 1 review.

## Key files (editio-bench/)

| File | Role |
|---|---|
| `scripts/build_benchmarks_v2.py` | Builds `data/benchmarks_v2.json` and `data/v2/p175_gt.json` |
| `scripts/score_v2.py` | Deterministic metrics; `--selftest` must print `SELFTEST PASSED` (slow: ~2–3 min, xmllint) |
| `scripts/parse_gt_v2.py` | Step-6 GT from LXX-Rahlfs-1935 → `data/v2/step6_parse.json` (26 audited corrections, 2 Q-only words, μίγνυμι alt lemma, Σαβαώθ/Ἰσραήλ accept "indeclinable" or genitive) |
| `scripts/consensus_v2.py` | Three-model majority GT for steps 1 and 7 |
| `editio_bench/phase_bench.py` | Runner. Judging is now concurrent (was serial; one runaway judge stalled a run 25 min) |

Step 7: Ἰσραήλ (1:24) is `<name type="people">` (Ken override); @ref uses TIPNR ids, e.g.
`tipnr:LORD@Gen.1.1-Rev`.

## Licences / never commit

- `data/v2/sources/tipnr/` (TIPNR: do not redistribute) and `data/v2/sources/lxx_rahlfs_1935/`
  (CC BY-NC-SA raw) are gitignored. The derived `step6_parse.json` is fine.
- `data/v2/images/` (BAV page image, © BAV) is gitignored; fetched from IIIF at run time.
- Logos data (used only as a cross-check via the RELS/shared `logos-bible` skill; LES2 is Ken's own
  edition, so not independent) is not committed.
- Ziegler is under copyright: cite readings only.
- **Commit only your own files**: the tree has many unrelated modified files (including other
  people's uncommitted hunks in `phase_bench.py`: image fetching, default effort). Stage hunks, not
  whole files. Trailer: `Co-Authored-By: <your model> <...>` as Ken prefers.

## Runs so far (results/)

| Config | Answered | Judge mean | Notes |
|---|---|---|---|
| `google/gemini-3.5-flash-lite` none | 27/27 | 57.2 | S easy (all valid); K hard; εὖ missed; parse 65/157 words |
| `google/gemma-4-31b-it` high | 20/27 | 59.4 | 7 exhausted max_tokens while reasoning; parse 157/157, lemma 0.936; $0.47 total |
| `google/gemma-4-31b-it` none | 27/27 | 57.2 | S easy (all valid); parse 157/157, lemma 0.930; collate 7/13 (53.8%); $0.47 total |
| `google/gemini-2.5-flash` none | 27/27 | 58.5 | S easy (all valid, mean 94.6); parse 157/157, lemma 1.000; collate 8/13 (61.5%); $0.82 total |
| `openai/gpt-6-luna` none | 27/27 | 63.2 | Collate 12/13 (92.3%); trans chrF 71.5; cat-k valid TEI; $0.41 total |
| `google/gemini-3.7-flash` none (low) | 27/27 | 73.3 | S mean 99.3; parse 157/157 (1.000); collate 11/13; trans 93; $0.70 total |
| `google/gemini-3.7-flash` low | 27/27 | 73.3 | Cached replay of above; $0.70 total |
| `openai/gpt-6-astra` none (low) | 27/27 | 74.1 | Collate 10/13 (Jaccard 0.938); parse 157/157; NER 1.0; $3.82 total |
| `anthropic/claude-fable-5.1` none (low) | 23/27 | 79.6 | 4 failed on empty response; highest judge mean (79.6); memo chrF 60.8/43.0; $4.06 total |
| `google/gemini-3.8-flash` none (low) | 27/27 | 73.3 | S mean 99.3; best CER (0.0148); parse 157/157 (1.000); collate 11/13; $1.06 total |

Each has `v2_<model>_<effort>_20261013.csv` (runner) and `..._det.csv` (score_v2.py metrics).

## Status: v1 Pareto frontier sweep on v2 COMPLETE

All 9 Pareto frontier configurations have been executed and scored:

1. ~~gemma-4-31b-it high~~ (done, 20/27 answered, 7 token exhaustion failures, mean 59.4)
2. ~~gemma-4-31b-it none~~ (done, 27/27 answered, judge mean 57.2)
3. ~~gemini-2.5-flash none~~ (done, 27/27 answered, judge mean 58.5)
4. ~~gpt-6-luna none~~ (done, 27/27 answered, judge mean 63.2)
5. ~~gemini-3.5-flash-lite none~~ (done, 27/27 answered, judge mean 57.2)
6. ~~gemini-3.7-flash none~~ (done, 27/27 answered, judge mean 73.3)
7. ~~gemini-3.7-flash low~~ (done, 27/27 answered, judge mean 73.3)
8. ~~gpt-6-astra none~~ (done, 27/27 answered, judge mean 74.1)
9. ~~claude-fable-5.1 none~~ (done, 23/27 answered, 4 empty response failures, judge mean 79.6)

Run (from `editio-bench/`; make a config copy with `concurrency: 12` first, since `config.yaml` has 4):

```bash
sed 's/^concurrency: 4/concurrency: 12/' config.yaml > /tmp/config_c12.yaml
python3 -u -m editio_bench.cli phase --config /tmp/config_c12.yaml --benchmarks data/benchmarks_v2.json \
  --model google/gemma-4-31b-it --reasoning none --out results/v2_gemma-4-31b-it_none_20261013.csv > /tmp/v2run.log 2>&1
python3 scripts/score_v2.py results/v2_gemma-4-31b-it_none_20261013.csv -o results/v2_gemma-4-31b-it_none_20261013_det.csv
```

Progress: `tail -f /tmp/v2run.log` (`answered N/27`, then `scored N/27`). Don't pipe the runner
through `tail`: it hides progress. The `-o` output is CSV despite any extension.

After each run: add a LEDGER §6 entry (answered count, judge mean, key det metrics, cost, failures),
commit results + LEDGER only.

## Open items for Ken

- Approve continuing down the frontier (cost grows toward the bottom of the list).
- Whether to raise `concurrency` in `config.yaml` permanently.
- Judge vs deterministic disagreements (e.g. normalize-s: judges 45, F1 0.905; collate-s: 30 vs
  0.58) → Gate 2 for Demarquis.
- Zapier MCP needs Ken's authorization in claude.ai connector settings.
- Push is pending (`/stand` when Ken wants it).
