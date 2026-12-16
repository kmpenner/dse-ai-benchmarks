# NEXT — IDG

Outlook: Inbox/Research/AI/IDG

**Written 2026-08-30 by Hermes** from repo state, HANDOFF.md files, git status, and
folder contents. Inferred, not user-confirmed — correct freely.

## What should be done next

- [x] Greek ground truth settled (State C adopted, 1,287 chars).
- [x] Full conference paper rewritten: `resac2026/RESAC_2026_paper.md`.
- [x] 12-slide presentation deck & 16-minute script drafted: `resac2026/RESAC_2026_slides.md`.
- [ ] Review deliverables with Demarquis Moss for 3-gate HITL quality audit sign-off.
- [x] Rehearsal for RESAC 2026 panel (Saturday, Sept 26, 2026, 1:30–3:00 PM, Panel 4, Memorial University).
- [ ] Git commit working tree changes.

## Ground truth corrected; lessons from Paleo Bench (2026-12-15)

- [x] f.3v Latin ground truth audited against the image, both columns (prompted by Mark Thakkar on X). See `docs/conferences/resac2026/isidore_col1_ground_truth_audit_2026-12-15.md`. Rescored results: `benchmark_results/*_gt20261215_scored.json`. Not committed.
- [x] Re-judge clean-suite C: Latin and V: Latin (paid, ~$5–15; needs Ken's OK), then rebuild `clean_suite_master.csv` and the RESAC charts. **Done 2026-12-15:** judge-only re-score (`scripts/rejudge_latin.py`; phase-replay pilot discarded — it regenerated every answer), 83/83 configs, 368 new judge calls ($0.47) + coll regenerations; 18 retired-model configs have coll marked unscored. Folded + rebuilt (visual CER → master → Pareto; 83 included, same 21 exclusions). Method/results: `docs/conferences/resac2026/latin_rejudge_plan_2026-12-15.md` (as executed) and `resac2026/PROVENANCE.md` §5h.
- [x] Revise `findings_latin_isidore.md` and the RESAC paper with the corrected scores. **Done 2026-12-15:** findings re-scored vs corrected GT (3,711 chars; six partial captures unranked); paper Tables 1–6, counts (83 configurations / 72 models) and narrative figures recomputed from the rebuilt master.

Ideas from David Flood's Paleo Bench source (github.com/d-flood/paleo-bench), implemented 2026-12-15 unless noted:
- [ ] **Two human transcribers per page**, reconciled against the image (his "committee" ground truth). A single pass gave us dozens of errors. *Protocol + tooling done: `docs/conferences/resac2026/ground_truth_committee_protocol.md`, `scripts/reconcile_transcriptions.py` (word-ID disagreements) + tests. Awaiting two human transcribers (Ken/URA) on the next page.*
- [x] **Draft, then vote**: `scripts/run_draft_vote.py` (low-effort draft, 3 word-ID checks `L<line>.<pos>`, keep 2-of-3, named changes) + `editio-bench/config_draft_vote_latin.yaml`; mock mode tested offline (`tests/test_draft_vote.py`). Latin check prompt names our traps: -us/-ur superscripts, ꝑ/ꝓ/p̄, e/æ/ę, ſ/s (via `editio_bench/scribe_habits.py`). *Benchmark run itself not yet executed (paid).*
- [x] **Name scribal habits in the transcription prompt**: `editio_bench/scribe_habits.py` per-corpus notes (Marchalianus, Vat.lat.629, 4Q530), injected by `phase --scribe-habits` / `scribe_habits: true` in config (opt-in; changes cache key, so habit runs are a new configuration, not comparable with habit-free runs).
- [x] **Split CER** into normalization, misreading, and abbreviation handling: `CER_normalization` / `CER_misreading` / `CER_abbreviation` + `cer_split_counts` in both scorers (word-aligned diagnostic; Latin brevigraph expansion, Greek nomina-sacra expansion, Hebrew extant-only). Headline Latin/Hebrew CER verified unchanged.
- [x] **Look-alike folding** in `score_greek_q.py`: Latin/Cyrillic/Coptic letters inside predominantly-Greek words convert to Greek before scoring (word-context rule; blanket conversion tested and rejected — it converted leaked English prose). Legacy behaviour kept as `CER_pre_lookalike`. Median reported beside mean in both scorers and `score_visual_cer.py`.
- [x] **One recompute command**: `scripts/rescore_all.py` rescores saved answers from the GT on file per corpus (defaults: Latin JSON sidecar corrected 2026-12-15; Greek `_correct.xml` State C fingerprint 1287; Aramaic sidecar), prints embedded-vs-on-file GT fingerprints and flags stale embedded copies, writes `*_rescored.json` (never overwrites `*_scored.json`).
- [x] **Publish a per-line viewer**: `scripts/build_line_viewer.py` generates self-contained HTML (model vs GT, diffs marked, line highlighted on the IIIF image; verified IIIF URLs for Vat.lat.629/Vat.gr.2125 in `--help`). Smoke-tested on a real gt20261215 run. *Generate the published instance when results pages are next rebuilt.*
- [ ] **More pages, image type recorded** (colour vs microfilm), so rankings rest on more than one page per language. *Recording done: `image_type` on all image-bearing benchmarks (Greek/Latin colour, 4Q530 infrared per its Leon Levy source note) + `editio-bench/data/page_inventory.json` per-page manifest with admission criteria. Admitting actual new pages is curatorial (committee GT + rights) — pending.*
- [ ] Reply to David Flood on LinkedIn and compare notes; his minuscule lectionaries complement our Marchalianus. *Draft ready: `docs/conferences/resac2026/flood_reply_draft.md` (written fresh 2026-12-15; no earlier draft found in repo, mail, or session history). Sending is Ken's.*

## Email history
See `GMAIL-INDEX.md` in this folder.

- 2026-10-05 (Outlook Sent): RESAC done. Ken submitted the expense claim to AP Oct 1; Dean approved Oct 2. Ken sent Demarquis the Zotero skill for Superheroes collection cleanup (Sep 30). NEXT: watch for reimbursement; tick off the rehearsal item; decide on Receipts/ in the repo, then commit.
- 2026-10-05 (step taken): RESAC rehearsal item ticked (the panel took place Sep 26). Still open: reimbursement; Ken to decide whether Receipts/ belongs in git.
- 2026-10-22: GRF R0253025 overage resolved with Research Financial Ops (Natasha Neal); IDG is R0263019 (repo files corrected from R0253025). Hailey Murphy Ottawa travel ($2,599.35) disputed as not Ken's. Demarquis's pay moved to R0263019; at ~$580/biweekly the IDG balance after JE ~$3,848 (Natasha, Oct 22); at that rate funds run out about late December 2026. DECISION (Ken): stop paying Demarquis in December when funds run out; next installment $20,719 in June 2027. Ken to tell Demarquis the remaining balance.
