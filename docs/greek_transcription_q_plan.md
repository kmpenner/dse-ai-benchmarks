# Greek Transcription Workflow: Codex Marchalianus (Q)

**Project:** SSHRC IDG – *Generative AI in Digital Humanities Research Methodology*  
**Corpus:** Codex Marchalianus (Vat. gr. 2125 / "Q") – Greek Majuscule Manuscripts (*Lives of the Prophets* & Prophetic Texts)  
**Task:** Benchmark LLM Vision & HTR Capabilities against Manual Diplomatic Ground Truth

---

## 1. Overview & Goal

Demarquis Moss has completed manual transcriptions for select pages of **Codex Marchalianus (Q)**. We will use these manual transcriptions as the **"Ground Truth"** to test and benchmark state-of-the-art vision and text LLMs (e.g., Google Gemini 3.1 Pro Vision, Anthropic Claude 3.7 / Fable 5, OpenAI GPT-4o / GPT-5.5) on ancient Greek manuscript HTR (Handwritten Text Recognition).

---

## 2. Immediate Tasks for Dr. Ken Penner (PI)

1. [ ] **Verify Page/Folio List:** Confirm which folios/pages of Q Demarquis has transcribed (e.g., f. Q 790 or specific pages from *Lives of the Prophets*).
2. [ ] **Provide Manuscript Images:** Ensure high-resolution image files or URLs (e.g., from `kmpenner.github.io/CodexMarchalianus/`) are mapped to each transcribed page.
3. [ ] **Approve Prompt Protocol:** Review system prompt constraints for Greek majuscule transcription (see Section 4).

---

## 3. Immediate Tasks for Demarquis Moss (Lead URA)

1. [ ] **Complete Diplomatic TEI XML Transcription (Page 11):**
   * Open the newly created TEI stub: [`transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m.xml`](file:///g:/My%20Drive/Research/SSHRC/IDG/transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m.xml).
   * Complete full diplomatic TEI transcription for Page 11 (*Lives of the Prophets - Isaiah*) from manuscript image [`Vat.gr.2125_0029_pa_0011_m.jpg`](file:///g:/My%20Drive/Research/SSHRC/IDG/transcription/Vat.gr.2125_0029_pa_0011_m.jpg).
   * Maintain unsegmented majuscule scriptio continua, lunate sigmas (ϲ), and Nomina Sacra overlines (`<abbr type="nomSac"><hi rend="overline">θϲ</hi></abbr>`).

2. [ ] **Format / Ingest TEI XML Transcriptions:**
   * Run the TEI XML parser script on Demarquis's XML files:
     ```bash
     python transcription/scripts/parse_tei_q.py --xml_dir transcription/data/raw_xml/ --output transcription/data/greek_q_transcriptions.json
     ```
   * The script automatically extracts:
     * **Diplomatic Layer (`<orig>`, `<sic>`, `<abbr>`):** Unsegmented majuscule text, lunate sigma, overlined Nomina Sacra.
     * **Normalized Layer (`<reg>`, `<corr>`, `<expan>`):** Words with spaces, accents, and expanded Nomina Sacra.
     * **Page & Facsimile Metadata (`<pb n="..." facs="...">`).**

3. [ ] **Run Vision HTR Benchmarks:**
   * Run the Greek HTR benchmark runner script (`python run_greek_q_benchmark.py`).
   * Pass manuscript images to OpenRouter vision models:
     * `google/gemini-2.5-pro` / `google/gemini-flash-1.5`
     * `anthropic/claude-3.7-sonnet`
     * `openai/gpt-4o`

4. [ ] **Blind HITL Evaluation:**
   * Compare model outputs against manual transcriptions.
   * Score each page on the 4-point rubric:
     1. **Letter Accuracy (CER - Character Error Rate):** Correct majuscule letter identification.
     2. **Nomina Sacra Preservation:** Did the model correctly expand or preserve `θ̅ϲ̅` overlines?
     3. **Lacuna Hallucination Index:** Did the model fill in missing/damaged letters with fake text?
     4. **Formal Stuckness Penalty:** Did the model silently add word spaces or accents not present in the manuscript?

---

## 4. Standard System Prompt for Greek Q HTR

```text
You are an expert Greek paleographer and philologist specializing in Greek majuscule manuscripts (Codex Marchalianus / Vat. gr. 2125).

Task: Provide a diplomatic transcription of the Greek majuscule text shown in the attached manuscript image.

Constraints:
1. Preserve scriptio continua (do not insert spaces between words unless instructed).
2. Use lunate sigma (ϲ) where present.
3. Preserve Nomina Sacra abbreviations (e.g., ΘϹ, ΚϹ, ΙϹ, ΧϹ).
4. Use [...] for unreadable lacunae or damaged parchment. Do NOT fabricate missing text.
5. Provide a raw diplomatic transcription first, followed by a normalized edition (with word divisions and accents) in a separate section.
```

---

## 5. Ground Truth Data Schema (`greek_q_transcriptions.json`)

To ingest Demarquis's transcriptions into our evaluation pipeline, save them in the following JSON format:

```json
[
  {
    "page_id": "Q_folio_790",
    "siglum": "Codex Marchalianus f. Q 790",
    "image_url": "https://kmpenner.github.io/CodexMarchalianus/Q%20790.png",
    "section_title": "Lives of the Prophets - Ezekiel",
    "diplomatic_ground_truth": "ΚΑΙΕΓΕΝΕΤΟΕΝΤΩΤΡΙΑΚΟΣΤΩΕΤΕΙΕΝΤΩΤΕΤΑΡΤΩΜΗΝΙΠΕΜΠΤΗΤΟΥΜΗΝΟΣΚΑΙΕΓΩΗΜΗΝΕΝΜΕΣΩΤΗΣΑΙΧΜΑΛΩΣΙΑΣ",
    "normalized_ground_truth": "καὶ ἐγένετο ἐν τῷ τριακοστῷ ἔτει ἐν τῷ τετάρτῳ μηνὶ πέμπτῃ τοῦ μηνὸς καὶ ἐγὼ ἤμην ἐν μέσῳ τῆς αἰχμαλωσίας",
    "scribal_anomalies": ["scriptio continua", "lunate sigma", "nomina sacra overline"],
    "transcribed_by": "Demarquis Moss",
    "verification_status": "READY_FOR_BENCHMARK"
  }
]
```

---

## 6. Next Step

As soon as Demarquis pastes his transcriptions into the schema above, we can execute the benchmark runner script across all OpenRouter vision models!
