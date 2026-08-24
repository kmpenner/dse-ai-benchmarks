# OBJECTIVES

Scholarly editing in the humanities is a resource-intensive process
currently relying on traditional, deterministic computational methods.
The emergence of Generative Artificial Intelligence (AI) offers a
paradigm shift, yet the field lacks a validated methodology for applying
these tools to the rigorous demands of historical texts.

The primary objective of this project is to validate and determine the
efficacy of new AI-driven methods for analyzing, structuring, and
preparing texts for digital scholarly editions. This is a methodological
investigation; the objective is not the production of a digital edition
(which is the applicant's ongoing work), but the development of a
"Methodological Blueprint" for how AI can reliably augment the editorial
workflow.

Specifically, this project seeks:

1\. **To determine** which aspects of the scholarly edition workflow
(transcription, collation, translation, annotation) benefit most from
applying Generative AI tools versus traditional deterministic
algorithms.

2\. **To identify** the currently available AI tools and Large Language
Models (LLMs) most appropriate for low-resource ancient languages
(Ancient Greek, Hebrew, Aramaic).

3\. **To establish** the most effective prompt engineering and context
engineering protocols to mitigate "hallucination" and align AI outputs
with scholarly standards of philological accuracy.

# CONTEXT

## Originality and Significance

Digital Humanities (DH) is currently navigating an epistemological shift
from "deterministic curation"---typified by the rigid hierarchies of
XML/TEI---to "probabilistic generation." Current deterministic tools
offer stability but fail to handle the high levels of ambiguity inherent
in fragmentary manuscripts. While Generative AI offers a solution, its
deployment in "low-resource" languages like Ancient Hebrew and Aramaic
remains under-theorized. This project is significant because it
addresses the "critical juncture" where the "Archive" becomes the
"Algorithm". It moves beyond anecdotal experimentation to establish a
**Methodological Blueprint** that transitions the field from "black box"
trust to "glass box" verification .

## Theoretical Framework: Human-in-the-Loop (HITL)

The project operationalizes the **"Human-in-the-Loop" (HITL)** framework
defined by Monarch (2021), treating the scholar not as a passive
recipient of data but as an active agent in a cycle of "uncertainty
sampling". This approach is grounded in **"Post-Humanist" theory**
(Kumar & Karthikeyan, 2025), which posits that knowledge production in
the AI era is a result of "networked interpretation" between human
expertise and algorithmic agency.

We explicitly address the ethical mandate raised by Bender et al. (2021)
regarding **"Stochastic Parrots"**. Because LLMs optimize for
plausibility rather than historical truth, they are prone to
"hallucination"---generating readings that are grammatically perfect but
historically impossible. By placing the philologist in the loop as an
evaluator, we mitigate the risks of bias inherent in models trained
primarily on English-centric data.

**Relationship to Existing Literature**

This project builds upon the empirical precedent of the **Ithaca**
project (Assael et al., *Nature* 2022). Assael demonstrated that while
an autonomous model achieved only 62% accuracy in restoring ancient
Greek texts, accuracy jumped to **72%** when historians used the model's
suggestions to inform their judgment. We apply this specific
"synergistic multiplier" to a broader set of general-purpose LLMs.
Furthermore, we address the risk of **"Formal Stuckness"** identified by
Heuser (2025), where AI models tend to "normalize" valid scribal
anomalies, potentially erasing the variance that is central to textual
criticism.

## Relationship to Ongoing Research

As detailed in the application, this project represents a distinct
methodological break from my previous SSHRC-funded work (e.g., *Digital
Codex Marchalianus*). My prior research focused on the *production* of
specific editions using established methods. This project focuses on the
*experimentation* with new methods. I am treating the AI application
itself as the object of study, metaphorically "designing and testing the
crane" rather than "constructing the building."

## Contribution to Knowledge

The primary contribution is a "Methodological Blueprint": a set of
open-source protocols and scoring rubrics. This will allow the field to
move from anecdotal experimentation to reproducible science. The results
will be of immediate interest to digital archivists, researchers of
ancient texts, and library scientists managing large, unedited
historical collections.

# METHODOLOGY

The research will proceed through six phases over two years, validating
the methodology against "Ground Truth" data (existing critical editions)
using three distinct case studies.

## Phase 1: Tool Gathering (Year 1, Q1) 

We will aggregate a test suite of current tools, including
general-purpose LLMs (e.g., OpenAI's GPT, Anthropic's Claude, and
Google's Gemini) and domain-specific fine-tuned models where available.
We will benchmark them against the deterministic tools used in my
previous *Codex Marchalianus* workflow. This establishes a baseline for
efficiency and accuracy.

## Phase 2: Evaluating Existing Tools (Year 1, Q2) 

Undergraduate Research Assistants (URAs) will benchmark these tools
against standard "deterministic" tools used in my previous workflows.
This establishes a baseline for efficiency and accuracy.

## Phase 3: Gap Analysis (Year 1, Q3) 

The PhD student will lead a Gap Analysis, identifying specific
linguistic failure points. For example, does the model fail at
morphological segmentation in Aramaic but succeed in Greek syntax?
Drawing on Elrod's (2023) findings regarding **Biblical Hebrew syntax
hallucinations**, we will test whether models correctly identify oblique
morphological stems (e.g., *aphel* vs. *pael*) or if they provide
plausible but linguistically unfounded explanations. We will also assess
the "Tokenization Tax" described by Bender, measuring how often Semitic
roots are fractured by standard tokenizers. This categorizes errors to
inform the prompt engineering phase.

## Phase 4: Evaluating General-Purpose LLMs (Year 1, Q4) 

We will test "Prompt Engineering" protocols (e.g., Chain-of-Thought,
Negative Constraints) to resolve the gaps identified in Phase 3.
Specifically, we will develop "Negative Prompts" to counter the
**"Formal Stuckness"** predicted by Heuser, explicitly instructing
models *not* to standardize scribal orthography.

## Phase 5: Establishing an Integrated Workflow (Year 2, Q1-Q2) 

Based on the Year 1 data, the Principal Investigator and PhD student
will design the "Methodological Blueprint" using the editorial taxonomy
proposed by Pollin et al. (2025), distinguishing between "Text
Establishment" (transcription) and "Normalization". This phase produces
the open-source **Prompt Library**, a repository of validated prompt
structures for ancient languages.

## Phase 6: Testing the Workflow (Year 2, Q3-Q4) 

The final workflow will be stress-tested using three diverse case
studies to ensure the methodology is not language-specific.

1\. **Aramaic (Dead Sea Scrolls):** Building on the paleographic success
of the **Enoch** project (Popović et al., 2025), we will test the
model's ability to handle textual lacunae in the *Book of Giants*,
specifically verifying if AI detects patterns invisible to the human eye
while avoiding the "hallucination of certainty".

2\. **Greek:** The *Lives of the Prophets* in Codex Marchalianus
(utilizing image-to-text validation).

3\. **Latin:** A medieval pseudepigraphon (*Martyrdom and Ascension of
Isaiah*), testing the handling of high-variance medieval spelling.

## Evaluation Strategy 

Evaluation will not rely on AI self-reporting. We will use a
**Human-in-the-Loop** scoring rubric. Undergraduate Research Assistants
will blindly grade AI outputs against "Ground Truth" critical editions,
scoring for lexical accuracy, morphological correctness, and handling of
uncertainty. This pedagogical model transforms students from data-entry
clerks into "validators," fostering the **AI Literacy** required for the
future of the discipline.

## Data Management 

All prompt logs, scoring rubrics, and the final Blueprint will be
deposited in GitHub and StFX Scholar, adhering to FAIR principles
(Findable, Accessible, Interoperable, Reusable).
