---
name: critical-edition-pipeline
description: Automate multi-page critical editions and scholarly commentaries from manuscript images (IIIF manifests), combining per-page diplomatic loops with book-level collation, translation, patristic reception (BiblIndex), and TEI P5 XML compilation.
---

# Versatile Multi-Page Critical Edition & Commentary Pipeline

This skill automates the production of scholarly critical editions, collations, English translations, and patristic commentaries from manuscript images (e.g. Codex Marchalianus, Dead Sea Scrolls) using the 14-phase RELS 398 / editio-bench v2 framework.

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
  │ 4. Greek Normalization      │
  └──────────────┬──────────────┘
                 │
     [Book-Level Synthesis]
  ┌─────────────────────────────┐
  │ 5. Continuous Text Stitching│
  │ 6. Multi-Witness Collation  │
  │ 7. Apparatus Criticus       │
  │ 8. Literal Translation      │
  │ 9. Patristic Commentary     │
  │ 10. Master TEI P5 XML       │
  │ 11. Unified Monograph PDF   │
  └─────────────────────────────┘
```

---

## 1. IIIF Manifest & Table of Contents Discovery

When working with digitized manuscripts from repositories like the Vatican Apostolic Library (DigiVatLib), BnF, or CSNTM:
- **Manifest URL**: Fetch `https://digi.vatlib.it/iiif/MSS_{MS_NAME}/manifest.json`.
- **TOC Discovery**: Inspect `manifest["structures"]`. Ranges in the TOC define the start and end canvas labels (e.g., `p. 95-97 Abdias` $\to$ canvases `p0197` to `p0201`).
- **Canvas Filtering**: Vatican manifests frequently insert color and greyscale technical targets labeled with bracketed sub-indices (e.g. `95.[02.wl.0000]`). Use regex `r"^\d+$"` to strictly select main page images.
- **TOC & Canvas Exactness**: In composite codices containing multiple related works (e.g. Jeremiah, Baruch, Lamentations, EpJer in *Vat. gr. 2125*), avoid broad regex substring matches (such as `ierem` or `jerem`) that match parent books. Always enforce an explicit `pages_filter` list to constrain image downloads strictly to the targeted folios.
- **Image Extraction**: Build IIIF image service URLs: `{service_id}/full/max/0/default.jpg`.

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

## 3. Execution Pipeline

The canonical driver script is [`scripts/autonomous_critical_edition_pipeline.py`](file:///home/kmpenner/projects/IDG/scripts/autonomous_critical_edition_pipeline.py) (and [`scripts/versatile_critical_edition_pipeline.py`](file:///home/kmpenner/projects/IDG/scripts/versatile_critical_edition_pipeline.py)).

### Command-Line Usage:
```bash
python scripts/autonomous_critical_edition_pipeline.py \
  --book "Epistula Ieremiae" \
  --manuscript "Codex Marchalianus" \
  --manifest "https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json" \
  --pages 559 560 561 562 563 564 565 566 567 \
  --output-dir "Research/Epistula Ieremiae/Codex Marchalianus/pipeline_output" \
  --monograph-dir "Research/Epistula Ieremiae/Codex Marchalianus/monograph"
```

### Key Phases:
1. **Phase 1: Page Layout Analysis**: Identifies columns, text lines, running titles, page numbers, marginal scholia, and hexaplaric signs (asterisks, obeli).
2. **Phase 2: Diplomatic Vision Transcription**: Transcribes verbatim line-by-line uncial text, expanding no abbreviations, preserving nomina sacra with overlines, line breaks, and scribal hands.
3. **Phase 3: Diplomatic Reconciliation & Titulus Verification Gate**: Cross-checks diplomatic text against layout geometry and structural features.
   - **Mandatory Titulus & Numeral Gate**: Manuscript headings, tituli, running numbers, and subscriptiones must be physically audited against high-resolution scans before proceeding to collation. Downstream LLMs will confabulate false philological/canonical theories to justify a misread letter. Independently transcribe the opening titulus (e.g. `ΕΠΙϹΤΟΛΗ`) and the closing subscriptio (`ΕΠΙϹΤΟΛΗ ΪΕΡΕΜΙΟΥ`).
4. **Phase 4: Greek Normalization**: Applies monotonic/polytonic accents, breathings, capitalization, punctuation, and verse divisions into strict JSON schemas with zero chat preambles.
5. **Phase 5: Continuous Text Stitching**: Merges normalized pages into a unified text stream preserving `<pb n="..."/>` and `<lb n="..."/>` anchors.
6. **Phase 6: Multi-Witness Collation**: Collates the manuscript reading against the external base text (Rahlfs/Swete/Ziegler), identifying additions, omissions, transpositions, and substitutions. Strictly enforce corpus modality: forbid citing or hallucinating MT readings or non-extant uncial witnesses (such as Sinaiticus for EpJer).
7. **Phase 7: Scholarly Critical Apparatus**: Formats positive and negative apparatus entries following Göttingen/Ziegler notation (hanging indents, bold lemmata, small-caps witness sigla `\textsc{...}`, native Hebrew fonts `\hb{...}`, strictly no monospace verbatim blocks).
8. **Phase 8: Literal English Translation**: Produces a faithful translation reflecting unique manuscript readings.
9. **Phase 9: Scholarly Commentary**: Synthesizes textual criticism, Hexaplaric marginal notes, and historical patristic reception (BiblIndex records). Parallel oracles must be typeset in dual-column book tables (`tabular` with `booktabs`), never code blocks.
10. **Phase 10: Master TEI P5 XML Critical Edition**: Encodes the entire work in TEI P5 XML with valid `<teiHeader>`, `<facsimile>`, `<body>`, and inline `<app>`, `<lem>`, `<rdg>`. Validated via `xmllint --noout`.
11. **Phase 11: Single Unified Monograph Compilation**: Assembles the complete work into a camera-ready, publication-grade academic monograph PDF via `scripts/build_unified_monograph.py` or `scripts/build_epjer_monograph.py`:
    - **Engine**: Compile with `lualatex` (2 passes for TOC and `changepage` dynamic spread synchronization).
    - **Typography**: `Gentium Book Plus` with `Noto Serif Hebrew` HarfBuzz fallback (`luaotfload.add_fallback`) to prevent `map_char_to_glyph` DVI translation errors. Strict ban on LaTeX math-mode pseudo-Greek (`\dot{\alpha}...`); all Greek must be native polytonic Unicode.
    - **Geometry**: Crown Octavo ($450 \times 666\text{ pt}$ / $6.25 \times 9.25\text{ in}$, inner margin 50 pt, outer margin 40 pt).
    - **Facing-Page Spread Parity**: Enforce that facing spreads begin on an **even (Verso)** page (`\checkoddpage \ifoddpage \mbox{} \clearpage \fi`), placing diplomatic Greek on the left and translation/apparatus on the right.
    - **Sub-Document Sanitization & Sigla Shims**: Master monograph compilers must strip standalone `\documentclass`, `\usepackage`, and `\begin{document}...\end{document}` blocks from LLM-generated chapter files before inclusion. Monograph preambles must supply universal macro shims for spontaneous LLM sigla (`\msQ`, `\msB`, `\msA`, `\msS`, `\msMT`) and font wrappers (`\textgk`, `\gk`, `\unc`, `\lat`).
    - **Content Unification**: Integrates Frontmatter & Sigla, Codicological Introduction, Facing-Page Critical Edition, Continuous Reading Text & Translation (pericope-structured, free of chat preambles), Collation & Critical Apparatus, 5-Unit Philological/Patristic Commentary, and BiblIndex Reception Index.

---

## 4. Model Routing & Guardrails

- **Diplomatic Vision, Collation & Commentary**: Route to **Gemini 3.8 Flash** (or Claude Sonnet / GPT-6 Astra).
- **Basic TEI XML Scaffolding**: Fast, single-purpose scaffolding tasks (`catalogue-s`, `layout-s`) may route to **Claude Haiku 5.5** or **Gemma 4 31B**.
- **Master Multi-Page TEI XML Compilation**: **Must strictly route to Gemini 3.8 Flash** (or Claude Sonnet / Opus 5.5). Smaller models (like Gemma 4 31B) suffer from token exhaustion and lexical hallucination (inventing non-existent Greek words) when tasked with compiling multi-page text and apparatus into a single XML document.
