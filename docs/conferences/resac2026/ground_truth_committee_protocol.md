# Ground-truth committee protocol (IDG Paleo Bench work)

Status: working protocol, 2026-12-15. Applies to every page whose
transcription will serve as benchmark ground truth.

## Why this exists: the 2026-12-15 f. 3v audit lesson

On 2026-12-15 the Latin ground truth for Vat.lat.629 f. 3v was audited
against the page image, line by line, after a single-pass transcription
had been used for scoring. Column 1 alone yielded **at least 18
substantive misreadings plus a run of encoding errors** — dropped and
mis-encoded abbreviation marks, superscript -us/-ur written as an
overlined "t", e-caudata encoded three different ways — and an external
count put 29 residual errors in its 324 words
(`isidore_col1_ground_truth_audit_2026-12-15.md`, same directory). A
second same-day round and a column-2 audit found dozens more, including
errors a first careful re-read had missed. Every model score computed
against the uncorrected text had to be recomputed.

Lesson: a single transcription pass by a single reader is not ground
truth, however expert. Ground truth for this project is a *committee*
product: two blind transcribers, machine-generated disagreements,
adjudication against the image, and a preserved disagreement log.

## Roles

- **Transcriber A and Transcriber B** — two readers, working
  independently and blind to each other's transcription. Neither sees
  the other's file, and neither works from a model output: humans
  establish ground truth (project rule; the research is not about
  human transcription error).
- **Adjudicator** — a third reader (may be the PI) who rules on every
  disagreement by looking at the image, not by preferring a
  transcriber. The adjudicator does not rewrite either transcription;
  rulings are recorded in the disagreement log (below).
- **Freeze owner** — the person who versions the adjudicated text as
  the ground truth of record and triggers re-scoring. In practice Ken
  (PI) or the lead URA, named per page in the page record.

## Page record (completed before transcription starts)

One record per page, stored with the transcription files:

| Field | Values / notes |
|---|---|
| `siglum`, folio/page | e.g. Vat.lat.629 f. 3v; Vat.gr.2125 p. 11 |
| `image_type` | `colour` / `microfilm` / `greyscale` / other — rankings must not rest on one page per language, and image type must be recorded so colour-vs-microfilm difficulty is visible |
| image source | IIIF image URL or local file path actually read |
| `transcriber_a`, `transcriber_b` | named reader IDs (no anonymous passes) |
| adjudicator | named reader ID |
| date(s) | transcription and adjudication dates |
| GT version | frozen file name + date once adjudicated |

## Procedure

1. **Blind double transcription.** Each transcriber transcribes the
   whole page (all columns, line by line as laid out) from the image
   alone, following the layer conventions for the corpus (diplomatic
   vs normalized; abbreviation marks, superscripts, and letterforms
   such as ſ/s and ꝑ/ꝓ/p̄ recorded, not silently expanded).
2. **Mechanical reconciliation.** Run
   `scripts/reconcile_transcriptions.py` on the two files. It aligns
   words line by line and emits every disagreement with a stable word
   ID `L<line>.<pos>`:

   ```sh
   python3 scripts/reconcile_transcriptions.py \
       transcriber_a.txt transcriber_b.txt \
       --id-a <name> --id-b <name> \
       --tsv disagreements.tsv --json disagreements.json
   ```
3. **Adjudication against the image.** The adjudicator works through
   the disagreement list word by word, image open, and records a
   ruling per word ID: A's reading, B's reading, or a third reading,
   with a one-line rationale where the letterforms/abbreviation are
   the issue. Latin attention list from the f. 3v audit: -us/-ur
   superscripts, ꝑ/ꝓ/p̄, e/æ/ę, ſ/s. Readings that remain genuinely
   uncertain are marked uncertain in the log and the GT (never silently
   resolved); systematic open questions (e.g. ſ/s normalization) are
   logged as project-level decisions, not settled per word.
4. **Spot-check the agreements.** Agreement is not proof: both readers
   can misread the same letterform the same way. The adjudicator
   re-reads a sample of *agreeing* lines against the image as well —
   the 2026-12-15 round 1 missed errors that round 2 caught.
5. **Freeze and re-score.** The adjudicated text is versioned as the
   ground truth of record (both raw transcriptions and the log are
   kept alongside it). Any benchmark scores computed against a prior
   GT version are recomputed from the frozen text and the old scores
   marked superseded — never quoted again.

## Disagreement log

One row per disagreement (the reconcile script's TSV/JSON output),
extended by the adjudicator with the last three columns:

| Column | Content |
|---|---|
| `word_id` | `L<line>.<pos>` (transcriber A's numbering) |
| `line`, `pos_a`, `pos_b` | line number and word positions in each file |
| `kind` | `substitution` / `insertion` / `deletion` |
| `a`, `b` | the two readings (`transcriber_a`/`transcriber_b` give the reader IDs) |
| `ruling` | adjudicated reading (may differ from both) |
| `adjudicator`, `date` | who ruled, when |
| `rationale` | image note, e.g. "superscript -ur, cf. audit §B"; empty only for mechanical line-break cases |

The log is the audit trail for the ground truth: anyone can re-derive
the frozen GT from the two blind transcriptions plus the log, and see
exactly where and why the committee decided.
