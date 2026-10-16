---
name: critical-edition-pipeline
description: Automate multi-page critical editions and scholarly commentaries from manuscript or document images (IIIF, JPG, tiles, PDF, local scans, web canvases) for any tradition — biblical codices, Dead Sea Scrolls, pseudepigrapha, early modern printing, proclamations, treaties, modern letters. Profile-driven: an intake step records language, images, existing transcription, catalogue and witnesses; deterministic guards check collation; output is a LuaLaTeX monograph.
---

# Versatile Multi-Page Critical Edition & Commentary Pipeline

This skill automates the production of scholarly critical editions, collations, translations and commentaries from images of a written source. Nothing in the driver depends on the source's name: every stage reads a **source profile** (`source_profile.json`) written at intake. Sections 1–2 below are source-specific acquisition notes for when you fill in a profile; section 3 is the workflow.

## Architecture: Micro-Diplomatic Loop vs. Macro-Editorial Synthesis

A core architectural principle is **decoupling per-folio diplomatic loops from book-level synthesis**:
1. **Per-Folio Diplomatic Processing**: Run in an iterative loop across all folios of the work. Each folio is isolated to maintain precise line and column coordinate discipline.
2. **Book-Level Synthesis**: After all folios are normalized, stitch the continuous text, collate across outside witnesses, generate the apparatus criticus, produce a literal translation, synthesize patristic commentary, and compile a single authoritative TEI P5 XML critical edition.

```
       [IIIF Manifest & TOC]
                 │
  ┌──────────────┴──────────────┐
  │   External Scholarly Triad  │
  │ • Logos MT & Morphology     │
  │ • CCAT / Rahlfs LXX Text    │
  │ • BiblIndex Patristics      │
  └──────────────┬──────────────┘
                 │
        [Per-Folio Loop] (1..N folios)
  ┌─────────────────────────────┐
  │ 1. Layout Analysis          │
  │ 2. Diplomatic Transcription │
  │ 3. Diplomatic Reconciliation│
  │ 4. Normalization            │
  └──────────────┬──────────────┘
                 │
     [Book-Level Synthesis]
  ┌─────────────────────────────┐
  │ 5. Continuous Text Stitching│
  │ 6. Multi-Witness Collation  │
  │ 7. Apparatus Criticus       │
  │ 8. Literal Translation      │
  │ 9. Patristic Commentary     │
  │ 10. TEI P5 XML (legacy)     │
  │ 11. Unified Monograph PDF   │
  └─────────────────────────────┘
```

---

## 1. Manuscript Discovery & Image Acquisition

### A. IIIF Manifest & Table of Contents Discovery (DigiVatLib, BnF, CSNTM)
When working with digitized manuscripts from repositories like the Vatican Apostolic Library (DigiVatLib), BnF, or CSNTM:
- **Manifest URL**: Fetch `https://digi.vatlib.it/iiif/MSS_{MS_NAME}/manifest.json`.
- **TOC Discovery**: Inspect `manifest["structures"]`. Ranges in the TOC define the start and end canvas labels (e.g., `p. 95-97 Abdias` $\to$ canvases `p0197` to `p0201`).
- **Canvas Filtering**: Vatican manifests frequently insert color and greyscale technical targets labeled with bracketed sub-indices (e.g. `95.[02.wl.0000]`). Use regex `r"^\d+$"` to strictly select main page images.
- **TOC & Canvas Exactness**: In composite codices containing multiple related works (e.g. Jeremiah, Baruch, Lamentations, EpJer in *Vat. gr. 2125*), avoid broad regex substring matches (such as `ierem` or `jerem`) that match parent books. Always enforce an explicit `pages_filter` list to constrain image downloads strictly to the targeted folios.
- **Image Extraction**: Build IIIF image service URLs: `{service_id}/full/max/0/default.jpg`.

### B. Codex Sinaiticus Direct Tile Harvesting (Codex Sinaiticus Project)
When editing Codex Sinaiticus folios hosted at `codexsinaiticus.org`:
- Query dimensions via `https://www.codexsinaiticus.org/handler/getManuscriptDimension.ashx?file={IMAGE_NAME}&z={ZOOM}` (zoom 6 yields $2289 \times 2266\text{ px}$).
- Image names follow quire and leaf conventions (e.g. Quire 57, leaf 2v $\to$ `Q57_2v_B158_p.jpg` for standard light; `_k.jpg` for raking light).
- Tiles are $200 \times 200\text{ px}$, fetched via `https://www.codexsinaiticus.org/handler/manuscriptImage.ashx?image={IMAGE_NAME}&x={col}&y={row}&z={ZOOM}`.
- Assemble concurrently via `ThreadPoolExecutor(max_workers=16)` and Pillow into high-resolution JPEG folios ($<2\text{s}$ per page).

---

## 2. External Scholarly Triad Harvesting

To prevent model hallucination in collation and commentary, ground all downstream tasks in external textual and patristic authority:

### A. Hebrew Masoretic Text (MT) & Morphology (Logos Bible Software)
- Connect to a running Chrome session on port 9222 with an active `app.logos.com` tab.
- Unauthenticated guest sessions reject licensed resources (`LLS:LOGOSLXX` $\to$ 403), but permit biblical text extraction via `appClient.getWordByWordSection({resourceRef: "LLS:1.0.710", ...})`.
- Harvest word tokens, vowels, cantillation, lemma, and full morphological tagging for all verses.
- *Deuterocanonical Exception*: For texts lacking an extant Hebrew original (e.g. Epistula Ieremiae, Baruch, Wisdom), declare the absence of MT explicitly to prevent retroverted Hebrew hallucinations.

### B. Greek Base Text & CATSS Morphology (CCAT Fallback)
- For Septuagint texts (Swete, Rahlfs 1935, Ziegler), use the local CCAT dataset (`editio-bench/data/v2/sources/lxx_rahlfs_1935/`) as an infallible, instant offline source.
- Extract canonical word tokens, lemmata, and grammatical codes.

### C. Patristic Reception History (BiblIndex CDP Integration)
- BiblIndex indexes Christian quotations and allusions (1st–13th c.) behind a Cloudflare challenge.
- Connect via Chrome DevTools Protocol to the active BiblIndex tab (`https://www.biblindex.org/en/quotations/search`).
- Inject the helper function from the `biblindex` skill:
  ```js
  await biblindexRef({book: <BOOK_ID>, sc: 1, sv: 1, ec: <END_CH>, ev: <END_V>}, {bible: 3});
  ```
- Harvest structured citation records: Author, Work, Clavis (CPG/CPL), Edition (PG, CCSG), locus, citation type (`lemma`, `allusion`, `citation`).

---

## 3. Execution Pipeline (profile-driven)

Driver: [`scripts/autonomous_critical_edition_pipeline.py`](../../../scripts/autonomous_critical_edition_pipeline.py). Profile schema, intake and validation: [`scripts/edition_profile.py`](../../../scripts/edition_profile.py). Monograph: [`scripts/build_universal_monograph.py`](../../../scripts/build_universal_monograph.py). The older `versatile_critical_edition_pipeline.py`, `build_unified_monograph.py`, `build_epjer_monograph.py` and `build_sinaiticus_obadiah_monograph.py` are hardcoded to single manuscripts and are superseded.

Layout: `Research/<work>/<witness>/{source_profile.json, page/, scratch/, pipeline_output/, monograph/}`.

### A. Intake (step 0) — establish the source before any transcription
```bash
python scripts/autonomous_critical_edition_pipeline.py --request "4Q530 frags 1-2 (Book of Giants)" --intake-only
```
The intake LLM fills the profile within enum whitelists (genre, traditions, script, `images.kind`, transcription conventions, normalization, witness formats, commentary sources, template); code validates it and probes URLs. It answers:
- **Language and script** (BCP-47 + ISO 15924, direction) → fonts, RTL handling, conventions.
- **Images**: `iiif_manifest`, `iiif_image`, `tile_server`, `direct_jpg`, `pdf`, `local`, `web_canvas` (masked/composite canvas on a web page), or `none`.
- **Existing transcription** (and whether it is ground truth or reference) → checked against the new transcription.
- **Catalogue** (repository, shelfmark, date, hand) → introduction and bibliography.
- **Reference system** (regex, example, scope) → units are validated against it; anything outside is dropped.
- **Anchors** (titulus, subscriptio, date line, signature, colophon...) → anchor gate.
- **Witnesses**: only those with a supplied text file are `obtained`; others go in `witness_candidates` and may not be cited.
- **Translation, apparatus style, commentary sources, template.**

Before confirming, enrich the profile yourself: search SharePoint/Drive and the repo for an existing transcription (see memory "find transcription before transcribing"), the catalogue entry, and witness texts. For `web_canvas`, capture each page in the browser and save it under `page/`, then set `images.kind` to `local`. Review the profile, set `"confirmed": true` (or pass `--accept-profile`), then run:
```bash
python scripts/autonomous_critical_edition_pipeline.py --profile "Research/<work>/<witness>/source_profile.json"
```

### B. Stages
1. **Images** by adapter (`images.kind`); IIIF page mapping from labels/ranges if pages are not given.
2. **Region plan**: vision LLM locates text regions, anchors, margins (cached).
3. **Anchor gate**: profile anchors transcribed from crops before anything downstream. Never rely on downstream models to catch a misread anchor.
4. **Transcription** per region under the profile's conventions (DJD sigla for DSS, uncial, masoretic, early modern, modern manuscript, typescript).
5. **Normalization** → `{"units": {ref: text}}`, references canonicalized and scope-filtered.
6. **Stitch** in natural reference order; **existing-transcription check** (difflib on folded text; units below 0.85 listed).
7. **Collation** against obtained witnesses only, their text supplied per unit, then the **deterministic guard** (`collation_guard.json`):
   - drops units with unknown references; removes sigla of witnesses not supplied;
   - relabels a unit whose lemma is not in its base unit but occurs in exactly one other (off-by-one verse labels); withholds it if ambiguous;
   - lists readings not found in their witness and witness units missing from the base;
   - withholds apparatus notes that argue from witnesses not supplied.
8. **Judge + triage**: collation faults rerun once; transcription/normalization/anchor faults write `review_required.json` and stop (unless `--continue-on-review`).
9. **Apparatus**: deterministic LaTeX (`format_apparatus_deterministic.py`), positive or negative per profile, base siglum from the profile.
10. **Commentary** from the profile's sources only (BiblIndex only for biblical traditions); the prompt names the collated witnesses. Sentences that still cite uncollated witnesses are listed in the Verification Report.
11. **Translation** only if the profile asks.
12. **Monograph** (`build_universal_monograph.py`): facing spreads (verso text + apparatus, recto translation/reception) or continuous; reading text; diplomatic pages; reception index; Verification Report appendix; bibliography from the profile and a per-tradition reference shelf.

TEI P5 export is not yet a stage of the profile-driven driver.

### C. Rebuild without LLM calls
```bash
python scripts/autonomous_critical_edition_pipeline.py --profile PATH --rebuild
```
Re-stitches, re-checks the existing transcription, re-guards `collation_units.raw.json`, re-formats the apparatus and recompiles the monograph. Use after editing the profile, a normalized page, or the builder.

### D. Typesetting invariants (enforced by the builder)
- **Engine**: `lualatex`, two passes, `-halt-on-error`; Gentium Book Plus with the `hebrewfallback` HarfBuzz chain; RTL families (Hebrew, Syriac, Arabic) use faked bold/italic because Noto Serif Hebrew Bold fails in LuaTeX.
- **Geometry**: Crown Octavo 450 × 666 pt, inner 50 pt, outer 40 pt.
- **Verso parity**: `\checkoddpage \ifoddpage \mbox{} \clearpage \fi` before facing spreads; blank parity pages carry no running head.
- **No `\usepackage{hanging}`**: primitive `hangparas`. No math-mode Greek, no verbatim (converted to `quote`).
- **Sub-document sanitization and shims** for LLM-generated chapters (`\msQ`, `\textgk`, `abstract`, ...).

---

## 4. Model Routing & Guardrails

- **Diplomatic Vision, Collation & Commentary**: Route to **Gemini 3.8 Flash** (or Claude Sonnet / GPT-6 Astra).
- **Basic TEI XML Scaffolding**: Fast, single-purpose scaffolding tasks (`catalogue-s`, `layout-s`) may route to **Claude Haiku 5.5** or **Gemma 4 31B**.
- **Master Multi-Page TEI XML Compilation**: **Must strictly route to Gemini 3.8 Flash** (or Claude Sonnet / Opus 5.5). Smaller models (like Gemma 4 31B) suffer from token exhaustion and lexical hallucination (inventing non-existent Greek words) when tasked with compiling multi-page text and apparatus into a single XML document.
