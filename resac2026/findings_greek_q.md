# Findings: Greek Vision Benchmark, Codex Marchalianus (Vat. gr. 2125) p. 11

**Evidence memo for the RESAC 2026 paper** — Ken Penner, SSHRC IDG *Generative AI in
Digital Humanities Research Methodology*. Prepared 2026-08-20.

Run: `benchmark_results/greek_q_results_1787071894.json` (7 models, one page, zero
temperature, identical system prompt).
Scoring: [`score_greek_q.py`](../score_greek_q.py) → `..._scored.json`.
Consensus analysis: [`consensus_check_greek_q.py`](../consensus_check_greek_q.py).

Ground truth: TEI diplomatic transcription of *Lives of the Prophets* (Isaiah),
`transcription/data/raw_xml/Vat.gr.2125_0029_pa_0011_m.xml`, transcribed by
Demarquis Moss. 1,285 comparable characters.

---

## 1. Headline results

CER is computed on the diplomatic layer only, after stripping whitespace,
punctuation and diacritics, folding case, and folding all four sigma forms
(σ ς ϲ Σ Ϲ) to a single character. WER is computed against each model's *own*
normalized edition, because the diplomatic layer is deliberately scriptio
continua and therefore has no word tokens to align.

| Model | CER | WER (normalized) | Length ratio | Repetition | Nomen sacrum ΘϹ |
|---|---:|---:|---:|---:|---|
| google/gemini-3.1-pro-preview | **0.068** | **0.255** | 0.99 | 0.000 | preserved |
| anthropic/claude-opus-4.8 | 0.123 | 0.370 | 1.01 | 0.000 | preserved |
| openai/gpt-5.5 | 0.203 | 0.489 | 1.00 | 0.000 | lost |
| qwen/qwen3-vl-235b-a22b-thinking | 0.347 | 0.871 | 0.98 | 0.000 | lost |
| openai/gpt-4o | 13.610 | n/a | 14.32 | 0.989 | lost |
| google/gemini-2.5-pro | — | — | — | — | no output |
| google/gemini-3.7-flash | — | — | — | — | no output |

Repetition = 1 − (distinct 30-grams / total 30-grams); 0 means every window is
unique, values near 1 mean the output is a loop.

## 2. Four distinct failure modes, only one of them a transcription error

**(a) Degenerate looping.** GPT-4o emitted 14× the page's character count,
98.9% of it the single repeated phrase ΚΑΙΕΝΤΩΟΙΚΩΤΩΚΥΡΙΩ, until it hit the
16,384-token completion ceiling. The loop is not on the page at all. This is the
clearest case of an output that is fluent, Greek, plausible to a non-specialist,
and entirely fabricated.

**(b) Content-policy refusal.** Gemini 3.7 Flash returned
`finish_reason: content_filter`, `PROHIBITED_CONTENT`, with zero completion
tokens. Its visible reasoning trace shows it had correctly identified the page —
the title, the Isaiah *vita*, the Siloam water narrative — and was blocked at
emission. The blocked content is a sixth-century hagiographical account of a
prophet's martyrdom. Safety filters tuned on modern violent content misclassify
the primary literature of the religious traditions we study.

**(c) Infrastructure failure disguised as reasoning.** Gemini 2.5 Pro spent 5,381
tokens circling the same four-sentence summary of the task ("I'm currently
focused on transcribing page 11…") and was cut off by a 504 upstream idle
timeout without producing a single line of transcription.

**(d) Silent scholarly loss in otherwise good output.** GPT-5.5 and Qwen 3 VL
produce readable, plausible transcriptions that quietly drop the overlined
nomen sacrum ΘϹ. Gemini 3.1 Pro and Claude Opus 4.8 preserve it. All five
scoring models comply with the lunate-sigma instruction (98–100% of sigmas
rendered ϲ) — notably, better than the ground truth file itself, which mixes
lunate ϲ in the body with Σ in the title.

**Methodological point:** the harness logged all seven runs as `SUCCESS`.
Content filtering, upstream timeout and truncation all arrive inside an HTTP 200
response. `run_greek_q_benchmark.py` has been patched to classify from
`finish_reason` (BLOCKED / UPSTREAM_ERROR / TRUNCATED / EMPTY / SUCCESS).

## 3. The ground truth is the weaker party

Thirty loci exist where at least three of the four scoring models agree with each
other *and* depart from the human transcription — 36 characters, 2.8% of the
page. At these loci the models are, on internal linguistic grounds, right and the
ground truth is wrong:

| Ground truth reads | Models read | Comment |
|---|---|---|
| ΕΝΤΡΙϹΕΙϹ ΕΙϹ ΔΥΟ | ΠΡΙϹΘΕΙϹ ΕΙϹ ΔΥΟ | "sawn in two" — the standard text of the Isaiah martyrdom. The TEI even lemmatizes the word as πρίσις while transcribing the letters as τριϲειϲ. |
| ΑΤΩΛΕϹΕΝ | ΑΠΩΛΕϹΕΝ | TEI lemma is ἀπόλλυμι |
| ΟΛΙΓΝΡΗϹΑϹ | ΟΛΙΓΩΡΗϹΑϹ | ὀλιγωρήσας |
| ΔΙΑ ΤΟΝΤΟ | ΔΙΑ ΤΟΥΤΟ | |
| ΙΝΑ ΛΕΙΧΥΗ | ΙΝΑ ΔΕΙΧΘΗ | δειχθῇ |
| ΕΛΟϹΘΗ | ΕΔΟΘΗ | |
| ΤΩΝ ΒΑΙΩΝ | ΤΩΝ ΒΑϹΙΛΕΩΝ | "of the kings" |
| ΤΗϹ ΙΟΝ | ΤΗϹ ϹΙΩΝ | Zion |
| ΕΙϹΟΛΟΝ | ΕΙϹΟΔΟΝ | |
| ΟΑΛΩΜΩΝ | ϹΑΛΩΜΩΝ | Solomon |
| ΙΟΥΛΑΙΟΙ | ΙΟΥΔΑΙΟΙ | |
| ΟΙ ΠΟΛΕΩΟΙ | ΟΙ ΠΟΛΕΜΙΟΙ | "the enemies" |

The pattern is diagnostic: Δ→Λ, Ϲ→Ο, Μ→Ω, Π→Τ. These are confusions of visually
similar majuscule letterforms, i.e. the signature of an uncorrected machine pass,
not of a human reading Greek. The ground-truth file needs re-collation against
the image before any of the CER figures above can be called a model error rate.

**This is the paper's central finding.** In a human-in-the-loop workflow the loop
runs both directions: convergent disagreement among independent models is a cheap,
automatic flag for errors in the human transcription. The 30 loci took seconds to
locate and are exactly where an editor's attention is worth spending.

## 4. Open items before the paper is submission-ready

- [ ] Re-collate the 30 flagged loci against `Vat.gr.2125_0029_pa_0011_m.jpg`; publish a corrected TEI as v2 and re-score. Expect all CERs to fall.
- [ ] Report corrected CER alongside raw CER — the delta is itself the result.
- [ ] Tag the remaining nomina sacra in the TEI (only ΘϹ is currently marked).
- [ ] Confirm ΤΩΝ in the title line: all four models omit it.
- [ ] Re-run Gemini 2.5 Pro (timeout, not a real result) and Gemini 3.7 Flash (to confirm the block reproduces).
- [ ] Decide whether the Aramaic 4Q530 and Latin Isidore runs make this paper or stay in reserve.
