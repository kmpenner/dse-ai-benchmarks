"""Per-corpus scribe-habit notes for transcription prompts (Paleo Bench
lesson, implemented 2026-12-15; David Flood's `[pipeline]` notes).

The clean-suite prompts say "preserve scribal forms" generically. These
notes name what each scribe actually does — which letters are interchanged,
which marks are suspensions rather than letters, which spellings look wrong
to a reader who knows the language — so the model keeps apparent errors in
the diplomatic layer instead of silently restoring standard spellings.

Opt-in: `phase --scribe-habits` (or `scribe_habits: true` in config).
Off by default so runs stay comparable with the published clean suite;
the habit text changes the prompt, hence the cache key, hence the run.
"""
from __future__ import annotations

SCRIBE_HABITS = {
    "marchalianus": (
        "Codex Marchalianus (Vat. gr. 2125, p. 11), Greek uncial main hand:\n"
        "- Scriptio continua in the diplomatic layer; majuscule without accents/breathings.\n"
        "- Lunate sigma (ϲ) and lunate omega are this hand's letterforms, not errors.\n"
        "- Nomina sacra are contracted with an overline (e.g. θϲ with overline): "
        "transcribe the contraction, do not expand it in the diplomatic layer.\n"
        "- Itacistic spellings are as written (ει for ι, ο/ω and αι/ε interchanges): "
        "keep apparent errors exactly; a reader who knows Greek will restore the "
        "standard spelling, and that restoration belongs to the normalized layer only.\n"
        "- Word division in the manuscript is sparse and unreliable; do not "
        "modernize it silently in the diplomatic layer."
    ),
    "vatlat629": (
        "Vat. lat. 629 f. 3v (Isidore, De ortu et obitu patrum), Caroline-Gothic "
        "transitional minuscule:\n"
        "- Long s (ſ) and round s are the same letter; u/v and i/j are not "
        "distinguished by this scribe — do not import modern u/v or i/j choices "
        "into the diplomatic layer beyond the shapes written.\n"
        "- Superscript endings: -us/-ur are written as raised suspensions "
        "(e.g. ꝵ-type strokes over the stem); transcribe the mark, do not silently expand.\n"
        "- Brevigraphs: ꝑ (per/prae), ꝓ (pro), p̄ with a stroke (per/pro/prae/pri-), "
        "q with stroke/semicolon (que), ⁊/& (et). Transcribe the sign in the diplomatic layer.\n"
        "- e/æ/ę vary in this hand, as do c/t and r rotunda (ꝛ after o/p): keep the "
        "apparent error exactly as written; standard spellings go in the normalized layer.\n"
        "- A final horizontal stroke (macron) suspends -m/-n: mark it in the diplomatic "
        "layer, expand only in the normalized layer. Rubricated initials are text, not headings."
    ),
    "4q530": (
        "4Q530 (Book of Giants), Herodian square script on leather:\n"
        "- Final letter forms (ך ם ן ץ ף) are positional shapes of the same letters, "
        "not distinct letters; word-final position is as written.\n"
        "- A dot or circle above a letter (• / °) marks an uncertain reading "
        "(certain vs very probable): transcribe the letter with its uncertainty mark, "
        "never guess a clearer letter.\n"
        "- Brackets [ ] are editorial restorations and [ -- ] are lacunae: never fill "
        "a lacuna from a printed edition. What is not on the leather is not in the diplomatic layer.\n"
        "- Plene/defective spelling (presence or absence of vav/yod matres lectionis) "
        "is this scribe's habit: keep apparent errors exactly as written."
    ),
}

_MATCHERS = {
    "marchalianus": ("marchalianus", "vat.gr", "gr.2125", "2125"),
    "vatlat629": ("vatlat629", "vat.lat", "isidore", "lat.629"),
    "4q530": ("4q530", "aramaic", "giants"),
}


def corpus_key(bench: dict):
    """Corpus key for a benchmark entry, matched on id/siglum text."""
    hay = " ".join(str(bench.get(k, "")) for k in ("id", "siglum", "dataset", "corpus")).lower()
    for key, needles in _MATCHERS.items():
        if any(n in hay for n in needles):
            return key
    return None


def habits_for(bench: dict):
    """Scribe-habit note for this benchmark, or '' when none is defined."""
    key = corpus_key(bench)
    return SCRIBE_HABITS.get(key, "") if key else ""


def prompt_with_habits(bench: dict) -> str:
    """Task prompt plus habit note, for transcription tasks with a known corpus."""
    prompt = bench.get("prompt", "")
    if bench.get("task_type") != "transcription":
        return prompt
    note = habits_for(bench)
    if not note:
        return prompt
    return (f"{prompt}\n\n[SCRIBE HABITS — how this scribe actually writes; "
            f"keep apparent errors exactly as written in the diplomatic layer]\n{note}")


def draft_vote_check_prompt(draft_with_word_ids: str, corpus_key_name: str) -> str:
    """Prompt for one draft-vote checker (Paleo Bench pipeline.py pattern).

    The checker sees the draft word-by-word (ids L<line>.<pos>) and the page
    image, and may propose a correction per word. Corrections are reported
    as {original / correction} so the vote can be audited; standard-spelling
    restorations are explicitly not corrections of the diplomatic draft.
    """
    note = SCRIBE_HABITS.get(corpus_key_name, "")
    habits = f"\nScribe habits to keep in mind:\n{note}\n" if note else "\n"
    return (
        "You are checking a draft diplomatic transcription against the manuscript image. "
        "Each word has an id L<line>.<pos>. For EVERY word that is wrong as a reading "
        "of the ink, output one line:\n"
        "  L<line>.<pos>: {original / correction}\n"
        "Rules:\n"
        "- Correct only misreadings of letterforms. Do NOT correct spelling toward the "
        "standard form: this scribe's apparent errors stand (a reader who knows the "
        "language would restore them, which is exactly the silent normalization to avoid).\n"
        "- Do not expand abbreviations or suspensions in the diplomatic draft; flag only "
        "if the wrong abbreviation sign was read.\n"
        "- If a word is right, output nothing for it. If unsure, output nothing.\n"
        f"{habits}\nDraft:\n{draft_with_word_ids}"
    )
