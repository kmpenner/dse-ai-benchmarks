# editio-bench v3 — design

Status: working draft, 2026-10-17. v2 (`docs/editio_bench_v2_design.md`,
`editio-bench/data/benchmarks_v2.json`) is frozen and untouched; v3 lives in
its own files.

## 1. Aim

v2 runs the edition pipeline on one page of Codex Marchalianus, with page
lists, witnesses, sigla, verse labels and reference texts written into the
benchmark. v3 runs the same steps on **any** text. The benchmark is told only
*which section of which manuscript*; everything else (script and language,
diplomatic and normalization standards, reference system, comparators,
images, what is applicable at all) is worked out by the **tested model** at
step 0. Step 0 is run by the same model as the later steps and is part of what
is scored. The intended range runs from a Tibetan Buddhist block print to an
Etruscan inscription.

Ken's requirements (2026-10-17):

- No hard-coded conditions or tests: no page lists, titles, witnesses, verse
  labels, Rahlfs, versions, ground truth or sigla in the benchmark.
- Step 0 is run by the tested model and scored.
- Cascaded mode: only the final output is scored.
- The tested model alternates with a helper (agent or human) that fetches
  what it asks for.
- Mixed-model pipelines must remain possible (one model per stage).

## 2. Two tracks, one skill, one scorer

| | Track A (main) | Track B |
|---|---|---|
| Harness | `editio_bench/v3.py`, no agent | Hermes or Claude Code |
| Models | one default, any stage overridable (`--stage-model`) | one model |
| Instructions | the skill, split by the runner into stage prompts | the whole skill file |
| Materials | helper fetches between calls; run pauses | the agent fetches itself, under the helper rules |
| Output | `edition.xml` | `edition.xml` |

Both tracks read `editio-bench/v3/skill/scholarly-edition/SKILL.md`, so a
change to the instructions changes both. The scorer sees only the final
`edition.xml` (plus run cost and latency), so the two tracks are directly
comparable.

## 3. Files

| Path | What |
|---|---|
| `v3/skill/scholarly-edition/SKILL.md` | The single source: common rules, one section per stage, Track B notes |
| `v3/helper/HELPER.md` | Rules for the helper (person or agent) |
| `editio_bench/v3.py` | Track A runner: `start`, `resume`, `status` |
| `v3/items/<id>.json` | An item: `id`, `witness`, `section`, `target_language`, `notes`; plus `withheld` (helper only) and `reference` (scorer only) |
| `v3/library/` (gitignored) | Shared fetched sources, so the same request gets the same files across runs |
| `v3/runs/<run>/` (gitignored) | `state.json`, `stages/NN_<stage>/`, `materials/Rn/`, `HELPER_BRIEF.md`, `calls.csv`, `edition.xml`, `summary.json` |
| `v3/references/<id>/` (not yet built) | Hidden reference edition and rubric, scorer only |

The model never sees `withheld` or `reference`; the runner copies only the
public item fields into the run state.

## 4. Stages

Fixed names, in order: **orient, plan**, catalogue, layout, transcribe,
reread, normalize, annotate, entities, collate, apparatus, translate,
parallels, commentary, assemble.

- **orient** (step 0a). Identifies the witness and section: each field is
  `{value, confidence, verify}`, plus `unknowns`. Writes STANDARDS (markdown):
  the diplomatic and normalization conventions, reference system, sigla and
  encoding choices appropriate to this tradition. Makes the first material
  requests.
- **plan** (step 0b). Writes a BRIEF for every later stage: `applicable`,
  `reason`, `goal`, `inputs`, `output`, `conventions`, `traps`, `checks`. This
  is the main prompt Ken asked for: the tested model writing the instructions
  that guide its own later steps. A stage may be declared not applicable (for
  example, no collation for a unique inscription), and the declaration is
  itself scored.
- **catalogue … commentary**. Each receives the stage text from the skill,
  the identification, the standards, its own brief, the notes, the earlier
  outputs its brief names, and the delivered materials; each returns a TEI
  fragment.
- **assemble**. Returns the full TEI document and may use
  `<include stage="NAME"/>` placeholders, which the runner splices in
  mechanically. The runner checks well-formedness and allows two repair
  rounds.

Any stage may return `PLAN CHANGES` to revise later briefs. Its own
instructions carry forward; the benchmark adds none.

### Response format

Blocks delimited by `=== NAME ===` lines. Common blocks: `REQUESTS` (a JSON
list of `{need, why, form, kind ∈ image|text|data|fact, for_stages,
fallback}`), `PLAN CHANGES`, `NOTES` and `STATUS` (`done` / `need_materials` /
`not_applicable`). The stage blocks are `IDENTIFICATION` and `STANDARDS`
(orient), `BRIEFS` (plan), and `WORK` (all others).

### Evidence over memory (common rules)

These are general and apply to any tradition; they come from what went wrong
in v2 and the Obadiah pipelines:

- The witness is the authority; beware reciting the standard text.
- Never claim to have seen what was not delivered.
- Never invent sources: cite a delivered material or mark the claim "from
  memory, unverified".
- Verify anchors (titles, running headers, numerals, start and end of the
  section) against the images before relying on them.
- Check that reference labels are aligned.
- Declare absences (no extant original-language text, a lacunose witness).
- State confidence.

## 5. The helper

The helper is literal and neutral (`v3/helper/HELPER.md`):

- It fetches exactly what was asked, in the form asked.
- It locates only by external metadata (catalogue records, canvas labels,
  IIIF ranges, tables of contents), never by reading the witness.
- It does not interpret: no transcription, translation or summary.
- It never delivers a withheld source or anything derived from one.
- Every delivery has a `RESULT.md` with status (`fulfilled | partial |
  unavailable | withheld`), provenance and what was not found.
- The shared library keeps deliveries consistent across models.

Fulfilling requests well is the model's job: asking for the right image range,
the right comparator, an edition that actually exists. The helper's budget is
the runner's: 10 requests per call, 40 per run, 3 rounds per stage, 12 images
and 300k characters of text per call.

## 6. Runner behaviour (Track A)

```bash
python -m editio_bench.v3 start --item v3/items/q_isaiah_p175.json --model google/gemini-3.8-flash --run-dir v3/runs/gflash-1
python -m editio_bench.v3 resume --run-dir v3/runs/gflash-1
python -m editio_bench.v3 status --run-dir v3/runs/gflash-1
```

- Exit 0 done; exit 3 waiting for the helper (`HELPER_BRIEF.md` written); exit
  1 error.
- Reasoning effort escalates none → low → medium → high only when a model
  rejects the lower setting; `summary.json` records the effort requested and
  the efforts used.
- Calls are cached in the shared SQLite cache (kind `v3_stage_<effort>`);
  every call is logged to `calls.csv` with model, tokens, cost and latency.
- The run records the skill's SHA-256, so scores can be tied to a skill
  version.

## 7. First test: Q p. 175 (Isaiah 1:16b–24a), Gemini 3.8 Flash

Run `v3/runs/gflash-1` (2026-10-17), Track A, `google/gemini-3.8-flash`,
effort none (escalated to low): finished, 16 calls, $0.4335, 419.3 s.

- Requests: 4, of which 1 unmet.
  - R1 page images: the BAV manifest has two canvases labelled for p. 175,
    and both were delivered.
  - R2 catalogue record: partial.
  - R3 Ziegler: unavailable (no open copy).
  - R4 Swete vol. III: delivered as uncorrected archive.org OCR.
- Output: a well-formed `edition.xml` (68 KB) with diplomatic, normalized,
  apparatus (18 `app`), translation, parallels and commentary divisions, and
  witnesses Q, Qmg, B, S, A and Swete. assemble needed one repair round for a
  duplicate `xml:id`.

Errors visible without a scorer, which the scorer must catch:

- The diplomatic division uses `choice/orig/reg`, putting normalized Greek
  inside the diplomatic text.
- At 1:23 it reads ΟΥ ΚΡΙΝΟΝΤΕϹ: the model recited the standard text instead
  of reading Q's singular εὖ, which is the trap the page was chosen for.
- At 1:24 it reads ΟΥΑΙ ΟΙ ΙϹΧΥΟΝΤΕϹ ΙΗΛ· ΟΥΑΙ ΓΑΡ ΠΑΥϹΕΤΑΙ. The v2 ground
  truth has Οὐαὶ οἱ ἰσχύοντες Ἰσραήλ· οὐ παύσεται γάρ. Israel is kept, as the
  nomen sacrum ΙΗΛ expanded to Ἰσραήλ; the error is ΟΥΑΙ for the negation ΟΥ.
  (An earlier version of this section said Israel was lost; that was wrong.)
- The plan stage made confident claims about Q that no delivered material
  supports.

So the pipeline works end to end, and the output looks plausible while
containing exactly the errors v2 measures.

## 7a. RELS 398 labs tests (2026-10-17)

Gemini 3.8 Flash, Track A; v3 improved after each project.

- **Ace**: stale orient identification carried forward; recitation from memory;
  plan seeded readings later "confirmed"; a confabulated `<add>`; duplicate
  includes. Fixed: plan may replace the identification; independent blind
  reading before reread; "do not write the text before you read it" and
  "checking is not confirming" rules; duplicate-include check.
- **Andromeda** (NSA RG 1 vol. 430 no. 2, bilingual 1752 broadside): 21 calls,
  $0.8592, 778.7 s; well-formed edition. Orient described a signed parchment
  treaty from memory, all `high` → runner now rejects `high` confidence before
  any material is delivered (`unearned_confidence`). Plan corrected the
  identification from the image. Diplomatic text close to the image (long s,
  date, imprint). Problems: the independent reading supplied lost text with
  `resp` to a source it never saw; 30 `#` pointers in the edition resolved to
  nothing; the apparatus collated the proclamation against the treaty it
  quotes and listed the French column as variants; annotate failed 3 times on
  the same unlocated XML error. Fixed: independent reading records gaps and
  never supplies; collate defines a witness (same text) vs a related text
  (parallels) and a same-witness language version; assemble rejects dangling
  pointers (`dangling_pointers`); XML errors now quote the text around the
  error.
- **Jay** (Houghton MS Am 1118.7, p. 1; digital object urn-3:FHCL.HOUGH:1121650).
  The shelfmark names a collection of ~30 components, so "p. 1" was
  ambiguous. The item now adds the digital object identifier; the first run
  is kept as `runs/jay-gflash-0-ambiguous-item`. Item rule: the witness must
  name a unique physical unit by the repository's own identifier, not by a
  content description. Run `jay-gflash-1`: 20 calls, $0.4101, 393.3 s;
  3 requests, all met; well-formed edition. Problems:
  - p. 1 ends "and Sugar". normalize recited the familiar continuation of the
    recipe ("together add eggs without beating … milk pan if full"), and
    annotate and entities carried it on. That text is on no delivered page.
  - translate produced an English-to-English paraphrase.
  - 9 parallel notes did not say where they came from; 4 quotations were from memory
    (other recipes, a Dickinson poem).
  - transcribe over-encoded (expansions in the diplomatic layer).
  - The reread response was lost to a parser bug: an empty closing
    `=== STATUS ===` header overwrote the block. Fixed in `parse_blocks`.

  Fixes:
  - `words_not_in_witness`, run after normalize, annotate and entities. It
    flags any 8-word window with more than 4 words that are neither in the
    diplomatic text nor marked as added (`supplied`, `expan`, `reg`, `corr`,
    `note`). Folding letter forms and matching unspaced substrings keeps it
    quiet on scriptio continua. It flags exactly Jay's invented continuation
    and nothing in the Ace, Andromeda or Isaiah runs.
  - normalize: every word must come from the diplomatic transcription; where
    the witness breaks off, so does the edited text.
  - translate: render only what the text says; if the text is already in the
    target language, return `not_applicable`. `same_language_translation`
    enforces this (it also flags Andromeda's English-to-English translation).
  - parallels: each note names the delivered material it rests on or says
    "from memory, unverified", and quotes only from delivered material.
    `unsourced_parallels` enforces this.
- **Olyvia** (Miller & Miller, 13 Apr 2024, lot 291; letter dated "Feb 13th.
  67"). The item names the auction house, sale, lot id and the date the lot
  description uses. Run `olyvia-gflash-1`: 19 calls, $0.9428, 465.4 s; R1
  (21 images, the description and the lot page) and R2 (four press
  articles; the Woolaver books are in copyright) both delivered; 0
  failures. Repairs: orient once (unearned `high`), assemble twice
  (duplicate `xml:id`, dangling pointers). Plan correctly found the letter
  (image 11, a two-page spread). Findings:
  - **Image over-attachment.** Briefs named only "R1", so every later stage
    got the first 12 of 21 images (about 50k tokens), and image 11 was only
    just included. Fixed: briefs may name single files (`"R1/11_291_11.jpg"`),
    and only those are attached (`files_for`). A stage gets every delivery
    only when its brief names no inputs at all; before, it did whenever the
    brief named no request id.
  - **Diplomatic accuracy** (judged against the image). Better than the
    student transcription at "do 5." (not 15) and in omitting a spurious line.
    Errors:
    - a blacked-out, illegible deletion was filled with a guess ("more");
    - a left-margin insertion with a caret was given `place="above"`;
    - "good," was read as "good.";
    - "wan't" became "want";
    - the date became "Feb 13th. 67" (the image has "13-67" with "th" above).
      It matches the item text and the lot description, so the item's
      identifying date probably primed it.

    Fixed in transcribe: keep the writer's spelling, word division and
    punctuation, even slips; an illegible cancelled word is
    `<del><gap reason="illegible"/></del>`.
  - **Correlated independent reading.** It shared these errors and also
    normalized ("beable" → "be able"), so it is not independent evidence. It
    now gets the same keep-the-spelling rule.
  - **Brief overrode skill.** translate wrote an English paraphrase that adds
    content ("carload of visitors", "six paintings") and cited its own brief
    over the skill. New common rule: a brief may narrow a stage's work but
    never ask for what the stage's instructions forbid. The
    same-language check also stops it.
  - **Citing unseen files.** Two parallel notes cited images 18 and 19, which
    the 12-image cap had kept out of every prompt. They quoted them in period
    spelling ("I have got myself A trailer…", "my feets or head…"), and gave
    one an invented date (19 Dec 1966). The only source was the lot
    description's paraphrase. `unsourced_parallels` passed them because they
    named R1. Fixes:
    - the runner records every file it shows (`state["shown"]`);
    - `unseen_citations` (parallels and commentary) rejects citations of
      delivered files that were never shown;
    - `unverified_quotes` (parallels) rejects a quotation unless at least 60%
      of its word pairs occur in a shown text file or in the witness, or its
      note cites a shown image. On the saved runs this passes Andromeda's
      quotes from noisy OCR (0.83–1.00) and Isaiah's quotes from Swete
      (0.89–0.92). It fails the Olyvia inventions (0.33, 0.50) and quotes
      from memory: Isaiah's Psalm, Jeremiah and Revelation quotes, Andromeda's
      Cornwallis proclamation, and Jay's recipes and poem.

    The skill now says that a file marked not attached is unseen.

Not yet done: rerun the earlier items with the improved v3, and score any of
it (the scorer and references are in a separate, uncommitted session).

## 8. Not yet built

1. **Scorer.** A fixed judge model, with a rubric drawn from a hidden
   reference edition (`v3/references/<id>/`), applied to `edition.xml` alone.
   The rubric would score per stage-equivalent division and include step 0
   (identification, standards, applicability declarations). It would add a
   deterministic layer where a reference exists (diplomatic CER against the
   reference, TEI validity) and needs Gate 1 review before any score is cited.
   For Q p. 175, the reference can be derived from the v2 ground truth.
2. **Track B harness.** Install the skill in Hermes or Claude Code with the
   helper rules as the fetching policy, and the withheld list enforced by
   the harness (blocked domains or paths) rather than by trust.
3. **More items**, deliberately unlike Q, to test the "no hard-coding" claim:
   a Hebrew codex, a Latin palimpsest, an inscription, a non-Western text.

## 9. Open rulings for Ken

These are recorded in `LEDGER.md` §4 and are not decided here.

1. **Published edition: withhold or allow?** Should the helper deliver the
   standard critical edition of the text (for Q, Ziegler) if it is openly
   available? Allowing it makes the collation realistic but lets a model copy
   the standard text into the diplomatic transcription. Recommendation:
   withhold editions of *this witness*; allow editions of the *text* only as
   comparators, and score recitation in the diplomatic text.
2. **Separate step 0 score?** Report orient + plan as a diagnostic sub-score
   alongside the cascaded final score. Recommendation: yes, reported
   separately and never mixed into the main score.
3. **Item granularity.** Should `section` name the page (as now: "p. 175
   (Isaiah 1:16b–24a)") or only the passage, leaving the model to find the
   page? The page-only form tests locating; the passage-only form is harder
   and depends more on the helper's metadata.
