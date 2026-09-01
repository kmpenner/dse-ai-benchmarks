# Work Ledger: SSHRC IDG — AI & Digital Scholarly Editing (RESAC 2026)

> **Governance Principle (AutomatED Work Ledger / TRACER Protocol):**
> Agents must read this file before acting. Do not reopen settled decisions without explicit user instruction. Do not unilaterally resolve open questions. Check changes against the verification gate before committing.

---

## 1. Source Hierarchy & Authority
*Defines which files govern this research project and which are ephemeral drafts.*

1. **Published Numbers of Record:** `resac2026/PROVENANCE.md` (The single authoritative registry mapping every published metric, CER, and WER to its exact benchmark run).
2. **Authoritative Benchmark Scores:** `_scored.json` files and `score_transcription.py` (Do NOT cite older un-normalized memos).
3. **Manuscript Ground Truth:** 
   - Aramaic (4Q530): `4Q530.txt` (Word tokens) / `parse_tei_4q530.py` / DJD 31 Planche II composites.
   - Greek (Q / Codex Marchalianus): `test_q.json` / `greek_q_correct.json` (tag `greek-q-gt-v1`).
   - Latin (Isidore): `latin_isidore_transcriptions.json` / `prompts/latin_isidore.md`.
4. **Encoding & Sigla Rules:** `AGENTS.md` (DJD I / DJD 31 TEI/EpiDoc conventions).
5. **Drafts / Presentation (Non-authoritative):** Scratch scripts, legacy presentation decks, unreferenced markdown memos.

---

## 2. Settled Decisions (Locked Baseline)
*Do NOT revisit or alter without explicit user directive.*

- **[2026-08-31] Greek Ground Truth Settled (Ken Ruling)**: State C adopted as canonical ground truth for Codex Marchalianus (*Vat. gr. 2125* p. 11), with heading verbatim `ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ` (omitting article `ΤΩΝ` in diplomatic tier; 1,287 chars). Master XML and benchmark packages synchronized; all runs re-scored (Gemini 3.1 Pro CER: 0.0365).
- **[2026-08-29] Benchmark Coherence Pass Complete**: All 20 benchmark runs re-scored with incomplete-capture gate (<0.8 length ratio) and normalized edition WER. Authoritative data registered in `resac2026/PROVENANCE.md`.
- **[2026-08-21] Core Research Framing**: The research is *not* about human failure in transcription. Humans establish ground truth; human error rates are recorded for audit posterity, not as the primary thesis.
- **[2026-08-21] Latin Allograph Folding**: `score_transcription.py`'s `LATIN_FOLD` (folding case, combining marks, dotless ı, and r rotunda ꝛ) is the locked evaluation standard.
- **[2026-08-21] 4Q530 Aramaic Pipeline**: Segmented reconstructed column units composite fragment photographs per `composite_layout.json` via `build_composite.py`. Colour exposure runs are retained strictly as a hallucination control (blank ink test).
- **[2026-08-21] 4Q530 Word Tokenization**: Word division is derived from `4Q530.txt` because TEI XML `<w>` elements represent morphemic units, not word tokens.
- **[2026-08-20] Scorer Gate Policies**: Content-policy filtered / blocked units are tallied separately and left unscored rather than penalizing CER/WER arbitrarily.

---

## 3. Active Constraints & Inviolable Policies
*Boundaries that all agent work must strictly preserve.*

- 🔒 **Data Provenance**: Every statistic, table, or chart in conference drafts must cite its run ID and entry from `resac2026/PROVENANCE.md`.
- 🔒 **No Metric Tampering**: Never modify scoring parameters or fold rules in `score_transcription.py` without re-scoring and documenting the entire 20-run suite.
- 🔒 **DJD Sigla Standards**: Transcriptions and TEI encodings must follow the sigla mapping defined in `AGENTS.md`.

---

## 4. Open Questions & Unresolved Issues
*Items deliberately left open. Flag to leave alone rather than "helpfully" resolving.*

- ⚠️ **[OPEN - PENDING REWRITE]**: RESAC 2026 conference paper and presentation slides (Slot: Saturday, Sept 26, 2026, 1:30–3:00 PM, Panel 4, Memorial University).

---

## 5. Active Milestone & Next Target
*The immediate focus of the next work session.*

- **Current Milestone**: Draft the RESAC 2026 paper and presentation slides.
- **Verification Gate**: Ensure all drafted figures, tables, and CER/WER claims match `resac2026/PROVENANCE.md` exactly.
- **Target Deadline**: RESAC 2026 Conference (Sept 25–26, 2026).

---

## 6. Recent Workstream Ledger
- **[2026-08-31]**: Greek ground-truth baseline finalized with Ken ruling (`ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ`, 1,287 chars); TEI XML master and benchmark files updated; 15 Greek runs re-scored; `PROVENANCE.md` updated.
- **[2026-08-31]**: Standardized Work Ledger (`LEDGER.md`) deployed to govern data provenance and research decisions.
- **[2026-08-29]**: Benchmark coherence pass completed; 20 runs re-scored; `PROVENANCE.md` registry finalized.
- **[2026-08-21]**: Latin and Aramaic benchmarks completed and documented in `resac2026/findings_*.md`.
