# RESAC 2026 — Presentation Outline (restructure)

**Working title:** *From Author to Editor: What Generative AI Changes in Editing Ancient Religious Texts*
**Subtitle:** Evidence from 57 model configurations on Greek, Latin, and Aramaic manuscripts
**Slot:** Sat 26 Sep 2026, Panel 4 · 16 min + Q&A · Penner & Moss

**Thesis (one sentence):** AI does not remove the scholar. It moves every member of the team up one rung: the drafting moves to the machine, and human effort shifts to the start and end of a project, where the most discernment is needed.

**Arc:** hook (the pace shift) → how the work now flows (the 90/10/1 escalation cascade) → where it breaks (limitations) → how to choose tools (model selection; speed and cost) → where human effort goes (the shaping stages) → what that does to the team (everyone moves up a rung) → how we teach it (the Digital Methods course) → what to use (recommendations).

Numbers below come from `clean_suite_master.csv` (57 configs that pass the ≥90% coverage and no-cache-replay gates; rebuilt 2026-09-22) and from `PROVENANCE.md`. One judge score has been corrected in the data: `mimo-v2.6-flash (none)` got 100 on the Aramaic image task for falsely replying that no image was attached. It now scores 0 (`PROVENANCE.md` §5d). Timing figures marked *practitioner estimate* are drawn from the project's own experience and should be presented as such.

---

## 1. The pace shift · 1:15

- **Claim:** The time needed for the basic editorial tasks has collapsed.
- **Content:**
  - Transcription: it took our R.A., Demarquis Moss, **4–5 hours** to transcribe a page of a Greek manuscript by hand. Checking the AI's transcription of a page thoroughly now takes him **about 20 minutes**, roughly **12–15× faster**.
  - Lemmas & MSD (morphosyntactic description) tagging: **days → about a 5-minute AI pass plus a human check**. The human check runs **5–10× faster** than doing the tagging from scratch *(practitioner estimate)*.
- **Visual:** Two horizontal time bars (4–5 h vs. 20 min; days vs. minutes). Nothing else on the slide.
- **Line to land:** "The question is no longer whether this saves time. The question is where the saved time goes."

## 2. What we tested · 1:15

- **Claim:** These estimates rest on a controlled benchmark, not on anecdote.
- **Content:**
  - Three manuscripts along a damage gradient: Latin *Vat.lat.629* f. 3v (Caroline minuscule), Greek *Vat. gr. 2125* p. 11 (Codex Marchalianus, uncial), Aramaic 4Q530 (*Book of Giants*, IAA infrared).
  - 13 scored tasks across the editorial workflow: visual transcription, collation, translation, lacuna handling, annotation (lemma/MSD), TEI encoding.
  - 44 models / 57 verified configurations; three-judge consensus scoring.
  - Integrity gates. We withdrew our own headline numbers when they failed an audit (see §7).
- **Visual:** Three manuscript crops (`crop_latin_vatlat629_f3v_lines1_4.jpg`, `crop_greek_marchalianus_p11_lines1_4.jpg`, `crop_aramaic_4q530_frag6.jpg`) above a six-phase strip.

## 3. The escalation cascade: 90 / 10 / 1 · 1:30

- **Claim:** The saving comes from a filter, not from full automation. That filter is why human effort drops by about an order of magnitude.
- **Content:**
  - About **90%** of the AI's draft is right as it stands.
  - The **R.A.** revises the other **~10%**.
  - The R.A. escalates about a tenth of those revisions (**~1%** of the total) to the **supervisor**.
- **Evidence anchor:** On Greek Q p. 11, the best model's character error rate is **0.0365**, i.e. about 96% of characters are right before any human touches them (`PROVENANCE.md` §3). When models disagree, that disagreement locates the loci to check (`collation_worksheet_Q11.md`). The R.A.'s 20-minute check (§1) is the "10%" step in practice.
- **Visual:** A funnel from 100 to 10 to 1, labelled Computer → R.A. → Supervisor.
- **Caveat to say aloud:** 90/10/1 is our rough impression, not a measured rate.

## 4. Limitations: where the cascade breaks · 1:30

- **Point of the slide:** the 90/10/1 cascade depends on the AI's first draft being mostly right, and that depends on the condition of the manuscript more than on the model. On a legible page the R.A. edits; on a damaged fragment there is nothing worth editing, and the human is the author again.
- **Content (character error rate on the four cropped lines, 57 configurations):**
  - Latin, *Vat.lat.629* (clean Caroline minuscule): median CER **0.03**; 37 of 57 configurations at or below 0.05.
  - Greek, *Vat. gr. 2125* (uncial, *scriptio continua*): median **0.13**; 14 of 56 at or below 0.05.
  - Aramaic, 4Q530 (carbon ink on damaged leather): median **0.80**, best **0.63**; none usable as a draft.
  - The judge scores tell the same story: Aramaic visual transcription averages **7.0/100**, against 72–87 for the text-based phases.
- **Line to land:** "The machine's draft is only as good as the page. Where the page is gone, the scholar is still the author."
- **Visual:** The three manuscript crops side by side, each labelled with its median CER.

## 5. Use different models for different tasks and languages · 1:30

- **Claim:** No single model is best at everything, so choose per task and per language.
- **Content:**
  - Leaders by phase:
    - Collation: Grok 4.7 (96.7) and GPT-6 Astra (94.5).
    - Translation: Gemini 3.1 Pro and Grok 4.7 (97.0 each).
  - Leaders by language:
    - Latin: Gemini 3.7 Flash (92.4).
    - Greek: Gemini 3.1 Pro (91.7).
    - Aramaic: Claude Fable 5.1 (87–91), with the next best at 78.5.
  - **Routing:** if you pick the best model for each task, using only configurations that cost under $0.20 per full suite, you score **89.2**. The single best model scores **90.3** and costs **$1.72**.
- **Visual:** `clean_chart_pareto_cost_by_task.png`, or a small table of the leader for each language.

## 6. Speed and cost tend to correlate · 1:15

- **Claim:** A guiding principle for choosing models: fast models are usually cheap ones, and a slower model is not a better one.
- **Content:**
  - Across the 57 configurations, **log cost vs. log latency: r = 0.57**, but **quality vs. latency: r ≈ 0.04**.
  - For the three leading models, turning up reasoning effort did not buy quality:

    | Model | None | Low | High | Extra cost of high |
    |---|---|---|---|---|
    | Claude Fable 5.1 | 90.3 | — | 83.6 | +22% |
    | GPT-6 Astra | 83.5 | — | 80.2 | 4.4× cost, 5× time |
    | Gemini 3.7 Flash | 78.1 | 80.4 | 77.5 | 2× cost |

  - (Not universal: six of the eleven models run at several settings gained 1–7 points at a higher setting, e.g. GPT-6 Luna 64.4 → 70.5, but none reached the leading group.)

  - Free tiers: Nex N2.5 Pro scored 60.7 but took **3.5 hours** of queueing.
- **Visual:** `clean_chart_pareto_latency.png`.

## 7. Where human effort goes: the shaping stages · 2:00

- **Claim:** AI compresses the trial-and-error middle of a project. Human effort now concentrates at the **beginning** (shaping the input: parameters, standards, goals, methods) and the **end** (shaping the output: interpreting and presenting results). That is where it belongs, because those are the stages that need the highest-level discernment.
- **Case study: our own project.**
  - **Beginning — a standards decision.** Our first Greek ground truth had staged the normalized edition as if it were the diplomatic transcription; scored against it, the best Greek CER was **0.095**. The State C ruling on the diplomatic baseline moved it to **0.0365**. Part of the "difficulty" was produced by the standards (`greek_gt_decision_memo.md`, `PROVENANCE.md` §3).
  - **End — an interpretation decision.** Our integrity audit found a "70.5" score based on only 2 of 13 tasks, and "separate" runs that were really cache replays of the same run. We withdrew both (`PROVENANCE.md` §5b). Likewise, two of three judges gave 100/100 to a model that answered the Aramaic image task with "no image was attached". No script flagged any of these as wrong.
- **Visual:** Two effort profiles across project time. Before AI, effort bulges in the middle. With AI, effort bulges at both ends (a bow-tie shape).

## 8. Everyone moves up a rung · 1:45

- **Claim:** The tasks a computer can now do are the tasks an R.A. used to do. The tasks an R.A. can now do are the tasks a supervisor used to do. Every person on the team works at a higher level, and the human role shifts from **author** to **editor**.
- **Content:** Computer → R.A. → Supervisor → P.I., each shifted one rung up.
  - Example: our R.A. (Demarquis Moss) ruled on disputed Latin ground-truth readings against Chaparro Gómez (1985) and audited benchmark tasks and judges. That is editorial work a supervisor would once have done (`monday_debrief_deliverables.md` §1).
- **Visual:** Before/after ladder diagram. Each role's box slides up one rung.

## 9. Teaching the ladder: the Digital Methods course · 1:30

- **Claim:** If every rung moves up, students have to learn the whole ladder: what the work is by hand, what tools already automated, and what it takes to shape an LLM's input and judge its output.
- **Content:** The course spends one week on each phase of a digital scholarly edition:
  - Cataloguing · Imaging · Transcribing · Normalizing · Collating · Lexical & morphological markup · Translating · Annotating · Presentation · Publication.
- Each week has three meetings on the same task:
  1. **By hand:** typing the data, human only.
  2. **Pre-AI tools:** deterministic algorithms or bespoke applications do the same work more efficiently.
  3. **General-purpose LLMs:** students put the input into a form the LLM can work with, then curate what it produces.
- **Why it fits the argument:**
  - The three meetings follow the ladder from §8: human → computer tool → AI.
  - Meeting 3 trains exactly the shaping stages from §7: shaping the input and curating the output.
  - Meeting 1 is what makes curation possible: you cannot judge a transcription you could not have made yourself.
- **Visual:** A 10 × 3 grid (weeks × meetings), with the human's role in meeting 3 marked at the input and output ends.

## 10. Model recommendations · 1:30

| Need | Use | Clean-suite evidence |
|---|---|---|
| Budget | Gemini 3.7 Flash (low) | 80.4 · $0.14 per suite · 87 s |
| Balanced | GPT-6 Astra (none) | 83.5 · $0.60 · 292 s |
| Highest quality | Claude Fable 5.1 (none) | 90.3 · $1.72 · 504 s |
| Collation | Grok 4.7 (low) / GPT-6 Astra | 96.7 / 94.5 |
| Translation | Gemini 3.1 Pro / Grok 4.7 (none) | 97.0 / 97.0 |

- **This week's snapshot:** these picks reflect runs from September 2026 and will be out of date in weeks, perhaps days, as new models appear. Say so on the slide.
- **Practice rules:**
  - Set reasoning effort as low as possible, off if the model allows it. Every leading configuration ran with reasoning off or low (§6).
  - Free tiers are fine for trying things out, but don't expect paid-tier quality, and on a larger project they will often run out of quota.
  - Run two model families and review where they disagree.
- **The durable point:** AI does not do the work for you. It speeds the work up by moving you from author to editor, not by becoming the author in your place. The model list changes; that division of labour does not. Before committing to a model, benchmark it on a few pages of your own material.

## 11. Close: from author to editor · 0:45

- Restate the thesis in one line. Point to the open deliverables (`editio-bench`, `PROVENANCE.md`). Thank the audience.

**Total ≈ 15:45**

---

## Items in the current paper and slides to drop or correct

| Current claim | Problem | Replace with |
|---|---|---|
| Phase means 38.6 / 58.1 / 64.0 / 68.5 / 74.2 / 88.4 (slide 8, paper Fig. 1) | Not in any results file | Clean-suite means: Visual 24.1, Encoding 62.8, Collation 72.8, Annotation 76.7, Lacuna 77.6, Translation 87.2 |
| "Dual-image feeding cut crack confabulation by over 40%" (slide 9, paper §7) | No provenance entry | Source it or drop it |
| "62 model configurations" | Counts rows before the gates | 57 gated configurations |
| "16-task suite" | 13 tasks are scored | 13 scored tasks |
| Q&A: "$0.0137/task", "300-page codex under $45" | $0.1376 / 13 = $0.0106 per task; the codex figure has no source | Recompute or drop |
| "Gemini 3.7 Flash 100% blocked on Greek Isaiah", Opus 5 billing, blank-leather control | Off the talk's argument | Drop from the talk; the paper can keep them |
| Three HITL gates with "inter-annotator reliability" | Only 2 of 16 tasks are calibrated in `hitl_comprehensive_audit.csv` | Say "in progress", or fold into §7 |
| 90%/10% "workflow inversion" slide | Superseded | §3 (cascade) + §7 (shaping stages) |
| "Initial Greek CERs of 12–15%" (paper §3; earlier drafts of this outline) | 0.121 is WITHDRAWN and 0.149 was scored with the old splitter (`PROVENANCE.md` §3) | State A re-scored: best 0.095 (Gemini 3.1 Pro); State C: 0.0365 |
| Four methodological traps (slide 2) | Too long for the new arc | Move to the paper |
| Four-criterion forensic audit exercise (slide 11) | Replaced by the Digital Methods course design (§9) | Move to the paper if wanted |
