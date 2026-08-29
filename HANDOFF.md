# Handoff — 4Q530 imaging pipeline (RESAC 2026 case study)

Written 2026-08-21. Read this first, then `task.md`.

> **Addendum 2026-08-29 — benchmark coherence pass complete.** What changed since
> this document was written:
> - Scorers fixed as reviewed: content_filter/BLOCKED units unscored and tallied;
>   incomplete-capture gate (<0.8 length ratio on lacuna-free GT); Greek WER
>   restored to the per-model normalized-edition basis described in §State below
>   (it had silently degraded to word-matching against scriptio-continua GT,
>   producing WERs of 6–11). All 20 runs re-scored; `_scored.json` files are
>   authoritative. `resac2026/PROVENANCE.md` is now the registry mapping every
>   published number to its source — cite from there, not from older memos.
> - RESAC 2026 paper + slides **deleted** (repo and Drive); they will be
>   rewritten after the ground-truth ruling. References to them in `task.md`
>   are left intentionally.
> - Greek GT: the current staged/benchmark GT ("state C") is **byte-identical to
>   the frozen XML diplomatic layer**; the pre-correction state ("A") differed by
>   a duplicated title line, three nomen-sacrum expansions, and one ungoverned
>   reading (ΕΠΕΜΕΛΩΣ vs ΕΠΙΜΕΛΩΣ). Trade-offs and the requested ruling:
>   `resac2026/greek_gt_decision_memo.md`.
> - `benchmark_results/cross_phase_scorecard.md` regenerated from the raw panel
>   CSV (qwen3.8-max restored; cost column = actual sums; chart fixed to 48.9).
> - Paper deadline note: RESAC slot is Sat 2026-09-26, 1:30–3:00, Panel 4.


## Goal

Today's goal is the **RESAC 2026 conference paper** (25–26 Sept 2026, Memorial
University): *"Digitizing Ancient Religious Texts in the Age of Artificial
Intelligence."* It promises a Human-in-the-Loop framework for validating
generative AI in digital scholarly editing, with case studies from the Dead Sea
Scrolls (4Q530) and the Septuagint (Codex Marchalianus).

Framing that matters, stated by Ken and easy to get wrong: **the research is not
about how humans fail at transcription.** Humans establish ground truth. Human
error rates are recorded for posterity but are not the argument.

## State: what is DONE

### Greek (Codex Marchalianus, Vat. gr. 2125 f. 11r) — complete
- 7-model vision benchmark run and scored. `score_greek_q.py` computes CER on a
  diplomatic layer (case-folded, diacritics stripped, all four sigma forms
  collapsed) and WER against **each model's own normalized edition** — not
  against GT word tokens, since models emit scriptio continua.
- Four distinct failure modes documented: degenerate looping, content-policy
  refusal on martyrological text, infrastructure timeout, silent nomen-sacrum
  loss. `resac2026/findings_greek_q.md`.
- `consensus_check_greek_q.py` found 30 loci (36 chars, 2.8% of the page) where
  ≥3 of 4 models agree with each other against the human TEI — a ground-truth
  audit signal. Worksheet: `resac2026/collation_worksheet_Q11.md`.
- Ground truth v1 frozen and tagged `greek-q-gt-v1`.

### Latin (Vat.lat.629 f. 3v, Isidore *De ortu et obitu Patrum* §36–40) — benchmarked 2026-08-21
See `resac2026/findings_latin_isidore.md` (Ken rewrote §1–§5 around his own run;
§6 is the independent third run and its reproducibility analysis).
- Prompt: `prompts/latin_isidore.md`. Ground truth 3,697 chars / 678 words.
- **Three runs exist**, and they are not interchangeable:
  `…_1787313731` (7 models), `…_1787330166` (17, Ken's, tabulated in §1),
  `…_1787342463` (17, third run).
- **Easiest corpus in the project.** Leading group at CER 0.04–0.09; Gemini 3.7
  Flash reaches 0.054 for three cents. GPT-4o loops degenerately, as on Greek.
- **The allograph decision reorders the field.** Claude Opus 4.8 transcribes in
  palaeographic characters (dotless ı, r rotunda ꝛ). Folding case+combining
  marks only scores it 0.188; folding allographs too scores it 0.053. Same
  reading, 3.5× swing. `score_transcription.py`'s `LATIN_FOLD` is that decision
  written down — the analogue of the Greek scorer's sigma collapse. Do not
  change it without re-reporting every Latin number.
- **Consensus audit flagged 96 chars (2.6%)** across 79 loci, sorted in the
  memo into human slips (incl. a systematic `f`-for-`ſ` keyboard error and a
  lost `ierlḿ` contraction), model normalizations against Chaparro, and metric
  artifacts. Re-collation worklist is in `task.md` Priority 2.

### Aramaic (4Q530) — benchmarked 2026-08-21; see `resac2026/findings_aramaic_4q530.md`
- Two runs: colour exposures (7 models × 12 units) and **infrared** (17 models ×
  12 units, 204 calls, ~$9). Findings memo written.
- **The colour exposures show no ancient ink** — DSS ink is read under IR. The
  colour run is retained as a control: it is the experiment in which seven
  models were handed nine blank images. Gemini 3.1 Pro invented a confident,
  palaeographically argued transcription for all nine; Claude Opus 4.8 and
  GPT-4o abstained on all nine. CER ranked the hallucinators first.
- **Infrared changes nothing structural.** Best CER 0.754 (meta/muse-spark-1.2),
  WER ≈ 1.000 for every model. No model transcribes this manuscript.
- **Claude Opus 5 is content-filtered on all 12 units** (100% refusal on the
  Book of Giants), the second vendor after Gemini 3.7 Flash on the Greek page.
- `parse_tei_4q530.py` now takes `--ir`, merges f6+f10-12 into `f2ii+6_12` by
  line number, points the three column units at the composite crops, and takes
  word division from `4Q530.txt` (the XML's `<w>` are morphemes, not words).
  Benchmarkable corpus: **692 of 707 words**, up from 89.
- `score_transcription.py` (hebrew + latin profiles) and `consensus_check.py`
  are the corpus-general successors to the Greek-only scripts.

### Aramaic imaging pipeline — complete as of 2026-08-20
The hard problem: the transcription is segmented by **reconstructed scroll
column**, the photographs are **per physical fragment**. Benchmarking a
column-level transcription against a fragment image is a category error.
Ken's fix, which is what got built: composite the fragment photographs into
their DJD 31 Planche II positions, then crop by column.

- `build_composite.py` — assembles fragments per `composite_layout.json`.
  - Masking is **colour-based, not brightness-based**. The board sits at L≈56
    with noise to 71 and the darkest browned leather is barely above it, so any
    luminance cut that excludes the board also shaves the fragment's rim. The
    board is neutral (R−B ≈ 3, never above 6); leather is brown (R−B ≈ 33 even
    at its dimmest). Mask = `chroma > bg+4 OR luma > bg+25`, then a closing pass
    to bridge the rim, then a border flood to recover neutral-dark ink as
    enclosed interior. Do not "simplify" this back to a threshold.
  - `--mask_qc DIR` writes per-fragment mask-inspection images (kept leather in
    colour, discarded dimmed blue, cut edge red). Use this to judge a mask.
  - Components ≥2% of the largest are kept: several fragments are a main body
    plus inscribed chips.
- `fit_layout.py` — fits placements to the plate.
  - Isolated fragments: threshold the plate to an ink map, take connected
    components, read position and scale off each bounding box.
  - Refinement: silhouette correlation, scoring mean ink under the fragment
    minus mean ink in a 10px ring outside it. **The ring is essential** — without
    it small pieces park on the darkest blob, since sitting inside a bigger
    fragment scores perfectly on coverage alone.
  - `--joint` for fragments printed as one plate blob (f7/f8/f9, f6/f2/f3):
    each is fitted against the ink its neighbours have not claimed, iterated.
- Layout is **final and approved by Ken**. Do not re-fit it. Collisions are
  4 px (f2/f6) and 185 px (f9/f10-12) — effectively zero.
- `build_column_images.py` + `column_units.json` — renders ground-truth units.
  Splits a two-column fragment at its intercolumnium (DJD 31: "Intercolonnements:
  fragments 2 i—ii, 7 i-ii et 13 (?): de 1,5 à 2 cm environ"), located as the
  widest low-ink band: img05 at x 356–399, img01 at x 616–656.
  Output in `transcription/4Q530_columns/`.

### Supporting facts established
- 46 Leon Levy images retrieved; 15 mapped to fragments in
  `transcription/4Q530_image_map.json` (Ken supplied the mapping).
- img13 = f1, confirmed against Planche I; f1 is on Planche I, **not** Planche II,
  so it is excluded from the composite and benchmarked against its own photo.
- Planches I, II, III extracted at 400dpi with correct orientation. Planche II
  *is* printed sideways; I and III are not.
- The authoritative column structure is in **`4Q530.txt`**, not the XML. The XML's
  div names lost the f2ii component of column ii.

## State: what is OPEN

1. **Still awaiting Ken's confirmation**: the column images take **column ii as
   the LEFT of the gutter** — a scroll read right-to-left puts the later column
   left, and the plate's `ii / 3 / i` label order agrees. If wrong, it is a
   one-word change in `column_units.json`. The benchmark was run on this
   assumption; it affects only which half of two fragments each unit shows.
1a. **The column-ii crop is not line-registered.** On the plate f6 sits at
   y 147–403 and f10+f11+f12 at y 530–930, though the ground truth has them
   sharing line 3. The crop is faithful to the plate; the plate is an
   arrangement, not a reconstruction. Models described exactly this ("Upper
   Section … gap … Lower Section"). **Layout not re-fitted, per instruction** —
   reported as a measurement for Ken to rule on.
1b. **Two ground-truth characters are wrong**: column ii lines 7 and 8 render
   `גנתה` + a separate determined-state `ה` as `גנתהה`. `4Q530.txt` has `גנתה`.
   An encoding-scheme call, so not patched.
3. **f5 and f19 have no photographs.** f5's plate position is measured (903,516);
   no image in the Leon Levy set of 15 is f5. f19 was never reproduced (DJD:
   "non reproduit Pl. II (délais de reproduction!)"). The IAA request should name
   f5 explicitly.
4. **f7 aspect discrepancy** — recorded in `composite_layout.json`, Ken has ruled
   it will not affect transcription and is not to be chased. The plate's
   fragment-7 mass is ~22% taller relative to width than the photograph.
5. **Greek re-collation** — Demarquis on the 30 flagged loci, Ken on the
   remainder; then publish TEI v2 and report raw vs corrected CER.
6. **`RESAC_2026_paper.md` §5 needs rework** after the DSS case study. The draft
   currently makes human transcription error its spine, which contradicts Ken's
   framing above.
7. **Temperature 0 is not determinism — repeat runs before publishing ranks.**
   Between the two 17-model Latin runs, five models moved by more than 0.6 CER,
   every time because the response truncated rather than because the model read
   differently (Claude Opus 4.8: 0.760 → 0.052; Gemini 2.5 Pro: 504 → 0.052).
   The three leaders were stable to ±0.004. Rule adopted: a response whose
   length ratio is below ~0.8 is an incomplete capture and must not be scored
   as a transcription; anything not already at the floor needs ≥3 runs, median
   and range. **The Aramaic infrared run is single-shot and carries this
   caveat.**
8. **Content filtering is now a cross-vendor pattern, not an anecdote.** Gemini
   3.7 Flash on the Greek martyrology; Claude Opus 5 on **all 12** Aramaic
   units (100% refusal, billed $0.49); xiaomi/mimo-v2.5 mid-page on Latin.
   Three vendors, all three corpora. It is inconsistent across runs of the same
   corpus, so it cannot be planned around — treat it as an infrastructure risk
   in the methodology section.
9. Housekeeping: add `respStmt`/`revisionDesc` to all three corpora; tag the
   remaining Greek nomina sacra; revert the uncommitted `f5`→`f8` rename in
   `transcription/XML Transcription/4Q530-1.xml` (DJD confirms f5); declare a
   canonical copy of `4Q530-1.xml`, which exists in two divergent locations.

## Constraints — do not violate

- **IAA images** are © 2026 Israel Antiquities Authority. Gitignored. Not to be
  redistributed. Publication needs prior written permission and IAA credit.
- **DJD planches** are Brill copyright. Gitignored.
- The **IAA request email is drafted but NOT sent** — `resac2026/IAA_image_request_DRAFT.md`,
  recipient blank. Ken sends it. Check the SSHRC file number and whether
  "Associate Professor" is the correct rank.
- `.env` and `openrouter.env` hold OpenRouter credentials. Now gitignored.
  **Still unverified: whether the key was committed in earlier git history.**
  Confirm, and consider rotating.
- Nothing has been pushed to any remote.
- **OpenRouter credits**: the account hit `402 Payment Required` mid-run on
  2026-08-21 and Ken topped it up to $200; roughly $90 was unspent at the end
  of that session. The Aramaic infrared run alone (204 calls) cost ~$9 and
  Kimi K3 was $2.87 of it. Check the balance before launching a full roster.
- **`DEFAULT_MODELS` in `run_greek_q_benchmark.py` is now 17 models**, so a
  12-unit corpus is 204 calls and several hours. `google/gemma-4-31b-it:free`
  429s on nearly every call and stalls the run for ~10 minutes at a time;
  drop it or give it backoff.
- **The runner writes results only after the final call.** A run that dies at
  call 200 of 204 loses everything. It stalled twice on 2026-08-21 and came
  close. Checkpoint per unit before trusting a long run.
- Google Drive mount: `shutil.copy2` fails with OSError Errno 5 on xattr. Use
  `shutil.copyfile`.
- `Date.now()`-style nondeterminism aside, note `scipy` is **not** installed;
  the scripts use pure-numpy fallbacks deliberately.

## Working relationship

Ken supplies layout judgements and philological calls; verify against the plate
rather than inferring, and present measurements when they disagree with an
instruction. Twice I inferred values in the composite's top band and was
corrected. When a measurement contradicts what he asked for, say so with the
numbers and then do what he decides.
