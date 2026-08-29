# Latin Transcription Workflow: Isidore, *De ortu et obitu Patrum* (Vat.lat.629)

**Project:** SSHRC IDG – *Generative AI in Digital Humanities Research Methodology*
**Corpus:** Vat.lat.629, ff. 2r–6r (Biblioteca Apostolica Vaticana) – Isidore of Seville, *De ortu et obitu Patrum*
**Task:** Benchmark LLM Vision & HTR Capabilities against manual diplomatic ground truth, parallel to the [Greek Q workflow](greek_transcription_q_plan.md)

Source: https://digi.vatlib.it/view/MSS_Vat.lat.629

---

## 1. Why this manuscript (background)

This replaces the earlier plan to use **Vat.lat.5750** for the Latin Ascension of Isaiah (see [latin_ascension_isaiah_5750_plan.md](latin_ascension_isaiah_5750_plan.md), now parked/abandoned). That manuscript turned out to be a triple-layer palimpsest with no confirmed physical folio location for the target text even after extensive research — a bad benchmark target regardless of how good the underlying text is (see that file for the full investigation trail).

Dr. Penner wanted (a) a pseudepigraphon, reflecting his work with the Online Critical Pseudepigrapha, and (b) an Isaiah connection, reflecting his LXX Isaiah commentary work. Two paths were identified:

- **Dolbeau's Latin translation of the Greek Vitae Prophetarum** (F. Dolbeau, "'De vita et obitu prophetarum'. Une traduction médiolatine des Vies grecques des Prophètes," *Revue Bénédictine* 100 [1990], 507–531) — the closer genetic match, since it's a direct medieval Latin translation of the *same* Greek Lives-of-the-Prophets tradition carried by Codex Marchalianus (Vat.gr.2125), the manuscript already used for the Greek Q project. **Status: manuscript sigla not found free online — logged as a possible addition to the StFX ILL request** (see [latin_ascension_isaiah_5750_plan.md](latin_ascension_isaiah_5750_plan.md) §4 for ILL tracking).
- **Isidore of Seville's own *De ortu et obitu Patrum*** — not a translation of the Greek Vitae (an independent Latin composition), but covers the same figures (birth/death/burial notices, Adam through Paul, including Isaiah among the Major Prophets). **This is the manuscript set up below — ready now, no open questions.**

Decision (2026-08-07): set up Isidore/Vat.lat.629 as the working benchmark immediately; revisit/possibly add Dolbeau's closer-match text once the ILL copy arrives.

## 2. The manuscript — verified, no palimpsest complications

- **Vat.lat.629**, an 11th/12th-century canon-law and historical miscellany (also contains Eusebius' *Historia Ecclesiastica*, Rufinus, the *Liber Pontificalis*, conciliar acts from 1078/1095, Julian of Toledo's *Prognosticon*, etc.) — confirmed via the Vatican OPAC record (`opac.vatlib.it/mss/detail/Vat.lat.629`).
- **Item 1 in the manuscript, ff. 2r–6r: Isidore, *De ortu et obitu Patrum*.**
- Ordinary parchment, two-column Gothic/Caroline transitional minuscule, red rubricated initials for each entry — **fully legible, no erasure/palimpsest issues**. Confirmed visually on f. 2r (image below covers patriarchs/tribes of Israel, Job, and the start of Moses — Isaiah, as a Major Prophet, should fall later in the 3r–6r range, in canonical order).
- Fully digitized on DigiVatLib: IIIF manifest `https://digi.vatlib.it/iiif/MSS_Vat.lat.629/manifest.json`, 560 canvases total. Foliation in the manifest uses image-prefix `_fa_000Nr/v.jp2` for the main sequence (note: canvas labels "1r"–"4v" appear twice in the manifest — an earlier `_cy_` prefixed quire is a separate prefatory/flyleaf sequence, **not** the main foliation; use the `_fa_` prefixed images for ff. 1r onward, matching the OPAC's "2r–6r" citation).
- Image URL pattern: `https://digi.vatlib.it/iiifimage/MSS_Vat.lat.629/Vat.lat.629_<seq>_fa_000Nr.jp2/full/2000,/0/default.jpg`

## 3. Ground-truth edition

César Chaparro Gómez (ed.), *Isidoro de Sevilla: De Ortu et Obitu Patrum* (Auteurs Latins du Moyen Âge), Paris: Les Belles Lettres, 1985. **In hand** (Dr. Penner's local library: `Chaparro Gómez, César - Isidoro de Sevilla. De Ortu et Obitu Patrum (1985).pdf`).

- **Isaiah entry = §37 (chapters 37,1–37,3)**, PDF pages **166 and 168** (book pp. 163 and 165 — the edition prints Spanish translation on even book pages and Latin+apparatus on odd book pages as facing spreads, so PDF p.167/book p.164 in between is translation only, not part of the Latin citation). §37,1 begins on PDF 166 ("*37,1. Esaias filius Amos...*"); §37,2–37,3 continue and finish on PDF 168, which then runs straight into Jeremiah's §38,1 opening on the same page. **Verified by direct text extraction (`pdftotext`), not just visual page-reading** — an earlier version of this note miscited PDF pp. 163–165 by conflating PDF page numbers with the book's own page numbers; corrected 2026-08-07.
- Confirmed near word-for-word match with the manuscript reading on Vat.lat.629 f. 3v — e.g. edition: *"quem Manasses extensum a uertice per medium secuit atroque supplicio excruciatum extinxit"* vs. manuscript: *"Quem Manasses extensum a vertice per medium secuit atroque supplicio excruciatum extinxit"* (only orthographic u/v variation).
- **Note:** Vat.lat.629 is *not* among the ~28 manuscripts collated in this edition's apparatus (*Conspectus Siglorum*, all 8th–10th century: Cambrai 937, Vat. Barberini 505, Vat. Pal. lat. 277, St. Gall 240, Karlsruhe Aug. CCXXIX, etc. — all older than our 11th/12th-c. witness). Not a problem given how closely the reading already matches, but any Vat.lat.629-specific idiosyncrasies won't be flagged in the critical apparatus if they exist.

## 4. Case study scope (decided 2026-08-07): the whole page, not just the Isaiah entry

Dr. Penner opted to use **the entire page f. 3v** as the benchmark case study, both columns — not just the Isaiah excerpt. This gives a richer, more realistic HTR test (multiple entries, a column break, varied line lengths) while staying inside one self-contained image.

- **Image (full native resolution, 2345×3459px):** `https://digi.vatlib.it/iiifimage/MSS_Vat.lat.629/Vat.lat.629_0016_fa_0003v.jp2/full/full/0/default.jpg`
  (IIIF base: `https://digi.vatlib.it/pub/digit/MSS_Vat.lat.629/iiif/Vat.lat.629_0016_fa_0003v.jp2`; viewer: `https://digi.vatlib.it/view/MSS_Vat.lat.629/0016`)
- **Content, left column:** tail end of the Elisha/Eliseus entry (§36) → **Isaiah entry in full (§37,1–37,3)**, red "E" initial, ending at the bottom of the column.
- **Content, right column:** Jeremiah entry in full (§38, red "H" initial: "HIEREMIAS...") → Ezekiel entry in full (§39, red "E" initial: "EZECHIEL...") → Daniel entry begins (§40,1, red "D" initial: "DANIEL..."), cut off partway through by the bottom of the page/column.
- **Ground-truth Latin text, Chaparro Gómez 1985 — verified by direct `pdftotext` extraction (PDF page numbers; corresponding book page in brackets; only the odd/Latin-apparatus pages listed, the even pages in between are the Spanish translation):**
  - Eliseus §36 tail (end of the entry, before Isaiah): **PDF p. 166 [163]**, opening lines, up through "*...honore satis dignum et magna habitum ueneratione.*"
  - Isaiah §37,1–37,3 (complete): **PDF p. 166 [163]** (§37,1 begins) continuing on **PDF p. 168 [165]** (§37,2 concludes, §37,3, ending "*...quas Ezechias rex Iuda mole constructo terrae exposuerat.*").
  - Jeremiah §38,1–38,2 (complete): begins on **PDF p. 168 [165]** ("*38,1. Hieremias, ex tribu sacerdotali...*"), continues and concludes on **PDF p. 170 [167]**.
  - Ezekiel §39 (complete): begins on **PDF p. 170 [167]** ("*39. Ezechihel, sacerdos, filius Buzi...*"), cuts off mid-sentence at the bottom of that page ("*...corriperetur ab eo ob*"), concludes at the top of **PDF p. 172 [169]** ("*impietate sacrilegii. Sepultus autem est a populo in agro Maur in sepulcro Sem et Arfaxat.*").
  - Daniel §40,1 (complete) and §40,2 (begins): **PDF p. 172 [169]** ("*40,1. Danihel, de tribu Iuda...*" through "*...futura praenotescere meruit sacramenta*"; §40,2 begins "*Hic inter cetera uisionum mysteria...*").
  - **Exact cutoff point matching the manuscript's own column break still needs pinning down** — the manuscript's right column is one physical column, much shorter than these four printed pages of the modern edition, so f. 3v almost certainly ends within §40,1 (based on an earlier visual read: "*...Hic sub ioachin rege iuda...*" was the last legible portion), not reaching §40,2. Whoever does the diplomatic transcription (§5) should confirm the precise stopping word by eye against the image.

## 5. Immediate Tasks for Demarquis Moss (Lead URA)

Parallel to the [Greek Q workflow](greek_transcription_q_plan.md) task list — same diplomatic-transcription conventions apply (preserve abbreviations/suspensions rather than silently expanding, mark rubricated initials, use `[...]` for genuinely illegible damage only).

1. [ ] **Complete diplomatic TEI XML transcription of Vat.lat.629, f. 3v (whole page, both columns).**
   * Image: see §4 above for the full-resolution URL.
   * Create `transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml` following the same TEI structure as `Vat.gr.2125_0029_pa_0011_m.xml` (adapt for Latin: no scriptio continua/lunate sigma/nomina sacra concerns, but do preserve abbreviation marks — macrons, tironian *et*, suspension marks like `p̄` for *per/prae* — as `<abbr>`/`<expan>` pairs, and mark rubricated initials with `<hi rend="rubric">`).
   * Cross-check against Chaparro Gómez 1985 (§3, §4) to confirm exact wording and to pin down the precise point where the Daniel entry is cut off at the bottom of the page.
2. [ ] **Format ground truth:** run/adapt `transcription/scripts/parse_tei_q.py` (or a Latin-specific variant) to produce a `latin_isidore_transcriptions.json` entry, parallel to `greek_q_transcriptions.json`'s schema.
3. [ ] **Run vision/HTR benchmarks:** adapt `transcription/scripts/run_greek_q_benchmark.py` for this Latin page across the same OpenRouter model suite.
4. [ ] **Blind HITL grading:** same 4-point rubric as the Greek Q task (letter accuracy, abbreviation/anomaly preservation, lacuna handling, formal-stuckness penalty for silent normalization).

## 6. Next steps / status

1. [x] **Locate the Isaiah entry** — confirmed at **f. 3v, left column**, marked with a red "E" initial: "**ESAIAS FILIUS AMOS**..." Rich content, drawing on the same legendary tradition as the Martyrdom/Ascension of Isaiah — noble Jerusalem birth, the sun's shadow retreating ten steps for Hezekiah, and the sawing-in-half martyrdom under Manasseh.
2. [x] Obtain Chaparro Gómez 1985 for the ground-truth text — in hand, Isaiah entry located at §37 / PDF pp. 166 & 168 (see §3).
3. [x] Scope decision: whole page f. 3v, not just the Isaiah excerpt (see §4).
4. [x] Full native-resolution image pulled (2345×3459px, see §4).
5. [ ] Demarquis: diplomatic TEI transcription of the whole page (§5.1) — **assigned, not yet started**.
6. [ ] Ground-truth JSON schema (§5.2).
7. [ ] Benchmark run (§5.3) and blind grading (§5.4).
8. [ ] (Optional/later) When Dolbeau 1990 arrives via ILL: evaluate whether to add or switch to that closer Greek-parallel text once its manuscript(s) are identified and confirmed non-palimpsest.
