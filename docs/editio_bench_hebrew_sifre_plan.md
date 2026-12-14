# Plan: a Hebrew page for editio-bench (Sifre Numbers, Vat. ebr. 32 f. 52v)

**Status:** research done 2026-12-14; nothing built. **Decision (Ken, 2026-12-14): the page is Sifre Numbers, Vat. ebr. 32 f. 52v.** The Mekhilta page is kept only as a fallback. All scores from it are
provisional until a Hebrew Gate 1 (a review of the ground truth by a
specialist) closes.

## Aim

Add a counterpart to Vat. gr. 2125 p. 175. It is the same twelve steps, in
v2.1 task form (`-k`, `-r`, `-s` and the memorization probes), on a page of
a medieval Hebrew manuscript.

It also serves as the "Hebrew codex" item that `editio_bench_v3_design.md`
§8.3 calls for. The v3 item names only the witness and the section; the
v2.1-form ground truth below becomes its hidden `reference`.

## The page

**Primary: Vatican, BAV, Vat. ebr. 32, f. 52v.** It holds Sifre Numbers
§§80–82 on Num 10:29–33: Jonadab son of Rechab and the fertile land of
Jericho; "the ark … went before them, three days' journey"; the parable of
men going out to war.

| What | Detail | Source |
| --- | --- | --- |
| The manuscript | 11th c., Italian square script; KTIV title "קובץ במדרש". Contains Sifre (Numbers and Deuteronomy) and Leviticus Rabbah | KTIV via mssearch `data/metadata/Vat.ebr.32.json`; mssearch works index |
| Standing | "generally treated as the best witness" of Sifre Numbers; it is the base text of Kahana's edition | encyclopedia.com (Sifrei Numbers); Magnes |
| Hand-checked transcription and layout | BiblIA (Stökl Ben Ezra et al. 2021): ALTO 4.2, 46 lines, regions and line polygons, file `Vat.ebr.32_0110_fa_0052v.xml` | Zenodo 5167263, CC BY-NC-SA 4.0 |
| Machine reading | MiDRASH has transcribed Vat. ebr. 32 (242 pages indexed) | mssearch `library.json` |
| Image | BAV IIIF: `https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.32/Vat.ebr.32_0110_fa_0052v.jp2/full/full/0/default.jpg` | BiblIA `catalogue.txt` |
| Critical editions | Horovitz, *Siphre ad Numeros* (Leipzig 1917; base text Venice 1546 with Vatican 32 and London 341 in the apparatus); Kahana, *Sifre on Numbers: An Annotated Edition* (Magnes, 2011–2015; base text Vatican 32, full apparatus and commentary) | alhatorah; Magnes; review on thetalmud.blog |
| Other witnesses | London 341 (BL), Oxford 151, Berlin (Tübingen) 1594.33, Firkovich II A 269 (8 leaves), Venice 1546 | encyclopedia.com |
| Hebrew text online | Wikisource (CC BY-SA) via Sefaria `Sifrei_Bamidbar` | Sefaria versions API |
| English | Shraga Silverstein (CC BY, on Sefaria); Sefaria Community (CC0); Neusner 1986 (in copyright; consult only) | Sefaria versions API |

**Backup: Vat. ebr. 299, f. 26v.**
- **Text:** Mekhilta de-R. Ishmael, Bahodesh 2–3 (Exod 19:9–11). It is a
  BiblIA *test* page, with 31 lines; ff. 25r–64v of the manuscript are the
  Mekhilta.
- **Editions:**
  - Horovitz–Rabin 1931, on a printed base;
  - Lauterbach 1933–35, Hebrew with English, which reportedly draws on
    Vat. 299.
- **English:** Silverstein, CC BY.
- **Drawbacks:**
  - Bahodesh is famous, so it carries a higher memorization risk.
  - Lauterbach's copyright status in 2026 is unclear.

**Rejected:** Vat. ebr. 31 (Sifra, 1073).
- Its KTIV record in mssearch is the wrong one ("Tanna de-be Eliyahu, 20th
  c."), so its metadata cannot be trusted without checking.
- Finkelstein's critical edition is in copyright.

## Ground truth, step by step

The steps follow `data/v2/p175_gt.json`.

| Step (v2.1 task) | Source of the ground truth | Work needed | Risk |
| --- | --- | --- | --- |
| 1 Catalogue (`catalogue-k`, `-s`) | The KTIV record; Kahana's and Horovitz's introductions on Vat. 32; the 1972 facsimile's English introduction | Fill a `<msDesc>` like the p. 175 one, with 20 core facts | Low |
| 2 Layout (`layout-r`, `-s`) | BiblIA ALTO: regions, 46 lines, which text is on the page (§§80–82) | Convert to the p. 175 layout fields | Low |
| 3 Diplomatic (`transcribe-r`, `-s`) | BiblIA ALTO text | Map BiblIA marks (`[/]`, `( )`, `'`, `˙`, `ייי`) to the GROUND_TRUTH_POLICIES diplomatic layer; check every line against the image; find **traps**, places where Vat. 32 differs from the printed text a model would recite (Horovitz's apparatus lists them) | Medium: BiblIA is public since 2021, so it may be memorized |
| 4 Reconcile (`reconcile-r`, `-s`) | Two transcriptions: BiblIA, and the MiDRASH machine reading of the same page | Obtain the MiDRASH reading through their request form (https://forms.gle/pDDFmT5xDZmKKFrv9), *not* their API; robots.txt disallows it. Fallback: run the CC BY Sofer Mahir/BiblIA kraken model locally to make the second reading | Medium: depends on MiDRASH's reply |
| 5 Normalize (`normalize-r`, `-s`) | Hand-made: expand the abbreviations (שנ' → שנאמר, יש' → ישראל, ת"ל → תלמוד לומר, ד"א → דבר אחר …), regularize spelling, add punctuation | Ken or an RA, checked against Kahana's text; "decision points" as in the Greek normalize scorer | Medium |
| 6 Parse (`parse-r`, `-s`) | No treebank covers this text, so made by hand: lemma, part of speech and morphology per word, drafted with Dicta tools and corrected by a person | About 400 words | **High effort**; needs a Hebrew specialist |
| 7 Entities (`ner-r`, `-s`) | People and places: Moses, Hobab or Jethro (קיני חתן משה), Jonadab son of Rechab, Benjamin, Jericho, Horeb, Mount of the Lord. Candidate authority records from STEPBible TIPNR, as in v2.1 | Small | Low |
| 8 Collation (`collate-r`, `-s`) | The variants of London 341, Oxford 151 and Venice 1546 against Vat. 32 for §§80–82, from Horovitz's apparatus, checked against Kahana | Get Horovitz 1917 (public domain; find a scan: HebrewBooks, Google Books; archive.org has only the 1966 reprint `siphredberabfasc0000unse`) and Kahana; check whether Kahana's full apparatus covers §§80–82, which falls in Behaalotekha (one review says the second half has only an interim edition) | Medium |
| 9 Apparatus (`apparatus-k`, `-s`) | The same variants, asked from memory | None beyond step 8 | Low |
| 10 Translation (`translate-r`, `-s`) | Silverstein (CC BY) as the reference, rubric points written by hand, Neusner consulted | Small | Low |
| 11 Reception (`reception-k`, `-s`) | Parallels and later uses: Kahana's commentary; Sefaria links (CC); Yalkut Shimoni, Tanḥuma, Mekhilta, Bavli on Jonadab or Rechab and the land of Jericho | List with exact references | Medium |
| 12 Commentary (`commentary-r` ×2, `-s`) | Rubric points from Kahana's commentary (paraphrased, not quoted) | Ken | Medium |
| Memorization probes | Ask for §80's text and for Silverstein's translation without the image | None | Low |

## What must change in the code

- **`scripts/build_benchmarks_v2.py`:** generate the Hebrew suite (prefix
  `v2-s32-…`) into a new `data/benchmarks_v2_1_hebrew.json`, or as a
  second page in v2.1. Ken decides; the recommendation is a separate file,
  so v2.1 scores stay comparable.
- **`scripts/score_v2.py`:**
  - `letters()` is Greek-tuned. Add a Hebrew mode:
    - strip niqqud and cantillation (U+0591–U+05C7);
    - fold final forms;
    - treat ׳ (U+05F3), ' and ˙ as one abbreviation mark;
    - count ייי, יי and יהוה as equal;
    - ignore the direction marks LRM and RLM.
  - `by_verse` keys on Isaiah verse labels. Key Hebrew units on the Sifre
    pisqa and the Numbers verse instead (for example `80:10:29`).
  - Change the transcription rubric weights for the new traps, in place of
    ευ at 1:23 and the `<subst>` corrections.
- **Judges:** check that the panel (gpt-6.1-terra and muse-spark-1.3, with
  sonnet-5.5 as tiebreak) can read rabbinic Hebrew. Run the judges alone on
  a few known-good and known-bad answers before any sweep; this is cheap.
- **Images:** as for p. 175, "fetched at run time, never committed"
  (Vatican copyright). The BnF images in BiblIA are in the zip but are not
  needed.

## Licences

| Material | Licence | Use |
| --- | --- | --- |
| BiblIA ALTO | CC BY-NC-SA 4.0 | Allowed for a non-commercial research benchmark. The ground truth files derived from it inherit NC-SA, so mark them and keep them apart from the CC BY data |
| BAV image | © BAV | Fetched at run time only |
| KTIV metadata | no licence stated | Facts only; cite |
| Horovitz 1917 | public domain | Apparatus may be transcribed |
| Kahana 2011–15 | © Magnes | Consult and cite; do not copy the text or the commentary into the benchmark |
| Silverstein translation | CC BY | May be used as the reference, with attribution |
| Wikisource Hebrew | CC BY-SA | Comparison only |
| MiDRASH reading | Unknown until they reply | Do not use before they reply |

## Steps and gates

1. **Get the sources.**
   - Download BiblIA (546 MB; only the catalogue and the three pages have
     been read so far, by byte range).
   - Get a Horovitz 1917 scan and access to Kahana (StFX library, or ILL).
   - Fetch the BAV image.
2. **Ken decides:**
   - Sifre f. 52v or the backup;
   - separate file or second page;
   - whether to send the MiDRASH request now; it is the same contact as
     THREAD3's `PLAN_midrash.md`, so one message can cover both.
3. **Build steps 1–3** (catalogue, layout, diplomatic), find the traps, and
   run a cheap smoke test with one free model to check the scorer's Hebrew
   mode.
4. **Steps 5–12.** Step 6 (parse) needs specialist time; budget for an RA.
5. **Hebrew Gate 1:** a specialist in rabbinic Hebrew reviews the ground
   truth. No score is cited before then; blog posts may cite scores marked
   provisional, as under the 2026-12-08 (e) ruling.
6. **Sweeps.** Name the models and the cost, and get Ken's yes before any
   paid run.

## Open questions this research could not settle

- ~~Whether Horovitz 1917 is online~~ **Resolved:** a public-domain scan is at
  Potsdam University Library (listed in the Deutsche Digitale Bibliothek as
  public domain):
  - whole volume: https://digital.ub.uni-potsdam.de/download/pdf/229222.pdf
    (70 MB; not downloaded);
  - table of contents: https://digital.ub.uni-potsdam.de/content/structure/229597;
  - the sigla and abbreviations section: `/download/pdf/229678.pdf`;
  - Behaalotekha (§§59–106): `/content/zoom/229684`. It has no separate
    PDF, so take the pages from the whole volume.
- Whether Kahana's full apparatus covers §§80–82.
- Lauterbach's copyright status, which matters only for the backup page.
- Whether MiDRASH will supply its reading of Vat. ebr. 32 f. 52v.
- ~~BiblIA's transcription conventions~~ **Partly resolved:** the README
  (read 2026-12-14) has none. From f. 52v itself:
  - `'` marks an abbreviation (128 times on the page);
  - `˙` is a section divider (14);
  - `[]` is a gap left empty (2);
  - `(x)` is an inline addition: `(ת)`, `(מ)`;
  - `ייי` is the divine name.

  The ALTO block types are Main, Commentary, Margin and Paratext; the line
  type is Correction. These match the MiDRASH conventions (Zenodo
  17931140), so use that table for the mapping to the diplomatic layer.

## Sources

- BiblIA: https://zenodo.org/records/5167263, with its `catalogue.txt` and
  pages read by HTTP range.
- MiDRASH viewer data: https://mssearch.midrash.eu/data/library.json,
  `/data/works/index.json`, `/data/metadata/Vat.ebr.32.json`.
- Sefaria versions API: `/api/texts/versions/Sifrei_Bamidbar`,
  `…/Mekhilta_d'Rabbi_Yishmael`, `…/Sifra`.
- Sifre Numbers and its witnesses:
  https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/sifrei-aram-siprey-numbers
  and https://alhatorah.org/Commentators:Sifre%20Bemidbar.
- Kahana: https://www.magnespress.co.il/en/book/Sifre_on_Numbers_An_Annotated_Edition-5469
  and https://thetalmud.blog/tag/sifre/.
- Mekhilta: https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/mekhilta-r-ishmael.

## Build status (2026-12-14)

- **Built:** `editio-bench/scripts/build_s32_benchmarks.py` writes `data/benchmarks_s32.json` (CC BY-NC-SA). It holds 8 tasks:

  | Task | Ground truth | Notes |
  | --- | --- | --- |
  | catalogue-k | the corrected `msDesc` (2008 Vatican catalogue) | skeleton given, no facts |
  | catalogue-r | the same | skeleton and the 2008 facts given |
  | layout-r | columns, 46 lines, first and last words, pisqa breaks at lines 6, 22 and 37 | |
  | transcribe-r | the 46 lines | 8 trap candidates |
  | collate-r | 145 units | manuscript against the printed Wikisource text, derived by alignment; abbreviations, word division and the divine name are ignored, and the page's cut edges are left out |
  | translate-r | chrF against Silverstein's English (CC BY) | plus 4 checks on readings where the manuscript differs from the printed text |
  | reception-k | 8 rabbinic parallels | from Sefaria's link graph, for the segments on the page |
  | memo-text | §82 as printed | |

- **Scoring:** `scripts/score_s32.py` is the scorer in Hebrew mode. It:
  - removes vowel points;
  - normalises geresh;
  - reads TEI and MiDRASH marks as the text they stand for;
  - treats an abbreviation as equal to the full word.

  Its `--selftest` passes: each gold answer scores 100 (transcribe 99.9) and an empty answer about 0.
- **Trap penalty:** traps cost points only once Gate 1 marks them `confirmed`; until then they are reported but not scored.
- **Deferred:** reconcile, normalize, parse, ner, apparatus-k, commentary and the -s tasks. The reasons are in `DEFERRED` in the builder.
- **Before a scored run:**
  - Hebrew Gate 1;
  - a translation of the manuscript itself, to replace Silverstein, who translates the printed text;
  - the BAV image licence;
  - Ken's approval of the models and the cost.

## Redesign after the first run (2026-12-14)

- **catalogue-k:** the identifiers (`msIdentifier`) and the 2008 catalogue entry are no longer scored. The prompt gives them away through the shelfmark.
- **collate-r:**
  - The printed text no longer carries Sefaria's inline verse references, such as (מלכאים א ו), which every model had reported as differences.
  - Both texts are now cut to the same span, so the page's cut edges are no longer reported.
  - There are now 132 units.
- **reception-k:**
  - The prompt asks for one reference per line, at most 15.
  - The score is recall of the known parallels: Sefaria's links plus `ADDED_PARALLELS` (Bavli Shabbat 115b–116a, which Sefaria anchors to the wrong segment).
  - The known list is incomplete, so a reference outside it is listed as `unverified` for review rather than counted as false.
  - Lists more than twice the known length are discounted.
  - Folio ranges are expanded.
- **Scorer:**
  - In translate-r, the R. Ishmael check now looks only at the opinion on the dots.
  - The translation similarity score is no longer capped.
- The first run's answers were given to the old prompts. Fair figures for collate and reception need a rerun.
