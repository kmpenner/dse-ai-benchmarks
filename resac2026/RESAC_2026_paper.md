# Digitizing Ancient Religious Texts in the Age of Artificial Intelligence

**Ken M. Penner, St. Francis Xavier University**
RESAC 2026 · Memorial University, St. John's · 25–26 September 2026
*Draft 1 — 2026-08-20 — ~2,500 words / ≈20 minutes*

---

## 1. The question behind the hype

Every few months a new vision-language model is announced with the claim that it
can read manuscripts. For those of us who work with the primary texts of ancient
religious traditions, the claim is not idle. Transcription is the slow, expensive,
unglamorous foundation of everything else we do: no critical edition, no
translation, no commentary, no classroom text without it. If a model can read a
sixth-century Greek majuscule page in thirty seconds, that changes the economics
of our field.

The claim is also not testable in the form it is usually made. "It can read
manuscripts" is not a research finding. What I want to report today is a first
attempt, under a SSHRC Insight Development Grant, to turn that claim into
something a text critic can actually evaluate: what exactly do these systems get
right, what exactly do they get wrong, and — the question I did not expect to be
asking — what happens when the model and the human transcriber disagree.

My argument has three parts. First, frontier models are now genuinely competent
at ancient Greek majuscule, with character error rates in the single digits.
Second, their failures are not the failures we were braced for, and three of the
four failure modes I will describe are invisible to anyone reading the output
without the manuscript in front of them. Third — and this is where the paper
turned on me — when a page is put to several independent models at once, the
places where they all agree *against* the human transcription are, in my test
case, overwhelmingly places where the human was wrong. The human-in-the-loop runs
in both directions.

## 2. The test case

The page is Codex Marchalianus, Vatican, Biblioteca Apostolica Vaticana, Vat. gr.
2125, page 11: the opening of the *Lives of the Prophets* (*Vitae Prophetarum*),
the *vita* of Isaiah. Marchalianus is a sixth-century Egyptian codex, written in
a clean biblical majuscule, in *scriptio continua*, with lunate sigma throughout
and nomina sacra under the usual overline. It is a good test page precisely
because it is not a hard page. The hand is regular, the parchment is sound, the
text is known. If models fail here, they fail everywhere; if they succeed here,
we have learned only that the easy case is easy — but we have learned *how* they
fail, which is the point.

My research assistant, Demarquis Moss, produced a diplomatic TEI transcription
of the page from the Vatican Library's IIIF master scan: 1,285 characters,
scriptio continua preserved, lunate sigma preserved, one nomen sacrum tagged,
every word lemmatized and morphologically coded. That file is the ground truth
against which everything below is measured. I will be returning to that phrase,
"ground truth," with some embarrassment.

Seven vision-language models received the identical page image and the identical
system prompt at temperature zero: Gemini 3.1 Pro, Gemini 2.5 Pro, Gemini 3.7
Flash, Claude Opus 4.8, GPT-5.5, GPT-4o, and Qwen 3 VL. The prompt named the
manuscript, named the text, and gave six explicit philological constraints —
preserve scriptio continua, use lunate sigma, preserve nomina sacra, mark
lacunae with brackets and do not fabricate, transcribe only this page, and
supply a normalized edition separately from the diplomatic layer.

I scored the diplomatic layer for character error rate after folding case,
stripping diacritics and punctuation, and collapsing all four sigma forms to
one; word error rate against each model's own normalized edition, since a
scriptio continua transcription has by definition no word tokens to align; and
then a set of philological fidelity measures — lunate sigma rate, survival of
the nomen sacrum, bracketed lacuna markers, and a degenerate-repetition score.

## 3. What the numbers say

Four of the seven models produced a usable transcription.

| Model | CER | WER | Nomen sacrum ΘϹ |
|---|---:|---:|---|
| Gemini 3.1 Pro | 0.068 | 0.255 | preserved |
| Claude Opus 4.8 | 0.123 | 0.370 | preserved |
| GPT-5.5 | 0.203 | 0.489 | lost |
| Qwen 3 VL | 0.347 | 0.871 | lost |
| GPT-4o | 13.610 | — | lost |
| Gemini 2.5 Pro | — | — | no output |
| Gemini 3.7 Flash | — | — | no output |

A 6.8% character error rate on unsegmented sixth-century majuscule, from a
general-purpose model given nothing but a page image and a paragraph of
instructions, is a real result. It is not good enough to publish. It is easily
good enough to be worth correcting rather than starting from scratch — which is
the only threshold that matters for workflow.

Compliance with the philological constraints was also better than I expected.
Every scoring model held scriptio continua without inserting a single word space
into the diplomatic layer, and rendered 98–100% of sigmas as lunate ϲ. That is
worth pausing on: the models followed the lunate-sigma instruction more
consistently than our own ground-truth file, which mixes lunate ϲ in the body
with ordinary Σ in the title. Instruction-following on scribal convention is,
for now, a solved problem. It is the reading of the letters that is not.

## 4. Four ways to fail, three of them invisible

The three models that produced nothing failed in three different ways, and the
differences matter more than the failures.

**GPT-4o looped.** It produced fourteen times the page's character count, of
which 98.9% was a single phrase repeated until it hit the completion-token
ceiling: ΚΑΙΕΝΤΩΟΙΚΩΤΩΚΥΡΙΩ, "and in the house of the Lord," over and over. The
phrase is not on the page. It is good Greek, it is liturgically plausible, and it
is entirely fabricated. This is the hallucination we all warn about, and it is
the *least* dangerous of the four failures precisely because it is so obvious.
Nobody is fooled by it.

**Gemini 2.5 Pro stalled.** It spent five thousand reasoning tokens restating the
task to itself in slightly different words — "I'm currently focused on
transcribing page 11 of the Codex Marchalianus" — and was terminated by a
gateway timeout before emitting a single line.

**Gemini 3.7 Flash was blocked.** Its visible reasoning shows it had read the
page correctly: it identified the title, the Isaiah *vita*, the Siloam water
narrative. Then the response was killed by the provider's content filter, with
the code `PROHIBITED_CONTENT` and zero tokens emitted. The prohibited content is
a sixth-century hagiographical account of a prophet being sawn in two.

I want to dwell on that one, because it is the finding of most direct concern to
this room. Safety filters are tuned on modern violent content. The primary
literature of the religious traditions we study is full of martyrdom, warfare,
sacrifice, and atrocity, and a system that cannot process the death of Isaiah
cannot process the Hebrew Bible, the Passion narratives, the Acts of the Martyrs,
the Qur'anic punishment stories, or most of the hagiography of any tradition. This
is not a hypothetical risk to religious studies as a digital discipline. It is a
measured, reproducible refusal on a canonical text, from a current commercial
model, in August 2026. Any infrastructure we build on commercial APIs inherits a
content policy written by people who were not thinking about us.

**And the fourth failure is the quiet one.** GPT-5.5 and Qwen 3 VL produced
transcriptions that read perfectly well, and silently dropped the overlined ΘϹ,
writing out or omitting what the scribe had contracted. Nothing in the output
announces this. A reader without the image cannot detect it. The nomen sacrum is
not decoration: it is evidence about the scribe, the scriptorium, and the
devotional practice of the copyist, and it is exactly the sort of thing a
diplomatic transcription exists to record. A model that gets the letters right
and the abbreviations wrong has produced something that looks like a diplomatic
transcription and is not one.

There is a methodological postscript here that cost me an afternoon. Our
benchmark harness recorded all seven of these runs as `SUCCESS`. The content
filter, the timeout, and the truncation all arrive inside an HTTP 200 response;
only the `finish_reason` field distinguishes them. Anyone building this kind of
evaluation should classify from `finish_reason`, not from the status code, or
they will publish a table in which a refusal and a transcription look the same.

## 5. When the models are right and the editor is wrong

Now the part I did not plan to write.

Having four independent transcriptions of the same page, I looked for the places
where the models agreed with each other and disagreed with our TEI file. There
are thirty such loci, touching 2.8% of the page's characters. I expected these to
be shared model failure — the same visual confusion tripping up systems with
similar training. They are not. At essentially every one of them, the models are
right and our transcription is wrong.

Our file reads ΕΝΤΡΙϹΕΙϹ ΕΙϹ ΔΥΟ. Every model reads ΠΡΙϹΘΕΙϹ ΕΙϹ ΔΥΟ, "sawn in
two" — which is the standard text of the Isaiah martyrdom, and which our own file
tacitly concedes, since the TEI lemmatizes the word as πρίσις while transcribing
the letters as τριϲειϲ. Our file reads ΑΤΩΛΕϹΕΝ where the models read ΑΠΩΛΕϹΕΝ
and our own lemma is ἀπόλλυμι. Elsewhere: ΟΛΙΓΝΡΗϹΑϹ for ΟΛΙΓΩΡΗϹΑϹ; ΕΛΟϹΘΗ for
ΕΔΟΘΗ; ΤΩΝ ΒΑΙΩΝ for ΤΩΝ ΒΑϹΙΛΕΩΝ, "of the kings"; ΤΗϹ ΙΟΝ for ΤΗϹ ϹΙΩΝ, Zion;
ΕΙϹΟΛΟΝ for ΕΙϹΟΔΟΝ; ΟΑΛΩΜΩΝ for ϹΑΛΩΜΩΝ, Solomon; ΙΟΥΛΑΙΟΙ for ΙΟΥΔΑΙΟΙ; ΟΙ
ΠΟΛΕΩΟΙ for ΟΙ ΠΟΛΕΜΙΟΙ, "the enemies."

Several of these are not merely wrong readings; they are not Greek words. And
the errors have a signature: Δ read as Λ, Ϲ read as Ο, Μ read as Ω, Π read as Τ.
Those are confusions of visually similar majuscule letterforms with no
linguistic component whatsoever — the mistakes of a pipeline that is matching
shapes, not of a human being reading a sentence. The reasonable inference is
that our "human" ground truth was itself produced with machine assistance and
insufficiently corrected. That is a finding about my own lab's workflow, and I
would rather report it than not.

Two consequences follow, one narrow and one general.

The narrow one: the character error rates in section 3 are inflated, and I cannot
yet say by how much. Some fraction of every model's measured error is our error,
scored against them. The corrected figures — after re-collation of the flagged
loci against the image — will be lower, and the size of that correction is itself
a result worth publishing.

The general one is the argument I want to leave you with. We have been framing
the human-in-the-loop as a one-way relationship: the machine drafts, the scholar
corrects. That framing assumes the scholar is the reliable party. Sometimes we
are not. We are tired, we are working at speed, we are transcribing a page we
have read a hundred times and our eye supplies what our attention misses. What
this experiment suggests is a genuinely reciprocal arrangement — not because
models are more accurate than trained palaeographers, but because their errors
are *uncorrelated* with ours. They fail at reasoning about context; we fail at
sustained attention to letterforms. Where several independent systems converge
against the editor, that convergence is a cheap, automatic, and in this case
remarkably precise flag for where the editor's attention should go. Thirty loci
on this page, located in seconds, and the list was almost entirely signal.

## 6. What this means for the classroom

The abstract for this paper promised something about teaching, and I will keep
that promise briefly, because the pedagogical implication follows directly from
the finding.

The temptation with these tools in a Greek or Hebrew class is either
prohibition — students may not use them — or capitulation. Neither is defensible,
and this experiment suggests a third thing to do instead. Give the students the
image, the model's transcription, and the published edition, and ask them where
the three disagree and which is right. That exercise cannot be done without
actually reading the manuscript. It cannot be outsourced to the model, because
the model is one of the parties on trial. It teaches collation, which we
otherwise struggle to make concrete, and it teaches AI literacy of the only kind
worth having: the habit of asking not whether the machine is right but how one
would know.

The methodological blueprint this project is building is, in the end, a small
claim. Frontier models can read a clean majuscule page at single-digit character
error, they fail in ways that are largely invisible without the image, they may
simply refuse to process our source material for reasons that have nothing to do
with scholarship, and their disagreements with us are worth taking seriously in
both directions. None of that is an argument for or against using them. It is an
argument for measuring, publicly and reproducibly, and for keeping the image on
the desk.

---

### Notes for revision

- Section 3 table must be regenerated after re-collation; report raw and corrected CER side by side.
- The Aramaic (4Q530) and Latin (Isidore, Vat. lat. 629) runs are not yet scored. If they land before September, §4 gains a cross-linguistic paragraph; if not, mention them only as work in progress.
- Verify the ΤΩΝ in the title line against the image — all four models omit it, which by §5's own logic makes it a flagged locus.
- Credit Demarquis Moss by name in the delivered talk, and be careful that §5 reads as a finding about the workflow, not about him. Consider rephrasing "our transcription is wrong" as "the file as it stands is wrong."
- Acknowledge SSHRC IDG and the Vatican Library's IIIF programme.
