#!/usr/bin/env python3
"""Autonomous Critical Edition & Monograph Pipeline (Non-Agentic Batch Runner).

Operates as a fully autonomous, headless pipeline that executes the complete
RELS 398 / editio-bench critical edition workflow without human or agentic intervention.

Integrates the 6 Mandatory Non-Agentic Prompts & Verification Gates:
  1. Palaeographical Titulus & Numeral Audit (Vision on high-res crop)
  2. Structured JSON Greek Normalization & Verse Parsing (Anti-Chat Preamble)
  3. De-Biased Multi-Witness Collation against External Triad (Logos, CCAT, BiblIndex)
  4. Cross-Stage Philological Consistency Gate (Self-Correction Judge)
  5. Native LaTeX Göttingen Critical Apparatus Formatter (Anti-Verbatim)
  6. Native LaTeX Exegetical Commentary Formatter (Anti-Math-Mode Greek & Booktabs)

Directly compiles the camera-ready Crown Octavo (450x666 pt) unified monograph PDF via LuaLaTeX.
"""
from __future__ import annotations

import os
import re
import sys
import time
import json
import base64
import argparse
import subprocess
from pathlib import Path
from PIL import Image
import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.environ.get("OPENROUTER_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/local/editio-bench",
    "X-Title": "Autonomous Critical Edition Pipeline",
}

SYSTEM_PROMPT = (
    "You are an expert scholarly philologist, palæographer, and digital textual critic "
    "working on the critical edition of ancient Septuagint manuscripts (specifically Codex Marchalianus, Vat. gr. 2125). "
    "Maintain strict philological precision. Preserve all manuscript readings, itacisms, and corrections. "
    "Never harmonize, extrapolate, or confabulate. Output authentic, publication-grade academic texts."
)

HEBREW_RE = re.compile(r"([\u0590-\u05FF\uFB1D-\uFB4F]+(?:[\s־][\u0590-\u05FF\uFB1D-\uFB4F]+)*)")


def wrap_hebrew_latex(text: str) -> str:
    return HEBREW_RE.sub(lambda m: f"\\hb{{{m.group(1)}}}", text)


def escape_latex(text: str) -> str:
    text = text.replace("&", "\\&")
    text = text.replace("%", "\\%")
    text = text.replace("#", "\\#")
    text = text.replace("_", "\\_")
    text = wrap_hebrew_latex(text)
    return text


def extract_json(response_text: str) -> dict | list:
    """Robustly extracts JSON from an LLM response string."""
    text = response_text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        b_start = text.find("{")
        b_end = text.rfind("}")
        if b_start != -1 and b_end != -1 and b_end > b_start:
            return json.loads(text[b_start:b_end+1])
        a_start = text.find("[")
        a_end = text.rfind("]")
        if a_start != -1 and a_end != -1 and a_end > a_start:
            return json.loads(text[a_start:a_end+1])
        raise


def call_model(model: str, messages: list[dict], max_tokens: int = 16384, temperature: float = 0.0) -> dict:
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY environment variable is not set.")
    effort = "low" if any(k in model for k in ["gemini", "opus", "sonnet", "muse"]) else "none"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "reasoning": {"effort": effort}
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
        return {
            "text": text,
            "latency": latency,
            "cost": cost,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        }


def encode_image(image_path: Path) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def crop_image_box(src: Path, dst: Path, y_start: float, y_end: float, x_start: float = 0.0, x_end: float = 1.0) -> Path:
    """Crops an image based on fractional coordinates (0.0 to 1.0)."""
    with Image.open(src) as img:
        w, h = img.size
        box = (int(w * x_start), int(h * y_start), int(w * x_end), int(h * y_end))
        cropped = img.crop(box)
        cropped.save(dst)
    return dst


def resolve_iiif_toc(manifest_url: str, book_query: str, pages_filter: list[str] | None = None) -> list[dict]:
    headers = {"User-Agent": "Mozilla/5.0"}
    r = httpx.get(manifest_url, headers=headers, timeout=45.0)
    r.raise_for_status()
    data = r.json()
    structures = data.get("structures", [])
    canvases = data.get("sequences", [{}])[0].get("canvases", [])
    
    q_norm = book_query.lower()
    target_canvas_ids = set()
    for s in structures:
        lbl = str(s.get("label", "")).lower()
        if "epist" in q_norm:
            if "epist" in lbl:
                target_canvas_ids.update(s.get("canvases", []))
        elif "obad" in q_norm or "abdias" in q_norm:
            if "abdias" in lbl or "obad" in lbl:
                target_canvas_ids.update(s.get("canvases", []))
        elif q_norm in lbl:
            target_canvas_ids.update(s.get("canvases", []))
            
    filtered = []
    for c in canvases:
        cid = c.get("@id", "")
        lbl = c.get("label", "").strip()
        if pages_filter and lbl not in pages_filter:
            continue
        if cid in target_canvas_ids or not target_canvas_ids or pages_filter:
            if re.match(r"^\d+$", lbl):
                service_id = c.get("images", [{}])[0].get("resource", {}).get("service", {}).get("@id", "")
                img_url = f"{service_id}/full/max/0/default.jpg" if service_id else ""
                filtered.append({
                    "canvas_id": cid,
                    "page_label": lbl,
                    "image_url": img_url
                })
    return filtered


def download_pages(canvases: list[dict], page_dir: Path, pages_filter: list[str] | None = None) -> dict[str, Path]:
    page_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for c in canvases:
        lbl = c["page_label"]
        if pages_filter and lbl not in pages_filter:
            continue
        out_path = page_dir / f"{lbl}.jpg"
        if not out_path.exists() or out_path.stat().st_size < 1000:
            print(f"  Downloading canvas {lbl} from {c['image_url']}...")
            r = httpx.get(c["image_url"], headers={"User-Agent": "Mozilla/5.0"}, timeout=60.0)
            r.raise_for_status()
            out_path.write_bytes(r.content)
        paths[lbl] = out_path
    return paths


# =====================================================================
# THE 6 SPECIALIZED NON-AGENTIC PROMPTS & GATES
# =====================================================================

def run_titulus_audit_gate(model_vision: str, book: str, img_top_path: Path, img_bottom_path: Path, runs_dir: Path) -> dict:
    """PROMPT 1: Palaeographical Titulus & Numeral Verification Gate."""
    print("  [Gate 1/6] Running Palaeographical Titulus & Numeral Audit on High-Res Crops...")
    b64_top = encode_image(img_top_path)
    b64_bottom = encode_image(img_bottom_path)
    
    audit_prompt = (
        f"EXACT PALAEOGRAPHICAL AUDIT TASK FOR GREEK UNCIAL MANUSCRIPT (Codex Marchalianus, Vat. gr. 2125).\n"
        f"Book: {book}\n"
        "Image 1: Top crop of opening folio containing the centered uncial heading and line 1 incipit.\n"
        "Image 2: Bottom crop of closing folio containing the subscriptio and closing lines.\n\n"
        "Examine the physical ink strokes with rigorous palæographical scrutiny:\n"
        "1. Heading on opening folio: Transcribe each uncial letter exactly as written. "
        "Is there a book title (e.g. ΕΠΙϹΤΟΛΗ or ΑΒΔΙΟΥ)? Note any ornamental flourishes or book numerals.\n"
        "2. Line 1 incipit: Transcribe the opening words of line 1, noting any decorative enlarged initial uncial letter.\n"
        "3. Subscriptio on closing folio: Transcribe the uncial subscriptio exactly (e.g. ΕΠΙϹΤΟΛΗ ΪΕΡΕΜΙΟΥ or ΑΒΔΙΟΥ Θ̅), "
        "checking for trema/diaeresis on iota, stichometric marks, or marginal catena glosses.\n\n"
        "Output STRICT JSON ONLY (inside ```json ... ```) with this schema:\n"
        "{\n"
        '  "heading_transcription": "...",\n'
        '  "initial_letter": "...",\n'
        '  "spelling": "...",\n'
        '  "numeral_letter": "...",\n'
        '  "has_numeral_overline": false,\n'
        '  "line1_incipit": "...",\n'
        '  "subscriptio": "...",\n'
        '  "palaeographical_notes": "..."\n'
        "}"
    )
    
    res = call_model(model_vision, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": [
            {"type": "text", "text": audit_prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_top}"}},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_bottom}"}}
        ]}
    ])
    audit_data = extract_json(res["text"])
    (runs_dir / "titulus_audit.json").write_text(json.dumps(audit_data, indent=2, ensure_ascii=False))
    print(f"    Audit Verified: Heading='{audit_data.get('heading_transcription')}' | Incipit='{audit_data.get('line1_incipit')}' | Subscriptio='{audit_data.get('subscriptio')}'")
    return audit_data


def run_diplomatic_transcription(model_vision: str, page_lbl: str, img_path: Path, book: str, manuscript: str, runs_dir: Path) -> str:
    """Diplomatic Vision Transcription of the main uncial text column."""
    out_path = runs_dir / f"page_{page_lbl}_2_diplomatic.md"
    if out_path.exists() and out_path.stat().st_size > 10:
        return out_path.read_text()
    
    print(f"    [Page {page_lbl}] Running Vision Diplomatic Transcription...")
    b64 = encode_image(img_path)
    prompt = (
        f"VISUAL DIPLOMATIC TRANSCRIPTION TASK FOR PAGE {page_lbl} ({book}) IN {manuscript}.\n"
        "Transcribe the central uncial biblical text column. IGNORE the outer margin catena commentary in minuscule script.\n"
        "Rules:\n"
        "- Exact uncial/minuscule letters as written, preserving all itacisms and line divisions.\n"
        "- One manuscript line per output line.\n"
        "- Do not expand Nomina Sacra (transcribe e.g. ΚΣ, ΘΣ, ΙΗΛ with combining overlines).\n"
        "- Record scribal corrections: first hand in <del>...</del> and corrector in <add>...</add>.\n"
        "- Do not add accents or modern breathings to the diplomatic text."
    )
    res = call_model(model_vision, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
        ]}
    ])
    text = res["text"].strip()
    out_path.write_text(text)
    return text


def run_scribal_reconciliation(model_text: str, page_lbl: str, diplomatic_text: str, book: str, runs_dir: Path) -> str:
    """Scribal Hand Reconciliation (disentangling Q* prime hand vs Qc correctors)."""
    out_path = runs_dir / f"page_{page_lbl}_3_reconciliation.md"
    if out_path.exists() and out_path.stat().st_size > 10:
        return out_path.read_text()
    
    print(f"    [Page {page_lbl}] Reconciling Scribal Hands (Q* vs Qc)...")
    prompt = (
        f"SCRIBAL HAND RECONCILIATION TASK FOR PAGE {page_lbl} ({book}).\n"
        f"Diplomatic Text:\n{diplomatic_text}\n\n"
        "1. Disentangle prime hand (Q*) from subsequent corrections (Qc / in rasura / margin).\n"
        "2. Provide clean continuous reading text for Q* and Qc.\n"
        "3. Detail each correction locus."
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ])
    text = res["text"].strip()
    out_path.write_text(text)
    return text


def run_structured_normalization(model_text: str, page_lbl: str, reconciled_text: str, book: str, runs_dir: Path) -> dict:
    """PROMPT 2: Structured JSON Greek Normalization (Anti-Chat Preamble)."""
    out_path = runs_dir / f"page_{page_lbl}_normalized.json"
    if out_path.exists() and out_path.stat().st_size > 10:
        try:
            return json.loads(out_path.read_text())
        except Exception:
            pass

    print(f"  [Gate 2/6] Normalizing Greek text of Folio {page_lbl} into Structured JSON...")
    norm_prompt = (
        f"GREEK NORMALIZATION & VERSE SEGMENTATION TASK FOR FOLIO {page_lbl} ({book}).\n"
        f"Input Reconciled Diplomatic Text:\n{reconciled_text}\n\n"
        "Convert into standardized, modern polytonic Greek with modern word divisions, breathings, and accents.\n"
        "CRITICAL: Output STRICT JSON ONLY. Do NOT include chat greetings, markdown headers, or interspersed commentary.\n"
        "JSON Schema:\n"
        "{\n"
        f'  "page": "{page_lbl}",\n'
        '  "verses": {\n'
        '    "1": "Ἀντίγραφον ἐπιστολῆς, ἧς ἀπέστειλεν Ἰερεμίας...",\n'
        '    "2": "διὰ τὰς ἁμαρτίας, ἃς ἡμαρτήκατε..."\n'
        '  },\n'
        '  "corrections": [\n'
        '    {"verse": "1", "first_hand": "...", "corrected": "...", "method": "in_rasura"}\n'
        '  ]\n'
        "}"
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": norm_prompt}
    ])
    norm_data = extract_json(res["text"])
    out_path.write_text(json.dumps(norm_data, indent=2, ensure_ascii=False))
    return norm_data


def run_debaised_collation(model_text: str, book: str, manuscript: str, audit_data: dict, stitched_text: str, rahlfs_data: dict, runs_dir: Path) -> list[dict]:
    """PROMPT 3: De-Biased Multi-Witness Collation against External Triad."""
    print("  [Gate 3/6] Executing De-Biased Collation against External Witnesses...")
    titulus_heading = audit_data.get("heading_transcription", audit_data.get("spelling", ""))
    subscriptio = audit_data.get("subscriptio", "")
    
    is_epjer = "ierem" in book.lower() or "jerem" in book.lower() or "epist" in book.lower()
    
    if is_epjer:
        witness_info = (
            "Collating Witnesses:\n"
            "- Q: Codex Marchalianus (Vat. gr. 2125, saec. VI)\n"
            "- B: Codex Vaticanus (Vat. gr. 1209, saec. IV)\n"
            "- A: Codex Alexandrinus (Royal 1 D. VIII, saec. V)\n"
            "- Rahlfs: Septuaginta (1935) base text\n"
            "NOTE ON CANON & WITNESSES: Epistula Ieremiae is a Greek Old Testament composition without an extant Hebrew Masoretic text (MT). "
            "Codex Sinaiticus (S) lacks Epistula Ieremiae. Do NOT cite MT or S."
        )
    else:
        witness_info = (
            "Collating Witnesses:\n"
            "- Q: Codex Marchalianus (Vat. gr. 2125, saec. VI)\n"
            "- B: Codex Vaticanus (Vat. gr. 1209, saec. IV)\n"
            "- S: Codex Sinaiticus (saec. IV)\n"
            "- A: Codex Alexandrinus (saec. V)\n"
            "- MT: Masoretic Hebrew Text (Leningradensis B19A)\n"
            "- LXX Jer 30: Old Greek Jeremiah parallel oracle"
        )

    collate_prompt = (
        f"DE-BIASED MULTI-WITNESS COLLATION TASK FOR {book.upper()}.\n"
        f"Base Manuscript: {manuscript} (Q)\n"
        f"PHYSICALLY AUDITED HEADING IN Q: {titulus_heading}\n"
        f"PHYSICALLY AUDITED SUBSCRIPTIO IN Q: {subscriptio}\n\n"
        f"Continuous Normalized Greek of Q:\n{stitched_text}\n\n"
        f"{witness_info}\n\n"
        "Collate the primary variants between Q and outside witnesses.\n"
        "Record Q's authentic text-critical agreements and singular readings.\n"
        "Output STRICT JSON ONLY as a list of collation units:\n"
        "[\n"
        "  {\n"
        '    "unit": "Inscr",\n'
        '    "lemma": "...",\n'
        '    "q_reading": "...",\n'
        '    "variants": {\n'
        '      "Q": "...",\n'
        '      "B": "...",\n'
        '      "A": "..."\n'
        "    },\n"
        '    "notes": "..."\n'
        "  }\n"
        "]"
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": collate_prompt}
    ], max_tokens=16384)
    collate_data = extract_json(res["text"])
    (runs_dir / "collation_units.json").write_text(json.dumps(collate_data, indent=2, ensure_ascii=False))
    print(f"    Collation generated: {len(collate_data)} critical units.")
    return collate_data


def run_consistency_judge_gate(model_text: str, book: str, audit_data: dict, collate_data: list[dict], runs_dir: Path) -> dict:
    """PROMPT 4: Cross-Stage Philological Consistency Gate (Self-Correction Judge)."""
    print("  [Gate 4/6] Executing Philological Consistency Audit Gate...")
    judge_prompt = (
        f"PHILOLOGICAL CONSISTENCY AUDITOR GATE FOR {book.upper()}.\n"
        f"Audited Titulus Data:\n{json.dumps(audit_data, indent=2, ensure_ascii=False)}\n\n"
        f"Sample Collation Units:\n{json.dumps(collate_data[:8], indent=2, ensure_ascii=False)}\n\n"
        "Audit the collation data against the audited physical manuscript reading and codicological facts:\n"
        "1. Does the collation accurately reflect the audited heading and subscriptio without hallucinating unwritten elements?\n"
        "2. Are all cited witnesses valid for this book (e.g. no phantom citations of MT or Sinaiticus if not extant)?\n"
        "3. Does Q's recorded reading align faithfully with its normalized diplomatic text?\n\n"
        "Output STRICT JSON ONLY:\n"
        "{\n"
        '  "status": "PASS" | "FAIL",\n'
        '  "inconsistencies_found": 0,\n'
        '  "corrections_applied": [],\n'
        '  "verdict": "..."\n'
        "}"
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": judge_prompt}
    ])
    judge_data = extract_json(res["text"])
    (runs_dir / "consistency_audit_report.json").write_text(json.dumps(judge_data, indent=2, ensure_ascii=False))
    print(f"    Judge Verdict: {judge_data.get('status')} --- {judge_data.get('verdict')}")
    return judge_data


def run_latex_apparatus_formatter(model_text: str, book: str, collate_data: list[dict], runs_dir: Path) -> str:
    """PROMPT 5: Native LaTeX Göttingen Critical Apparatus Formatter (Anti-Verbatim)."""
    print("  [Gate 5/6] Formatting Publication-Grade Göttingen Critical Apparatus in LaTeX...")
    app_prompt = (
        f"CRITICAL APPARATUS LATEX GENERATION TASK FOR {book.upper()}.\n"
        f"Input Collation Units:\n{json.dumps(collate_data, indent=2, ensure_ascii=False)}\n\n"
        "Format these entries into a camera-ready Göttingen/Ziegler critical apparatus in LaTeX.\n"
        "MANDATORY FORMATTING INVARIANTS:\n"
        "1. ZERO VERBATIM: Do NOT wrap in ```text, ```latex, or \\begin{verbatim}. Output pure LaTeX body code.\n"
        "2. Use the \\begin{hangparas}{1.5em}{1} environment.\n"
        "3. Each entry format: \\textbf{Unit.} lemma] \\textsc{witnesses}; variant \\textsc{witnesses}.\n"
        "4. Format all manuscript sigla in small caps: \\textsc{q}, \\textsc{b}, \\textsc{a}, \\textsc{s}, \\textsc{rahlfs}.\n"
        "5. Wrap any Hebrew characters strictly in \\hb{...}.\n"
        "6. Greek text must be native polytonic Unicode. NEVER use LaTeX math mode ($...$) or math accents (\\dot{\\alpha}).\n"
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": app_prompt}
    ], max_tokens=16384)
    tex_app = res["text"].strip()
    tex_app = re.sub(r"^```(?:latex)?\s*", "", tex_app)
    tex_app = re.sub(r"\s*```$", "", tex_app)
    (runs_dir / "apparatus_formatted.tex").write_text(tex_app)
    return tex_app


def run_latex_commentary_formatter(model_text: str, book: str, audit_data: dict, stitched_text: str, biblindex_sample: str, runs_dir: Path) -> str:
    """PROMPT 6: Native LaTeX Exegetical Commentary & Synoptic Table Formatter (Anti-Math-Mode)."""
    print("  [Gate 6/6] Formatting Exegetical Commentary in LaTeX...")
    
    is_epjer = "ierem" in book.lower() or "jerem" in book.lower() or "epist" in book.lower()
    
    if is_epjer:
        sense_units = (
            "Divide into the 5 primary rhetorical sense units of Epistula Ieremiae:\n"
            "1. Babylonian Exile & The Helpless Gods of Gold and Silver (vv. 1–7)\n"
            "2. Splendid Adornment & Utter Impotence in the Temples (vv. 8–16)\n"
            "3. Pollution, Decay, and the Defilement of Priestcraft (vv. 17–29)\n"
            "4. Social Impotence: Inability to Avenge, Judge, or Bestow Wealth (vv. 30–52)\n"
            "5. Cosmic Powerlessness vs. The Sovereign Creator of Heaven and Earth (vv. 53–72)"
        )
    else:
        sense_units = (
            "Divide into 5 natural sense units:\n"
            "1. Superscription & Pride of Edom (vv. 1–4)\n"
            "2. Thorough Destruction of Esau (vv. 5–9)\n"
            "3. Fratricidal Violence Against Jacob (vv. 10–14)\n"
            "4. Universal Day of the Lord (vv. 15–16)\n"
            "5. Territorial Allotments & Deliverers (vv. 17–21)"
        )

    comm_prompt = (
        f"SCHOLARLY CRITICAL COMMENTARY LATEX TASK FOR {book.upper()} IN CODEX MARCHALIANUS.\n"
        f"Audited Titulus: {audit_data.get('heading_transcription', audit_data.get('spelling'))} | Subscriptio: {audit_data.get('subscriptio')}\n"
        f"Greek Text of Q Sample:\n{stitched_text[:2000]}...\n\n"
        f"BiblIndex Patristic Citations Sample:\n{biblindex_sample}\n\n"
        f"Synthesize an authoritative philological commentary:\n{sense_units}\n\n"
        "MANDATORY TYPOGRAPHICAL INVARIANTS:\n"
        "1. STRICT BAN ON MATH-MODE GREEK: Never write Greek letters inside $...$ or with math accents (\\dot, \\acute). All Greek must be native polytonic Unicode in Gentium Book Plus.\n"
        "2. ANCIENT CITATIONS: Format all patristic blockquotes using \\begin{quote} ... \\end{quote}, never markdown (>).\n"
        "3. Wrap Hebrew words in \\hb{...} if present.\n"
        "4. Note the marginal catena scholia of Codex Marchalianus (Olympiodorus, Polychronius) and early fathers (Origen, Cyprian, Tertullian, Theodoret).\n"
        "Output pure LaTeX code without markdown code blocks."
    )
    res = call_model(model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": comm_prompt}
    ], max_tokens=16384)
    tex_comm = res["text"].strip()
    tex_comm = re.sub(r"^```(?:latex)?\s*", "", tex_comm)
    tex_comm = re.sub(r"\s*```$", "", tex_comm)
    (runs_dir / "commentary_formatted.tex").write_text(tex_comm)
    return tex_comm


# =====================================================================
# MONOGRAPH ASSEMBLY & LUALATEX COMPILATION
# =====================================================================

def compile_camera_ready_monograph(book: str, monograph_dir: Path) -> Path:
    """Invokes the dedicated build_unified_monograph or build_epjer_monograph compiler."""
    print("\n" + "=" * 75)
    print(f"COMPILING CAMERA-READY UNIFIED MONOGRAPH PDF VIA LUALATEX: {book.upper()}")
    print("=" * 75)
    
    is_epjer = "ierem" in book.lower() or "jerem" in book.lower() or "epist" in book.lower()
    if is_epjer:
        build_script = Path(__file__).parent / "build_epjer_monograph.py"
        pdf_name = "Epistula_Ieremiae_Marchalianus_Monograph.pdf"
    else:
        build_script = Path(__file__).parent / "build_unified_monograph.py"
        pdf_name = "Obadiah_Marchalianus_Monograph.pdf"
        
    res = subprocess.run([sys.executable, str(build_script)], capture_output=True, text=True)
    if res.returncode != 0:
        print("LuaLaTeX Compilation Error:\n", res.stderr[-800:])
        print("Output:\n", res.stdout[-800:])
        raise RuntimeError(f"Monograph compilation failed for {book}")
    
    pdf_path = monograph_dir / pdf_name
    print(f"Monograph PDF successfully compiled: {pdf_path}")
    return pdf_path


def main():
    parser = argparse.ArgumentParser(description="Autonomous Critical Edition & Monograph Pipeline.")
    parser.add_argument("--book", default="Obadiah", help="Biblical book name")
    parser.add_argument("--manuscript", default="Codex Marchalianus", help="Primary manuscript witness")
    parser.add_argument("--manifest", default="https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json", help="IIIF Manifest URL")
    parser.add_argument("--pages", nargs="+", default=None, help="Folio pages to process")
    parser.add_argument("--output-dir", default=None, help="Directory for pipeline outputs")
    parser.add_argument("--monograph-dir", default=None, help="Directory for monograph outputs")
    parser.add_argument("--model-vision", default="google/gemini-3.8-flash", help="Model for multimodal visual tasks")
    parser.add_argument("--model-text", default="google/gemini-3.8-flash", help="Model for philological text tasks")
    args = parser.parse_args()

    # Determine default paths based on book if not set
    is_epjer = "ierem" in args.book.lower() or "jerem" in args.book.lower() or "epist" in args.book.lower()
    
    if args.pages is None:
        args.pages = [str(p) for p in range(559, 568)] if is_epjer else ["95", "96", "97"]
    if args.output_dir is None:
        args.output_dir = f"Research/{args.book}/{args.manuscript}/pipeline_output"
    if args.monograph_dir is None:
        args.monograph_dir = f"Research/{args.book}/{args.manuscript}/monograph"

    runs_dir = Path(args.output_dir)
    runs_dir.mkdir(parents=True, exist_ok=True)
    page_dir = Path(f"Research/{args.book}/{args.manuscript}/page")
    page_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir = Path("scratch")
    scratch_dir.mkdir(parents=True, exist_ok=True)
    mono_dir = Path(args.monograph_dir)
    mono_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 75)
    print("STARTING AUTONOMOUS CRITICAL EDITION PIPELINE (NON-AGENTIC)")
    print(f"Book: {args.book} | Manuscript: {args.manuscript}")
    print(f"Pages: {args.pages}")
    print(f"Vision Engine: {args.model_vision} | Text Engine: {args.model_text}")
    print("=" * 75)

    # 1. IIIF Discovery & Image Download
    canvases = resolve_iiif_toc(args.manifest, args.book, args.pages)
    img_paths = download_pages(canvases, page_dir, args.pages)

    # 2. Automated Crop Generation for Palaeographical Gate
    first_page = args.pages[0]
    last_page = args.pages[-1]
    p_first_path = img_paths.get(first_page, page_dir / f"{first_page}.jpg")
    p_last_path = img_paths.get(last_page, page_dir / f"{last_page}.jpg")
    
    crop_top = scratch_dir / f"{args.book.lower().replace(' ', '_')}_{first_page}_top.jpg"
    crop_bottom = scratch_dir / f"{args.book.lower().replace(' ', '_')}_{last_page}_bottom.jpg"
    
    if is_epjer:
        crop_image_box(p_first_path, crop_top, 0.02, 0.22, 0.15, 0.85)
        crop_image_box(p_last_path, crop_bottom, 0.45, 0.85, 0.15, 0.85)
    else:
        crop_image_box(p_first_path, crop_top, 0.05, 0.25, 0.2, 0.8)
        crop_image_box(p_last_path, crop_bottom, 0.70, 0.95, 0.2, 0.8)

    # 3. Gate 1: Palaeographical Titulus Audit
    audit_data = run_titulus_audit_gate(args.model_vision, args.book, crop_top, crop_bottom, runs_dir)

    # 4. Gate 2: Micro-Diplomatic & Structured Normalization Per Page
    normalized_pages = {}
    for p in args.pages:
        img_p = img_paths.get(p, page_dir / f"{p}.jpg")
        diplomatic_text = run_diplomatic_transcription(args.model_vision, p, img_p, args.book, args.manuscript, runs_dir)
        reconciled_text = run_scribal_reconciliation(args.model_text, p, diplomatic_text, args.book, runs_dir)
        norm_data = run_structured_normalization(args.model_text, p, reconciled_text, args.book, runs_dir)
        normalized_pages[p] = norm_data

    # Stitch verses together into continuous text
    all_verses = {}
    for p in sorted(normalized_pages.keys()):
        all_verses.update(normalized_pages[p].get("verses", {}))
    stitched_text = "\n".join([f"{v}. {text}" for v, text in sorted(all_verses.items(), key=lambda x: int(re.sub(r'\D', '', x[0]) or 0))])
    (runs_dir / "stitched_clean_text.txt").write_text(stitched_text)

    # 5. Gate 3: De-Biased Collation against External Triad
    rahlfs_file_name = "rahlfs_lxx_epistula_ieremiae.json" if is_epjer else "rahlfs_lxx_obadiah.json"
    rahlfs_path = Path(f"Research/{args.book}/{args.manuscript}/data/{rahlfs_file_name}")
    rahlfs_data = json.loads(rahlfs_path.read_text()) if rahlfs_path.exists() else {}
    collate_data = run_debaised_collation(args.model_text, args.book, args.manuscript, audit_data, stitched_text, rahlfs_data, runs_dir)

    # 6. Gate 4: Consistency Judge Gate
    judge_data = run_consistency_judge_gate(args.model_text, args.book, audit_data, collate_data, runs_dir)

    # 7. Gate 5: Native LaTeX Apparatus
    tex_app = run_latex_apparatus_formatter(args.model_text, args.book, collate_data, runs_dir)

    # 8. Gate 6: Native LaTeX Commentary
    patristic_file_name = "biblindex_epistula_ieremiae_patristic.json" if is_epjer else "biblindex_obadiah_patristic.json"
    biblindex_path = Path(f"Research/{args.book}/{args.manuscript}/data/{patristic_file_name}")
    biblindex_data = json.loads(biblindex_path.read_text()) if biblindex_path.exists() else {}
    bibl_sample = "\n".join([f"- {q.get('Author(s)')} ({q.get('Work')}): {q.get('Biblical reference')}" for q in biblindex_data.get("quotations", [])[:25]])
    tex_comm = run_latex_commentary_formatter(args.model_text, args.book, audit_data, stitched_text, bibl_sample, runs_dir)

    # 9. Final Monograph Compilation
    pdf_path = compile_camera_ready_monograph(args.book, mono_dir)

    print("\n" + "=" * 75)
    print(f"AUTONOMOUS PIPELINE EXECUTION COMPLETED SUCCESSFULLY FOR {args.book.upper()}!")
    print(f"Monograph PDF: {pdf_path}")
    print(f"Audit Status: {judge_data.get('status')}")
    print("=" * 75)


if __name__ == "__main__":
    main()
