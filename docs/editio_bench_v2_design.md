# editio-bench v2: design proposal

Status: **p. 175 package built, 2026-10-13; GT awaits Gate 1.** Ken's rulings of 2026-10-13 are recorded in LEDGER §2 and summarized at the end. v1 (the 13-task clean suite in
`editio-bench/data/benchmarks.json`) stays frozen as the RESAC numbers of record.

## The idea

v1 tests 13 separate tasks on three manuscripts. Most of those tasks have a single prompt and thin ground
truth: one paragraph to translate, one collation, one header.

v2 takes one witness, Isaiah in Codex Marchalianus (Q, Vat. gr. 2125), through the whole edition pipeline
taught in RELS 398. Each step has human ground truth from Ken's edition:

| Source (in `Research/Isaiah/Codex Marchalianus/`) | What it gives v2 |
|---|---|
| `22125.txt` / `Digital Codex Marchalianus.txt` | Near-diplomatic transcription, verse by verse (1,184 verses). It keeps itacisms (ΐδεν, βασιλία), nomina sacra (Κς, Ιλημ, Ιηλ) and corrections given as "first reading, corrected reading" (βασιλία βασιλεία). |
| `Q Text.docx` (`Q Text.md`, `q_text.tsv`) | Normalized text (accented and punctuated after Rahlfs and Swete, earliest intelligible reading) with a **positive apparatus of 2,873 units** against S, A, B, R, Z, including correctors (S\*, Sca, Scb3, Q\*, Qc). |
| `Q Translation.docx` | A "woodenly literal" English translation with consistent lexical choices and transliterated names (Ioudaia, Ierousalem, Ozias). Its sense-unit headings segment the text, and its footnotes give reception and cross-references (NT, Barnabas, Justin, Irenaeus, Eusebius *Comm. Isa.* …). |
| `Q Introduction and Commentary.docx` (`.md`) | The manuscript description, scribes, correctors, orthography and divisions (for cataloguing), plus a commentary for each sense unit. |
| `Page Index.docx` | Page-to-verse map, pp. 173–337 (e.g. 173 = Isa 1:1–8). |
| `Isaiah_Comparison.tsv` | MT, Q, a literal Greek rendering of MT, and a Hebrew retroversion of Q, one row per verse. |

## Steps

The steps are the RELS 398 pipeline (`RELS/398/SESSION_CONTENT_SPEC.md` §1.1, Modules 2–15). Each row
says whether the ground truth already exists, and how the step would be scored.

| # | Step (RELS 398 module) | Input | Ground truth | Scoring | GT ready? |
|---|---|---|---|---|---|
| 1 | Catalogue (M2) | Page image, the Introduction's Description/Scribes/Discovery/Publication text, and a fixed `msDesc` skeleton | Majority of three models per skeleton slot, valid TEI only (Ken ruling) | RNG validation, skeleton kept, attribute match, prose chrF | Consensus, Gate 1 |
| 2 | Image / layout (M3) | Page image | Page Index (verse range per page) | Exact verse-range match, which is deterministic | **Yes** |
| 3 | Transcribe, diplomatic (M4) | Page image | `22125.txt`, cut by Page Index, keeping the first hand (Q\*) where a correction follows | CER with accents stripped and the existing Greek majuscule folds | **Yes**, after the correction pairs are tagged. See Q1 |
| 4 | Reconcile (M5) | Two transcriptions that disagree | Same as 3 | CER of the adjudicated text, plus the share of disagreements resolved correctly | Derived from 3 |
| 5 | Regularize / normalize (M6) | Diplomatic verse | `q_text.tsv` verse | CER/WER, plus accuracy at decision points (itacism, nomina sacra, choice of corrector) | **Yes** |
| 6 | Parse: lemma + MSD (M8) | Normalized verse | `eliranwong/LXX-Rahlfs-1935` (CCAT data, CC BY-NC-SA 4.0; Ken sent the CCAT declaration 2026-10-13), aligned to Q by `scripts/parse_gt_v2.py`: 157 words, 26 audited corrections to the raw lemma/code, 2 Q-only words (1:23 εὖ, χήρας) | Lemma accuracy, per-feature F1 | Derived, Gate 1 |
| 7 | Named entities (M9) | Normalized verse | Majority of three models per span and tag (Ken ruling), with one override: Ἰσραήλ at 1:24 is `<name type="people">`, not `orgName`. @ref from TIPNR (STEPBible) | Entity F1, typed F1, @ref match | Consensus + override, Gate 1 |
| 8 | Collate (M14) | Q text + three outside witnesses for the page: S (Ken's Sinaiticus transcription), A (Ottley), B (Swete) | The 13 apparatus units on p. 175 | **Recall** against those units, plus judge review of extra units (the apparatus is partial, so extra units are not automatically false positives) | Once the three witness texts are in hand |
| 9 | Apparatus (M15) | Output of 8 (or the GT alignment) | Footnotes converted to TEI `<app>/<lem>/<rdg wit>` | Lemma match, reading match, witness-set Jaccard, count of invented sigla | **Yes** |
| 10 | Translate + align (M11) | Normalized verse | Ken's translation | Judge panel + chrF against Ken, plus checks that the model follows the stated name and lexicon conventions | **Yes** |
| 11 | Cross-references / reception | Verse | Translation footnotes | Precision/recall on normalized references, with a penalty for invented citations | **Yes** |
| 12 | Commentary (M12) | Q, MT, translation for a sense unit | The commentary entry as published on Pressbooks on 2023-01-17, turned into a checklist of the points it makes | Judge scores the checklist, plus PLAN.md's deterministic gate: every Greek or Hebrew word quoted must occur in that verse's Q or MT | **Yes** (2023 version). See Q4 |

Two steps are left out: Rendering (M7, XSLT/HTML) and Consolidation (M10, git/CI). They test tooling rather
than philology.

### Witness texts for step 8

The apparatus is partial (see Q2), so S, A and B cannot be rebuilt from it. Use three real outside texts
instead (Ken ruling):

| Siglum | Source | Location | Local page file (`Research/Isaiah/Codex Marchalianus/witnesses/`) |
|---|---|---|---|
| S | Ken's Sinaiticus transcription (diplomatic, first hand) | OneDrive `LXX/Sinaiticus Transcription.docx` (StFX) | `S_p175.txt` |
| A | Ottley's text of Alexandrinus | SharePoint Isaiah845 `General/Isaiah/Ottley Isaiah 1.docx` (Ken: use a transcription file, not the scan `Ottley Text.tif`) | `A_p175.txt` |
| B | Swete's Vaticanus | SharePoint Isaiah845 `General/Isaiah/Swete Isaiah 1.docx` | `B_p175.txt` |

Each page file holds whole verses 1:16–24; p. 175 itself runs from mid-1:16 (γένεσθε) to mid-1:24 (ἐν τοῖς
ὑπενα-). Leave R and Z out of the inputs: Ziegler is under copyright (PLAN.md: cite readings only).

The page image is `Research/Isaiah/Codex Marchalianus/page/175.jpg` (3103×5000, from the IIIF URL above,
`/full/3103,/0/default.jpg`). It is © Biblioteca Apostolica Vaticana: keep it out of the public repo and
record only the URL, as v1 does for 4Q530.

#### Check of the 13 p. 175 units against the witness files (2026-10-13)

A and B agree with the apparatus at every unit. (The A file has one typo against Ottley's printed page: ἑκοιμήθη for ἐκοιμήθη in 1:21, not an apparatus unit.) S agrees except:

| Unit | Apparatus | S file reads | Problem |
|---|---|---|---|
| 1:17 ῥύσασθε | QcSABRZ; ῥύσασθαι Q\* | ρυϲαϲθαι | S has the Q\* spelling but is cited for the lemma |
| 1:19 θέλητε | QSBRZ; θέλετε A | θεληται | S spelled -αι, cited for the lemma |
| 1:20 θέλητε | QcSABRZ; θέληται Q\* | θεληται | S has the Q\* spelling but is cited for the lemma |

The apparatus treats αι/ε as a variant for Q\* but as orthography for S. **Ken ruling (2026-10-13): follow the
transcription file, not the apparatus.** S's spelling counts as agreeing with Q\*, so the step-8 ground truth
for these units is S = Q\* at 1:17 and 1:20, and S ≠ A at 1:19 is unchanged (S θεληται, A θέλετε).

## Build (2026-10-13)

`editio-bench/scripts/build_benchmarks_v2.py` builds the p. 175 package from the files in
`Research/Isaiah/Codex Marchalianus/` and asserts each value it takes from them, so an edit to the
edition breaks the build instead of silently changing the benchmark.

| Output | Contents |
|---|---|
| `data/benchmarks_v2.json` | 14 tasks in the v1 schema, run with `editio-bench phase --benchmarks data/benchmarks_v2.json` |
| `data/v2/p175_gt.json` | Structured GT for each step, read by `scripts/score_v2.py` |
| `data/v2/sources/commentary_1_16-24_pressbooks2023.txt` | The public commentary text the step-12 checklist was drafted from (CC BY) |
| `data/v2/consensus/` | Steps 1 and 7 GT: each model's raw answer, per-field votes, flags, Wikidata label checks (`scripts/consensus_v2.py`) |
| `data/v2/schema/msdesc.rng` | The TEI msDesc customization used in RELS 398 (TEI 4.6.0, CC BY 4.0) |
| `data/v2/images/` (gitignored) | The BAV page image, fetched from IIIF at run time |

Tasks: steps 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12 (two units, 1:16–20 and 1:21–24) and two memorization
probes (text and translation of 1:21–24); superseded by the K/S split below. All tasks run isolated: each
gets the GT output of the step before it.

Choices made while building (within Ken's rulings):

- `22125.txt` corrects twice in 1:20: θέλητ[αι→ε] and εἰσακούσητ[αι→έ]. The second has no apparatus
  note. Both are tagged, so the page has **five** corrections (1:16, 1:17, 1:18, 1:20 ×2).
- At 1:19 the S file reads θεληται but the apparatus cites S for the lemma θέλητε. Under the "file wins"
  ruling, the scorer accepts S with the lemma or as its own reading θέληται.
- A's input drops Ottley's square brackets around the 1:22 plus (they are not a lacuna) and corrects the
  docx typo ἑκοιμήθη → ἐκοιμήθη at 1:21.
- Step 4 uses two synthetic transcriptions, each with five injected errors (one is the Rahlfs οὐ at 1:23).
- The collation prompt gives Q's normalized text with each first-hand reading in brackets. Differences the
  partial apparatus does not record (S's itacisms, 1:21 Σειών S B, movable ν) are listed in the GT as real,
  so the judge does not count them as invented.
- The step-12 checklist is a **draft** for Gate 1 (`verification_status: DRAFT_GT_GATE1`).
- Steps 1 and 7 GT come from `scripts/consensus_v2.py` (`CONSENSUS_GT_GATE1`). The catalogue prompt fixes
  the `msDesc` skeleton so answers can be compared slot by slot (66 slots); values are compared without
  accents, case or punctuation. An invalid answer has no vote. With no majority, a prose slot takes the
  answer closest to the other two (chrF) and an attribute takes the best-ranked model's value, flagged.
  The 2026-10-13 run: 18 catalogue flags (17 prose, plus `provenance[1]@notAfter`, where the Introduction
  itself gives both "around" and "before" the twelfth century); NER unanimous on five spans and tags, no
  @ref majority (three of four offered QIDs are wrong).

`scripts/score_v2.py --selftest` checks that the GT, written as an answer, scores perfectly, and that two
negative controls register (a transcription with Rahlfs's οὐ at 1:23; transcriber 1's uncorrected text).

## Knowledge (K) and structure (S) tests (Ken ruling, 2026-10-13)

Each step has two tests:

- **K, knowledge production**: what the model already knows. For the catalogue, that is the
  manuscript facts and TEI practice, with no facts and no skeleton given. Other steps give the
  previous step's GT, as before.
- **S, structure**: the step's information is given, with the desired structure (a skeleton derived
  from the gold document: values blanked to "…", repeated siblings collapsed to one exemplar plus a
  count). The model must return a complete TEI document with a `teiHeader` that validates against
  `tei_all` (`data/v2/schema/tei_all.rng`, TEI P5, CC BY 3.0 / BSD-2). Scored by validity, header
  presence, and F1 over (path, attributes, text) tuples in header and body.

27 tasks: 13 K (steps 1–12, commentary in two units), 12 S, and the 2 memorization probes. Named
entities use TIPNR ids (`tipnr:LORD@Gen.1.1-Rev`, `tipnr:Jerusalem@Gen.14.18-Rev`,
`tipnr:Israel@Gen.25.26-Rev`); TIPNR is not redistributable, so `TIPNR.txt` stays gitignored.

## Two ways to run it

- **Isolated.** Each step receives the *ground-truth* output of the step before it. This measures how good
  a model is at each step on its own, which is what v1 measures.
- **Cascaded.** Each step receives the *model's own* output from the step before it: image → diplomatic →
  normalized → collation → apparatus → translation. This measures how errors compound, which v1 cannot
  measure. It also gives empirical numbers for the paper's 90/10/1 claim.

## Sample: one page (Ken ruling)

The benchmark runs on **one page: p. 175, Isa 1:16b–24a** (IIIF canvas 356 of
`https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json`, image
`Vat.gr.2125_0357_pa_0175.jp2`). Ken asked for a page free of text/apparatus disagreements. This one is the
best of the clean candidates:

- **No disagreement.** All 13 apparatus units on the page agree with the printed text, and none is malformed.
  Page 173 (1:1–8) is out because of 1:4. Page 174 is clean but thinner on A and B variants. Page 176 has the
  messiest note in the chapter (1:29, six readings) and a stray "301" in a note.
- **Every unit is on the page.** The verse fragments that cross the page boundary (1:16a, 1:24b) carry no
  notes.
- **First-hand corrections for the transcription steps.** ρύσασθ[αι→ε] (1:17), διελεγχ[ῶ→θῶ]μεν (1:18) and
  θέλητ[αι→ε] (1:20). The first line also corrects γενέσθ[αι→ε]. These are scored as Q\* vs Qc decisions in
  steps 3–5.
- **Balanced witnesses for collation.** S differs from Q at 4 units, A at 4 and B at 5. Some readings are
  additions (1:21 +καὶ ἀληθείας S\*; 1:22 +αἱ πόλεις ὑμῶν πυρίκαυστοι A), some substitutions (1:24 Ἰερουσαλήμ
  A) and one a transposition (1:24 Κύριος ὁ δεσπότης B).
- **A built-in recitation probe.** At 1:23 Q alone reads εὖ κρίνοντες, against οὐ SABRZ. A model that recites
  Rahlfs writes οὐ. 1:18 ("though your sins be as scarlet") is one of the best-known verses in Isaiah, so it
  tests recall against the image too.
- **A hard image.** There is heavy show-through from the verso and dense marginal hexaplaric notes. Those are
  realistic difficulties.

The memorization probe (below) runs on the same verses.

### Correction encoding in `22125.txt` (needed for steps 3–5)

`22125.txt` writes a correction in two ways:

- **Inside a word:** the stem, then the first-hand letters, then the corrected letters, separated by spaces.
  `ρύσασθ αι ε` = ρύσασθαι → ρύσασθε; `διελεγχ ῶ θῶ μεν` = διελεγχῶμεν → διελεγχθῶμεν.
- **Whole word:** the first reading, then the corrected reading (βασιλία βασιλεία).

Both forms have to be converted to TEI `<subst><del>…</del><add>…</add></subst>` before scoring. The
first-hand text and the corrected text can then each be scored.

## Research findings (2026-10-13)

Ken asked for these questions to be answered by research rather than put to him. Each answer gives its
evidence. Items that set ground truth are still recommendations until Ken records a ruling in LEDGER §2.

**Q1. Diplomatic GT.** `22125.txt` is the master transcription: accented, 1,184 lines, one verse per line,
with the verse number at the start of each chapter-initial line. `Digital Codex Marchalianus.txt` and
`THREAD.txt` are the same text with accents stripped. JSCS 2022 calls it "our new digital transcription and
collation of Q", which makes it Penner & Pass's own work. Its conventions are inferred from the data:

- A correction is written as first reading, then corrected reading (βασιλία βασιλεία; 37:26 οχυραις εχυραις).
- Nomina sacra stay abbreviated (κν, κς, ιλημ, ιηλ).
- A verse that crosses a page is split, matching the Page Index.

What has to be done: tag each correction pair in the GT and score only the first-hand text, so that a model is
not asked to infer a convention it was never told about. Scoring should strip accents because the manuscript
has none. The B-Greek thread (17 May 2021) confirms that the Academia "transcription" is really the normalized
edition. Ken: "We expand abbreviations, capitalize, add spaces, accents, and punctuation, and normalize
orthography." That makes it GT for step 5, not step 3.

**Q2. Is the apparatus exhaustive?** No. The Introduction calls it "partial", which is why step 8 was
redesigned above. Of the 2,873 notes, 2,843 cite a Q reading that can be parsed. The other 30 have formatting
slips: a missing semicolon or space, a Greek Β where Latin B is meant, or only Qmg. They need cleaning before
they can be converted to TEI.

**Q3. Which text is the authority?** `Q Text.docx` (last saved 2025-07-23). `q_text.tsv` and `Q Text.md`
derive from it. The alternatives are not candidates:

- `Text.docx` is the 2020 sense-unit draft with headings. It still has slips that Q Text fixes, e.g. 1:3 drops
  οὐκ.
- `Regularized.docx` (2025-07) is a different, regularized stage: πυρίκαυτοι, ἐπιλήμψεται, ἰδίας. It differs
  from Q Text in 147 verses and lacks 79.
- `Q Ceriani.docx` is not a text at all. It is an English translation of Ceriani's 1890 preface.

`q_text.tsv` needs repair before use: chapter numbers have leaked into verses (1:31 "2."), and 2:5–9 are
merged into one row.

Q Text also prints page numbers inline (e.g. "204", "235", "282"), which gives a second source for the Page
Index.

**Apparatus vs printed text.** A script compared every note's Q reading with the printed text. It accepted any
Q hand (Q, Q\*, Qc), because Ken prints the earliest *intelligible* reading: Q\* where it makes sense, Qc where
Q\* is a slip (ῥύσασθαι Q\* → ῥύσασθε). 2,819 notes agree. Of the 24 flagged, most are parser noise: inline
page numbers, word-order notes, (vid.). The real disagreements, checked against `22125.txt`:

| Verse | Printed text | Apparatus Q reading | `22125.txt` | Which is wrong |
|---|---|---|---|---|
| 1:4 | ἐγκατελίπατε | ἐγκατελίπετε | εγκατελιπετε | printed text |
| 23:6 | ὀλολύξετε | ὀλολύζετε | ολολυζετε | printed text |
| 3:24 | χιτῶνος | χιτῶνας | χιτωνος | note lemma |
| 37:26 (2nd note) | ὀχυραῖς | ὀχυροῖς Q\*; ἐχυροῖς Qc | οχυραις εχυραις | note copied from the previous note; should read ὀχυραῖς Q\*; ἐχυραῖς Qc |
| 44:17 | εἰργάσαντο | εἰγάσαντο Q\* | — | silent correction; needs a Qc or "corr." note |
| 26:15, 7:9 | πᾶσι, οὐδ' | πᾶσιν, οὐδὲ | πασι | movable ν / elision only |

Fix these in `Q Text.docx` before freezing the GT. That is Gate 1 work and needs Ken's sign-off, since it
edits his edition.

**Q4. Commentary authorship.** Use the version **published on Pressbooks on 2023-01-17** (CC BY 4.0, Pass &
Penner; pressbooks.atlanticoer-relatlantique.ca/isaiahincodexmarchalianus). It predates LLM drafting. A
paragraph-level diff against the current `Q Introduction and Commentary.md` (1,743 public paragraphs, 1,405
local) found:

- only **4 post-publication insertions**: two paragraphs on 1:2–3 ("G uses the present singular
  imperative…", "The choice of κτησάμενον…"), the Text|MT|Rahlfs|Swete|Ziegler table at 8:22, and the
  retroversion list ("Instead of יָמוּת, G read…");
- **11 partly edited paragraphs**.

Commentary GT is therefore the 2023 public text. The 15 changed paragraphs are excluded unless Ken claims them.

**Q5. Is it public?** Yes, so contamination is a real risk.

- The Introduction and Commentary have been on Pressbooks since 2023-01-17.
- The text and translation were posted on Academia ("Isaiah in Codex Marchalianus: Greek Text and Translation",
  academia.edu/48876991) and announced on B-Greek on 2021-05-17
  (ibiblio.org/bgreek/forum/viewtopic.php?p=36031).
- JSCS 2022 is published.
- No English translation was found on Pressbooks. The commentary quotes Q's Greek throughout.

Consequences:

1. Steps 5, 10 and 12 may test recall rather than skill, for any model trained after 2021–23.
2. Step 3 is safer: no diplomatic transcription of Q is public.
3. Add a **memorization probe**: give the model only a verse reference (no image, no Greek) and ask for Ken's
   reading or translation. A high score shows the model has seen the edition. Report it with every v2 run.
4. Weight the held-out split toward verses the commentary does not quote.

**Q6. Scope.** Isaiah only (Ken, 2026-10-13). The Latin and Aramaic tasks stay in v1.

## Governance

- Put v2 in its own files: `editio-bench/data/benchmarks_v2.json` and a separate sweep JSON and master CSV.
  v1's `PROVENANCE.md` entries and `clean_suite_master.csv` stay as they are.
- LEDGER §3's "Unified Suite Integrity" constraint names the v1 tasks. Adding v2 needs a Ken ruling recorded
  in §2.
- The three HITL gates apply to v2 unchanged. Steps 6, 7 and 12 need Demarquis's Gate 1 review before any
  run is cited.

## Ken's rulings (2026-10-13; recorded in LEDGER §2)

- **One page** without a text/apparatus disagreement. Selected: p. 175. The disagreements elsewhere are left
  for the edition itself.
- **Commentary GT:** the 2023 Pressbooks version.
- **Collation:** S, A and B as three outside witnesses.
- **Sinaiticus edition:** usable.
- **Scope:** v2 is Isaiah only, in separate files ("for now").
- **Steps 1 and 7 GT:** the per-element majority of the three best models, as long as it is valid TEI.
