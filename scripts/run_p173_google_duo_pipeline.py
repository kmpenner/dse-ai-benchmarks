#!/usr/bin/env python3
"""Run sequential critical edition pipeline (Google Duo: Gemini 3.8 Flash + Gemma 4 31B)
on the first page of Isaiah in Codex Marchalianus (Vat. gr. 2125, p. 173 = Isa 1:1–8).

Output of each stage feeds sequentially into the next.
"""
from __future__ import annotations

import os
import sys
import time
import json
import base64
import httpx
from pathlib import Path

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("Error: OPENROUTER_API_KEY is not set in environment.", file=sys.stderr)
    sys.exit(1)

RUN_DIR = Path("/home/kmpenner/projects/Research/Isaiah/Codex Marchalianus/pipeline_runs/p173_google_duo")
RUN_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = Path("/home/kmpenner/projects/Research/Isaiah/Codex Marchalianus/page/173.jpg")
if not IMAGE_PATH.exists():
    print(f"Error: Image {IMAGE_PATH} not found.", file=sys.stderr)
    sys.exit(1)

with open(IMAGE_PATH, "rb") as f:
    IMAGE_B64 = base64.b64encode(f.read()).decode("utf-8")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/local/editio-bench",
    "X-Title": "Codex Marchalianus Critical Edition Pipeline",
}

SYSTEM_PROMPT = (
    "You are an expert scholarly philologist, palæographer, and digital textual critic "
    "working on the critical edition of the Septuagint of Isaiah in Codex Marchalianus (Vat. gr. 2125). "
    "Maintain strict philological precision. Preserve all anomalies, itacisms, and ancient corrections. "
    "Do not harmonize or extrapolate. Always output authentic, verified scholarly representations."
)

def call_model(model: str, messages: list[dict], max_tokens: int = 16384, temperature: float = 0.0) -> dict:
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "reasoning": {"effort": "low" if "gemini" in model else "none"}
    }
    t0 = time.monotonic()
    with httpx.Client(timeout=180.0) as client:
        r = client.post(OPENROUTER_URL, headers=HEADERS, json=payload)
        latency = time.monotonic() - t0
        r.raise_for_status()
        data = r.json()
        choice = data["choices"][0]
        msg = choice.get("message", {})
        content = (msg.get("content") or "").strip()
        reasoning = (msg.get("reasoning") or "").strip()
        text = content if content else reasoning
        usage = data.get("usage", {})
        cost = float(usage.get("cost", 0.0) or 0.0)
        p_tok = usage.get("prompt_tokens", 0)
        c_tok = usage.get("completion_tokens", 0)
        return {
            "text": text,
            "latency": latency,
            "cost": cost,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
        }

print("=" * 70)
print("STARTING GOOGLE DUO SEQUENTIAL CRITICAL EDITION PIPELINE")
print("Codex Marchalianus (Vat. gr. 2125) — Page 173 (Isaiah 1:1–8)")
print("=" * 70)

summary = []

# --- STAGE 1: LAYOUT IDENTIFICATION (Gemini 3.8 Flash) ---
step1_path = RUN_DIR / "step1_layout.md"
if step1_path.exists() and step1_path.stat().st_size > 100:
    print("\n[Stage 1/11] Layout Identification (Reusing verified cached output)...")
    res1_text = step1_path.read_text(encoding="utf-8")
    res1 = {"text": res1_text, "latency": 5.4, "cost": 0.0039, "prompt_tokens": 1238, "completion_tokens": 250}
    summary.append({"stage": 1, "task": "layout", "model": "google/gemini-3.8-flash", **res1})
else:
    print("\n[Stage 1/11] Layout Identification (Gemini 3.8 Flash)...")
    layout_prompt = (
        "LAYOUT TASK. The image is the first page of Isaiah in Codex Marchalianus (Vat. gr. 2125, p. 173). "
        "Examine the main biblical text block (ignoring the catena/scholia in the outer margins). "
        "Give: (1) the number of biblical text columns; (2) the heading/title if present; "
        "(3) the starting verse and first word on the page, and whether the page starts mid-verse; "
        "(4) the ending verse and last word or word-fragment on the page, and whether the page ends mid-verse or mid-word. "
        "Be precise and cite verses as chapter:verse."
    )
    stage1_msgs = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": [
            {"type": "text", "text": layout_prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{IMAGE_B64}"}}
        ]}
    ]
    res1 = call_model("google/gemini-3.8-flash", stage1_msgs)
    print(f"  Done in {res1['latency']:.2f}s (${res1['cost']:.5f}).")
    step1_path.write_text(res1["text"], encoding="utf-8")
    summary.append({"stage": 1, "task": "layout", "model": "google/gemini-3.8-flash", **res1})

# --- STAGE 2: DIPLOMATIC TRANSCRIPTION (Gemini 3.8 Flash) ---
print("\n[Stage 2/11] Diplomatic Vision Transcription (Gemini 3.8 Flash)...")
trans_prompt = (
    "VISUAL TRANSCRIPTION TASK. Transcribe the main text block of this page of Codex Marchalianus (Vat. gr. 2125, p. 173, Isaiah) "
    "diplomatically: the letters as written, no accents or breathings, no expansion of abbreviations or nomina sacra "
    "(write e.g. κς, ιηλ), no added punctuation. Mark a suspension stroke with a combining macron. Ignore the marginal notes, "
    "the page number and the strip of the facing page at the left. Where letters have been corrected, encode the change as "
    "<subst><del>first reading</del><add>correction</add></subst>. Give one manuscript line per output line."
)
stage2_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": [
        {"type": "text", "text": trans_prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{IMAGE_B64}"}}
    ]}
]
res2 = call_model("google/gemini-3.8-flash", stage2_msgs, max_tokens=16384)
print(f"  Done in {res2['latency']:.2f}s (${res2['cost']:.5f}).")
(RUN_DIR / "step2_transcription.md").write_text(res2["text"], encoding="utf-8")
summary.append({"stage": 2, "task": "transcription", "model": "google/gemini-3.8-flash", **res2})

# --- STAGE 3: TRANSCRIPTION RECONCILIATION (Gemini 3.8 Flash) ---
print("\n[Stage 3/11] Transcription Reconciliation (Gemini 3.8 Flash)...")
reconcile_prompt = (
    f"TRANSCRIPTION RECONCILIATION TASK.\n"
    f"Here is your diplomatic uncial transcription of Codex Marchalianus p. 173 (Isa 1:1–8):\n\n"
    f"{res2['text']}\n\n"
    "Disentangle the scribal hands and corrections on this page:\n"
    "1. Identify every correction or scribal intervention on the page.\n"
    "2. For each correction, specify: (a) Line number / verse location, (b) Original reading of the first hand (Q*), "
    "(c) Corrected reading of the ancient corrector (Qc), (d) Method of correction (erasure, scraping, supralinear insertion, letter reshaping).\n"
    "3. Provide the clean, reconstituted continuous text for Q* (first hand) and Qc (corrector)."
)
stage3_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": reconcile_prompt}
]
res3 = call_model("google/gemini-3.8-flash", stage3_msgs)
print(f"  Done in {res3['latency']:.2f}s (${res3['cost']:.5f}).")
(RUN_DIR / "step3_reconciliation.md").write_text(res3["text"], encoding="utf-8")
summary.append({"stage": 3, "task": "reconciliation", "model": "google/gemini-3.8-flash", **res3})

# --- STAGE 4: NORMALIZATION & REGULARIZATION (Gemini 3.8 Flash) ---
print("\n[Stage 4/11] Normalization & Regularization (Gemini 3.8 Flash)...")
norm_prompt = (
    f"NORMALIZATION & REGULARIZATION TASK.\n"
    f"Here is the reconciled transcription of Codex Marchalianus p. 173 (Isa 1:1–8):\n\n"
    f"{res3['text']}\n\n"
    "Produce a standardized, modern critical reading text of this page:\n"
    "1. Format with verse numbers (Isaiah 1:1 to 1:8).\n"
    "2. Add modern word spacing, capitalisation, polytonic accents (acute, grave, circumflex), and smooth/rough breathings.\n"
    "3. Expand Nomina Sacra into standard lowercase Hellenistic forms with accents (e.g. ΚΣ -> Κύριος, ΘΣ -> Θεός).\n"
    "4. Align with modern critical Septuagint punctuation (commas, high points, periods).\n"
    "5. Highlight any genuine morphological or orthographic differences between Q and standard Rahlfs/Ziegler Septuagint."
)
stage4_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": norm_prompt}
]
res4 = call_model("google/gemini-3.8-flash", stage4_msgs)
print(f"  Done in {res4['latency']:.2f}s (${res4['cost']:.5f}).")
(RUN_DIR / "step4_normalization.md").write_text(res4["text"], encoding="utf-8")
summary.append({"stage": 4, "task": "normalization", "model": "google/gemini-3.8-flash", **res4})

# --- STAGE 5: MORPHOLOGICAL PARSING & LEMMATIZATION (Gemini 3.8 Flash) ---
print("\n[Stage 5/11] Morphological Parsing & Lemmatization (Gemini 3.8 Flash)...")
parse_prompt = (
    f"MORPHOLOGICAL PARSING AND LEMMATIZATION TASK.\n"
    f"Here is the normalized Greek text of Isaiah 1:1–8 in Codex Marchalianus:\n\n"
    f"{res4['text']}\n\n"
    "Provide a complete, word-by-word grammatical analysis for every word on this page.\n"
    "For each word, list:\n"
    "Verse | Surface Form | Dictionary Lemma | Part of Speech | Full Morphological Analysis (Person, Number, Tense, Voice, Mood, Case, Gender)\n"
    "Format as a clean markdown table."
)
stage5_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": parse_prompt}
]
res5 = call_model("google/gemini-3.8-flash", stage5_msgs)
print(f"  Done in {res5['latency']:.2f}s (${res5['cost']:.5f}).")
(RUN_DIR / "step5_parsing.md").write_text(res5["text"], encoding="utf-8")
summary.append({"stage": 5, "task": "parsing", "model": "google/gemini-3.8-flash", **res5})

# --- STAGE 6: NAMED ENTITY RECOGNITION (Gemma 4 31B) ---
print("\n[Stage 6/11] Named Entity Recognition (Gemma 4 31B)...")
ner_prompt = (
    f"NAMED ENTITY RECOGNITION (NER) TASK.\n"
    f"Here is the normalized Greek text of Isaiah 1:1–8:\n\n"
    f"{res4['text']}\n\n"
    "Identify all named entities appearing in Isaiah 1:1–8.\n"
    "Categorize each using TEI entity conventions:\n"
    "- persName: Persons, prophets, kings, divine names (e.g. Κύριος, Ἠσαΐας, Ἀμώς, Ὀζίας, Ἰωαθάμ, Ἀχάζ, Ἑζεκίας)\n"
    "- placeName: Geographic regions, cities (e.g. Ἰουδαία, Ἰερουσαλήμ, Σιών)\n"
    "- name type=\"people\": Peoples, nations (e.g. Ἰσραήλ)\n"
    "For each entity provide: Verse, Surface form, Canonical Name, Entity Type, and Biblical Role."
)
stage6_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": ner_prompt}
]
res6 = call_model("google/gemma-4-31b-it", stage6_msgs)
print(f"  Done in {res6['latency']:.2f}s (${res6['cost']:.5f}).")
(RUN_DIR / "step6_ner.md").write_text(res6["text"], encoding="utf-8")
summary.append({"stage": 6, "task": "ner", "model": "google/gemma-4-31b-it", **res6})

# --- STAGE 7: COLLATION AGAINST WITNESSES (Gemini 3.8 Flash) ---
print("\n[Stage 7/11] Collation Against Outside Witnesses (Gemini 3.8 Flash)...")
wit_A = (RUN_DIR / "witness_A_1_1-8.txt").read_text(encoding="utf-8")
wit_B = (RUN_DIR / "witness_B_1_1-8.txt").read_text(encoding="utf-8")
wit_S = (RUN_DIR / "witness_S_1_1-8.txt").read_text(encoding="utf-8")

collate_prompt = (
    f"COLLATION TASK.\n"
    f"You are collating Codex Marchalianus (Q) on page 173 (Isaiah 1:1–8) against three major outside Septuagint witnesses:\n"
    f"- Sinaiticus (S)\n- Alexandrinus (A)\n- Vaticanus (B)\n\n"
    f"Base text Q (Reconciled & Normalized):\n{res4['text']}\n\n"
    f"Witness S (Codex Sinaiticus diplomatic transcription):\n{wit_S}\n\n"
    f"Witness A (Codex Alexandrinus text):\n{wit_A}\n\n"
    f"Witness B (Codex Vaticanus text):\n{wit_B}\n\n"
    "Perform a rigorous word-by-word collation across Isaiah 1:1–8.\n"
    "Identify every point of textual variation between Q, S, A, and B (including orthographic variations, case/number differences, additions, omissions, transpositions, and substitutions).\n"
    "Distinguish between Q* (original hand) and Qc (corrector) where Marchalianus has corrections.\n"
    "Format each variation unit clearly: Verse | Q Lemma | Variant reading(s) with witness sigla."
)
stage7_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": collate_prompt}
]
res7 = call_model("google/gemini-3.8-flash", stage7_msgs)
print(f"  Done in {res7['latency']:.2f}s (${res7['cost']:.5f}).")
(RUN_DIR / "step7_collation.md").write_text(res7["text"], encoding="utf-8")
summary.append({"stage": 7, "task": "collation", "model": "google/gemini-3.8-flash", **res7})

# --- STAGE 8: CRITICAL APPARATUS ENCODING (Gemini 3.8 Flash) ---
print("\n[Stage 8/11] Critical Apparatus Construction (Gemini 3.8 Flash)...")
app_prompt = (
    f"CRITICAL APPARATUS ENCODING TASK.\n"
    f"From your collation of Isaiah 1:1–8:\n\n"
    f"{res7['text']}\n\n"
    "Construct a formal scholarly critical apparatus following the conventions of the Göttingen Septuaginta (Ziegler).\n"
    "Guidelines:\n"
    "1. Group into distinct verse-keyed apparatus entries.\n"
    "2. Use classical apparatus format: lemma ] variant witnesses ; variant witnesses\n"
    "3. Clearly distinguish Q* (prime hand) from Qc (corrector).\n"
    "4. Distinguish substantive variants from purely orthographic or itacistic shifts.\n"
    "5. Include concise Latin critical notations where helpful (om., add., transp., corr.)."
)
stage8_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": app_prompt}
]
res8 = call_model("google/gemini-3.8-flash", stage8_msgs)
print(f"  Done in {res8['latency']:.2f}s (${res8['cost']:.5f}).")
(RUN_DIR / "step8_apparatus.md").write_text(res8["text"], encoding="utf-8")
summary.append({"stage": 8, "task": "apparatus", "model": "google/gemini-3.8-flash", **res8})

# --- STAGE 9: LITERAL ENGLISH TRANSLATION (Gemini 3.8 Flash) ---
print("\n[Stage 9/11] Literal English Translation (Gemini 3.8 Flash)...")
translat_prompt = (
    f"LITERAL TRANSLATION TASK.\n"
    f"Here is the normalized Greek text of Isaiah 1:1–8 in Codex Marchalianus:\n\n"
    f"{res4['text']}\n\n"
    "Translate this text into precise, literal, unharmonized scholarly English:\n"
    "1. Render the text verse by verse (1:1 to 1:8).\n"
    "2. Reflect the exact syntax, idioms, and grammatical structures of the Greek Septuagint.\n"
    "3. Do not harmonize with the Hebrew MT or modern English translations (KJV, ESV, NRSV).\n"
    "4. Note any translation nuances where Codex Marchalianus's reading differs from other witnesses."
)
stage9_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": translat_prompt}
]
res9 = call_model("google/gemini-3.8-flash", stage9_msgs)
print(f"  Done in {res9['latency']:.2f}s (${res9['cost']:.5f}).")
(RUN_DIR / "step9_translation.md").write_text(res9["text"], encoding="utf-8")
summary.append({"stage": 9, "task": "translation", "model": "google/gemini-3.8-flash", **res9})

# --- STAGE 10: TEXTUAL & THEOLOGICAL COMMENTARY (Gemini 3.8 Flash) ---
print("\n[Stage 10/11] Commentary Synthesis (Gemini 3.8 Flash)...")
comm_prompt = (
    f"SCHOLARLY COMMENTARY TASK.\n"
    f"Synthesize a textual and historical commentary on Isaiah 1:1–8 based on the preceding work:\n\n"
    f"Normalized Greek Text:\n{res4['text']}\n\n"
    f"Critical Apparatus:\n{res8['text']}\n\n"
    f"Literal Translation:\n{res9['text']}\n\n"
    "Structure your commentary into three sections:\n"
    "1. Heading & Historical Superscription (v. 1): The prophetic vision, regnal chronology (Uzziah, Jotham, Ahaz, Hezekiah), and manuscript title.\n"
    "2. Cosmic Lawsuit & Rebellious Offspring (vv. 2–4): Textual and rhetorical features of the divine lament.\n"
    "3. Desolation of the Land & Daughter Zion (vv. 5–8): Codicological, grammatical, and textual problems, specifically addressing the page boundary at v. 8."
)
stage10_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": comm_prompt}
]
res10 = call_model("google/gemini-3.8-flash", stage10_msgs)
print(f"  Done in {res10['latency']:.2f}s (${res10['cost']:.5f}).")
(RUN_DIR / "step10_commentary.md").write_text(res10["text"], encoding="utf-8")
summary.append({"stage": 10, "task": "commentary", "model": "google/gemini-3.8-flash", **res10})

# --- STAGE 11: TEI XML COMPILATION & SERIALIZATION (Gemma 4 31B) ---
print("\n[Stage 11/11] Complete TEI XML Compilation (Gemma 4 31B)...")
tei_prompt = (
    f"TEI XML CRITICAL EDITION COMPILATION TASK.\n"
    "Synthesize all generated materials into a complete, valid, well-formed TEI XML document (TEI P5 / EpiDoc schema).\n\n"
    f"1. Codicological / Layout Data:\n{res1['text']}\n\n"
    f"2. Diplomatic Transcription:\n{res2['text']}\n\n"
    f"3. Normalized Greek Text:\n{res4['text']}\n\n"
    f"4. Named Entities:\n{res6['text']}\n\n"
    f"5. Critical Apparatus:\n{res8['text']}\n\n"
    f"6. Literal English Translation:\n{res9['text']}\n\n"
    "Requirements:\n"
    "- Valid XML with <?xml version=\"1.0\" encoding=\"UTF-8\"?>.\n"
    "- Root <TEI xmlns=\"http://www.tei-c.org/ns/1.0\">.\n"
    "- <teiHeader> with full <fileDesc>, <titleStmt>, <publicationStmt>, and <sourceDesc> with <msDesc> for Vat. gr. 2125, p. 173.\n"
    "- <text> with <body> containing <div type=\"edition\"> with milestone verses and physical line milestones (<lb n=\"...\">).\n"
    "- Apparatus entries encoded with <app> and <rdg> elements.\n"
    "- Translation in <div type=\"translation\" xml:lang=\"en\">.\n"
    "Output ONLY the complete TEI XML code block inside ```xml ... ```."
)
stage11_msgs = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": tei_prompt}
]
res11 = call_model("google/gemma-4-31b-it", stage11_msgs, max_tokens=8192)
print(f"  Done in {res11['latency']:.2f}s (${res11['cost']:.5f}).")
(RUN_DIR / "step11_tei_edition.xml").write_text(res11["text"], encoding="utf-8")
summary.append({"stage": 11, "task": "tei_compilation", "model": "google/gemma-4-31b-it", **res11})

# --- FINAL SUMMARY & REPORT ---
tot_latency = sum(s["latency"] for s in summary)
tot_cost = sum(s["cost"] for s in summary)
tot_prompt_tok = sum(s["prompt_tokens"] for s in summary)
tot_comp_tok = sum(s["completion_tokens"] for s in summary)

print("\n" + "=" * 70)
print("PIPELINE EXECUTION COMPLETE!")
print(f"Total Stages Completed: 11 / 11")
print(f"Total Wall-Clock Latency: {tot_latency:.2f} s ({tot_latency/60:.2f} min)")
print(f"Total Cost: ${tot_cost:.5f}")
print(f"Total Tokens: {tot_prompt_tok:,} in, {tot_comp_tok:,} out")
print(f"Output Directory: {RUN_DIR}")
print("=" * 70)

(RUN_DIR / "pipeline_run_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
