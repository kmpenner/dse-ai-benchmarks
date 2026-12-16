<!-- DRAFT — not sent. Written fresh 2026-12-15: no earlier Flood draft
was found in the repo or in ~/mail_envelopes.jsonl (the only references
are NEXT.md:32, "draft in session 2026-12-15", and the paleo-bench
reading logged in LEDGER.md). -->

Dear David,

Thank you for Paleo Bench — and for putting the source up
(github.com/d-flood/paleo-bench). We've been benchmarking vision models
on manuscript transcription for our SSHRC project (Latin Isidore,
Vat.lat.629 f. 3v; Greek Codex Marchalianus, Vat.gr.2125 p. 11; Aramaic
4Q530), and your implementation details have been more useful to us
than most of the literature: concrete, checkable, and honest about
where the scores come from.

Several of your ideas we're adopting outright, and I'd value comparing
notes:

- **Draft-then-vote.** Your pipeline — a low-thinking draft checked
  three times by word ID (`L<line>.<pos>`), keeping corrections at
  least 2 of 3 checks agree on, with Argon improving from 1.93% to
  1.22% CER, better than high thinking — is exactly the kind of result
  we need to test. We've started building the human version of the
  same machinery (two blind transcribers, a machine-generated
  disagreement list by word ID, adjudication against the image). For
  the model version, our Latin check prompt would need to name the
  traps our scribe sets: -us/-ur superscripts, ꝑ/ꝓ/p̄, e/æ/ę, ſ/s.
  Have you found the checker's prompt discipline (what to look for,
  per script) matters as much as the vote threshold?
- **Splitting CER.** Your separation of normalization (standard
  spelling restored), misreading, and abbreviation handling matches a
  problem we keep hitting: a single CER number can't tell us whether a
  model misread the page or merely expanded the abbreviations
  differently. We'd like to adopt the split and report it alongside
  the headline figure.
- **The per-line viewer.** Your align/regions/overlay design (model
  vs ground truth, differences marked, line highlighted on the IIIF
  image) is what we're building for our results pages, so readers can
  audit both the models and our ground truth.

Your minuscule lectionaries nicely complement our Marchalianus: a
bold uncial biblical codex is a very different transcription problem
from later minuscule hands, and having both in the literature helps
everyone calibrate what "good" OCR actually means per script.

One hard lesson on our side, which your committee ground truth
vindicates: we scored the Latin page against a single-pass
transcription, then audited it against the image on 2026-12-15 and
found dozens of errors in that one folio — at least 18 substantive
misreadings in column 1 alone, mostly abbreviation marks and
superscripts we'd expanded or dropped silently. Every score computed
against it had to be recomputed. Your two-transcriber committee
approach is now our protocol too.

Would you be open to a call to compare notes — particularly on the
draft-then-vote checker prompts, and on recording image type (colour
vs microfilm) per page, since your folios show how dramatically it
moves the numbers? We're at a small conference panel stage this
autumn but the benchmarking continues into next year.

With thanks,

Ken Penner
StFX University
