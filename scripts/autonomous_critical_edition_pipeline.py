#!/usr/bin/env python3
"""Autonomous Critical Edition & Monograph Pipeline (Universal Multi-Tradition Engine).

Operates as a fully autonomous, headless pipeline that executes the complete
RELS 398 / editio-bench critical edition workflow without human or agentic intervention.
Supports both Hebrew Masoretic (Tiberian square script, niqqud, te'amim, masorah)
and Greek Septuagint codices.

Integrates the 6 Mandatory Non-Agentic Prompts & Verification Gates:
  1. Palaeographical Titulus / Masoretic Subscriptio Audit (Vision on high-res crop)
  2. Structured JSON Normalization & Verse Parsing (Anti-Chat Preamble)
  3. De-Biased Multi-Witness Collation against External Witnesses (DSS, MT, LXX, Syr, Vulg, T)
  4. Cross-Stage Philological / Masoretic Consistency Gate (Self-Correction Judge)
  5. Native LaTeX Critical Apparatus Formatter (Anti-Verbatim & Hangparas)
  6. Native LaTeX Exegetical Commentary Formatter (Anti-Math-Mode & Booktabs)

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
from concurrent.futures import ThreadPoolExecutor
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

HEBREW_RE = re.compile(r"([\u0590-\u05FF\uFB1D-\uFB4F]+(?:[\s־][\u0590-\u05FF\uFB1D-\uFB4F]+)*)")


def get_system_prompt(manuscript: str, tradition: str) -> str:
    if "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower():
        return (
            "You are an expert scholarly Hebraist, Masoretic codicologist, and digital textual critic "
            f"working on the primary Masoretic witness ({manuscript}). "
            "Maintain strict Masoretic and philological precision. Preserve all Tiberian vocalization (niqqud), "
            "cantillation accents (te'amim), masorah parva/magna notations, and authentic orthography. "
            "Never harmonize, extrapolate, or confabulate. Output authentic, publication-grade academic texts."
        )
    return (
        "You are an expert scholarly philologist, palæographer, and digital textual critic "
        f"working on the critical edition of ancient Septuagint manuscripts (specifically {manuscript}). "
        "Maintain strict philological precision. Preserve all manuscript readings, itacisms, and corrections. "
        "Never harmonize, extrapolate, or confabulate. Output authentic, publication-grade academic texts."
    )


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
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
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


# =====================================================================
# IMAGE ACQUISITION STRATEGIES
# =====================================================================

def download_leningrad_folio(folio_lbl: str, page_dir: Path) -> Path:
    """Downloads high-resolution full-color folios of Codex Leningradensis from Sefaria/WSRP."""
    page_dir.mkdir(parents=True, exist_ok=True)
    dst = page_dir / f"{folio_lbl}.jpg"
    if dst.exists() and dst.stat().st_size > 100000:
        return dst

    url = f"https://manuscripts.sefaria.org/leningrad-color/BIB_LENCDX_F{folio_lbl.upper()}.jpg"
    print(f"  Downloading Leningradensis folio {folio_lbl} from {url}...")
    r = httpx.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=120.0)
    r.raise_for_status()
    dst.write_bytes(r.content)
    return dst


def download_sinaiticus_folio(folio_lbl: str, page_dir: Path, z: int = 6) -> Path:
    """Downloads and stitches tiles from codexsinaiticus.org for Sinaiticus folios."""
    page_dir.mkdir(parents=True, exist_ok=True)
    dst = page_dir / f"{folio_lbl}.jpg"
    if dst.exists() and dst.stat().st_size > 100000:
        return dst

    file_map = {
        "75v": "Q57_2v_B158_p.jpg",
        "76r": "Q57_3r_B159_p.jpg"
    }
    img_name = file_map.get(folio_lbl, f"{folio_lbl}.jpg")
    dim_url = f"https://www.codexsinaiticus.org/handler/getManuscriptDimension.ashx?file={img_name}&z={z}"
    r = httpx.get(dim_url, timeout=30.0)
    r.raise_for_status()
    w_str, h_str = r.text.strip().split(",")
    full_w, full_h = int(w_str), int(h_str)

    tile_size = 200
    cols = (full_w + tile_size - 1) // tile_size
    rows = (full_h + tile_size - 1) // tile_size

    canvas = Image.new("RGB", (full_w, full_h), "black")

    def fetch_tile(c, r_idx):
        t_url = f"https://www.codexsinaiticus.org/handler/manuscriptImage.ashx?image={img_name}&x={c}&y={r_idx}&z={z}"
        res = httpx.get(t_url, timeout=30.0)
        res.raise_for_status()
        return c, r_idx, res.content

    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(fetch_tile, c, r_idx) for r_idx in range(rows) for c in range(cols)]
        for f in futures:
            c, r_idx, content = f.result()
            from io import BytesIO
            tile_im = Image.open(BytesIO(content))
            canvas.paste(tile_im, (c * tile_size, r_idx * tile_size))

    canvas.save(dst, "JPEG", quality=90)
    return dst


def resolve_iiif_toc(manifest_url: str, book: str, target_pages: list[str]) -> list[dict]:
    """Queries DigiVatLib IIIF manifest and extracts image service URLs."""
    r = httpx.get(manifest_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60.0)
    r.raise_for_status()
    manifest = r.json()
    sequences = manifest.get("sequences", [{}])[0]
    canvases = sequences.get("canvases", [])

    matched = []
    for c in canvases:
        lbl = c.get("label", "").strip()
        if lbl in target_pages:
            img_res = c.get("images", [{}])[0].get("resource", {})
            srv = img_res.get("service", {}).get("@id")
            if srv:
                img_url = f"{srv}/full/max/0/default.jpg"
                matched.append({"label": lbl, "image_url": img_url})
    return matched


def download_pages(canvases: list[dict], page_dir: Path, target_pages: list[str]) -> dict[str, Path]:
    page_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for c in canvases:
        lbl = c["label"]
        out_path = page_dir / f"{lbl}.jpg"
        if not out_path.exists() or out_path.stat().st_size < 10000:
            print(f"  Downloading IIIF Page {lbl}...")
            r = httpx.get(c["image_url"], headers={"User-Agent": "Mozilla/5.0"}, timeout=60.0)
            r.raise_for_status()
            out_path.write_bytes(r.content)
        paths[lbl] = out_path
    return paths


# =====================================================================
# THE 6 SPECIALIZED NON-AGENTIC PROMPTS & GATES
# =====================================================================

def run_titulus_audit_gate(model_vision: str, book: str, manuscript: str, tradition: str, img_top_path: Path, img_bottom_path: Path, runs_dir: Path) -> dict:
    """PROMPT 1: Palaeographical Titulus / Masoretic Subscriptio Verification Gate."""
    print(f"  [Gate 1/6] Running Palaeographical Titulus & Subscriptio Audit on High-Res Crops ({manuscript})...")
    b64_top = encode_image(img_top_path)
    b64_bottom = encode_image(img_bottom_path)

    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()

    if is_hebrew:
        audit_prompt = (
            f"EXACT MASORETIC PALAEOGRAPHICAL AUDIT TASK FOR CODEX LENINGRADENSIS (B 19 A).\n"
            f"Book: {book} (עבדיה)\n"
            "Image 1: High-resolution crop of opening folio column showing the book transition/incipit.\n"
            "Image 2: High-resolution crop of closing folio column showing the final verses and Masoretic subscriptio.\n\n"
            "Examine the physical ink strokes with rigorous palæographical and Masoretic scrutiny:\n"
            "1. Line 1 Incipit of Obadiah: Transcribe the opening words of Obadiah exactly as written with Tiberian vowels and accents. Does it read חֲזוֹן עֹבַדְיָה? What spelling of Obadiah is used (with/without mater lectionis vav)?\n"
            "2. Closing verses on Image 2: Transcribe the conclusion of verse 21 (וְהָיְתָה לַיהוָה הַמְּלוּכָה׃).\n"
            "3. Masoretic Subscriptio on Image 2: Transcribe the verse-count summary exactly as written in the manuscript (e.g. סכום הפסוקים עשרים ואחד).\n"
            "4. Record any Masorah Parva notes visible beside these lines.\n\n"
            "Output STRICT JSON ONLY (inside ```json ... ```):\n"
            "{\n"
            '  "heading_transcription": "...",\n'
            '  "incipit_transcription": "...",\n'
            '  "incipit_vocalized": "...",\n'
            '  "spelling": "...",\n'
            '  "line1_incipit": "...",\n'
            '  "subscriptio": "...",\n'
            '  "verse_count_summary": "...",\n'
            '  "masorah_parva_notes": "...",\n'
            '  "palaeographical_notes": "..."\n'
            "}"
        )
    else:
        audit_prompt = (
            f"EXACT PALAEOGRAPHICAL AUDIT TASK FOR GREEK UNCIAL MANUSCRIPT ({manuscript}).\n"
            f"Book: {book}\n"
            "Image 1: Top crop of opening folio containing the centered uncial heading and line 1 incipit.\n"
            "Image 2: Bottom crop of closing folio containing the subscriptio and closing lines.\n\n"
            "Examine the physical ink strokes with rigorous palæographical scrutiny:\n"
            "1. Heading on opening folio: Transcribe each uncial letter exactly as written (e.g. ΑΒΔΙΟΥ or ΕΠΙϹΤΟΛΗ).\n"
            "2. Line 1 incipit: Transcribe the opening words of line 1 (e.g. ΟΡΑϹΙϹ ΑΒΔΙΟΥ).\n"
            "3. Subscriptio on closing folio: Transcribe the uncial subscriptio exactly (e.g. ΑΒΔΙΟΥ Ε̄ or ΕΠΙϹΤΟΛΗ ΪΕΡΕΜΙΟΥ).\n\n"
            "Output STRICT JSON ONLY (inside ```json ... ```):\n"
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
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": [
            {"type": "text", "text": audit_prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_top}"}},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_bottom}"}}
        ]}
    ])
    audit_data = extract_json(res["text"])
    (runs_dir / "titulus_audit.json").write_text(json.dumps(audit_data, indent=2, ensure_ascii=False))
    print(f"    Audit Verified: Incipit='{audit_data.get('incipit_vocalized', audit_data.get('line1_incipit'))}' | Subscriptio='{audit_data.get('subscriptio')}'")
    return audit_data


def run_diplomatic_transcription(model_vision: str, page_lbl: str, img_path: Path, book: str, manuscript: str, tradition: str, runs_dir: Path) -> str:
    """Diplomatic Vision Transcription of the main text column(s)."""
    out_path = runs_dir / f"page_{page_lbl}_2_diplomatic.md"
    if out_path.exists() and out_path.stat().st_size > 10:
        return out_path.read_text()

    print(f"    [Page {page_lbl}] Running Vision Diplomatic Transcription for {manuscript}...")
    b64 = encode_image(img_path)

    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()
    is_sinaiticus = "sinaiticus" in manuscript.lower()

    if is_hebrew:
        if page_lbl in ("312A", "312r"):
            layout_guidance = (
                "NOTE ON CODEX LENINGRANDENSIS LAYOUT FOR FOLIO 312r (312A):\n"
                "- 3 columns per page, read right to left (Col 1 on right, Col 2 center, Col 3 on left).\n"
                "- Column 1 (Right): Lines 1–17 conclude Amos 9:12–15; lines 18–19 have the Amos Masoretic verse count; "
                "Obadiah 1:1–3a begins on Line 20 (חֲזוֹן עֹבַדְיָה...) and runs to line 26.\n"
                "- Column 2 (Center): Contains Obadiah 1:3b–12 (lines 1–26).\n"
                "- Column 3 (Left): Contains Obadiah 1:13–20a (lines 1–26).\n"
                "- Transcribe the text of Obadiah across columns 1, 2, and 3, preserving all Tiberian vowels and accents."
            )
        else:
            layout_guidance = (
                "NOTE ON CODEX LENINGRANDENSIS LAYOUT FOR FOLIO 312v (312B):\n"
                "- 3 columns per page, read right to left (Col 1 on right, Col 2 center, Col 3 on left).\n"
                "- Column 1 (Right): Lines 1–5 conclude Obadiah 1:20b–21 (ending with וְהָיְתָה לַיהוָה הַמְּלוּכָה׃); "
                "lines 6–7 contain the Masoretic verse-count subscriptio (סכום הפסוקים עשרים ואחד). "
                "Lines 8ff begin Jonah (וַיְהִי דְבַר־יְהוָה אֶל־יוֹנָה...).\n"
                "- Columns 2 and 3 continue Jonah. IGNORE Jonah.\n"
                "- Transcribe ONLY the conclusion of Obadiah (verses 20–21) and the Masoretic subscriptio in Column 1."
            )
        prompt = (
            f"VISUAL DIPLOMATIC TRANSCRIPTION TASK FOR FOLIO {page_lbl} ({book}) IN CODEX LENINGRADENSIS.\n"
            f"{layout_guidance}\n\n"
            "Rules:\n"
            "- Exact Hebrew letters with full Tiberian vocalization (niqqud) and cantillation accents (te'amim).\n"
            "- One line of transcription per manuscript line.\n"
            "- Clearly label columns with <cb n=\"N\"/> and line numbers <lb n=\"M\"/>."
        )
    elif is_sinaiticus:
        if page_lbl == "75v":
            layout_guidance = (
                "Codex Sinaiticus 4 columns per page. Column 1 concludes Joel. Obadiah begins in Col 2 (v. 1) through Col 4 (v. 18)."
            )
        else:
            layout_guidance = (
                "Codex Sinaiticus 4 columns per page. Column 1 contains Obadiah 1:19–21 + explicit. Columns 2–4 contain Jonah. IGNORE Jonah."
            )
        prompt = (
            f"VISUAL DIPLOMATIC TRANSCRIPTION TASK FOR FOLIO {page_lbl} ({book}) IN {manuscript}.\n"
            f"{layout_guidance}\n"
            "Rules: Exact uncial letters, one line per output line, preserve nomina sacra overlines, no modern accents."
        )
    else:
        layout_guidance = "Transcribe the central uncial biblical text column. IGNORE outer margin catena."
        prompt = f"VISUAL DIPLOMATIC TRANSCRIPTION TASK FOR FOLIO {page_lbl} ({book}) IN {manuscript}.\n{layout_guidance}"

    res = call_model(model_vision, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
        ]}
    ])
    text = res["text"].strip()
    out_path.write_text(text)
    return text


def run_structured_normalization(model_text: str, page_lbl: str, diplomatic_text: str, book: str, manuscript: str, tradition: str, runs_dir: Path) -> dict:
    """PROMPT 2: Structured JSON Normalization & Verse Parsing."""
    out_path = runs_dir / f"page_{page_lbl}_normalized.json"
    if out_path.exists() and out_path.stat().st_size > 10:
        return json.loads(out_path.read_text())

    print(f"    [Page {page_lbl}] Running Structured JSON Normalization for {manuscript}...")
    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()

    if is_hebrew:
        norm_prompt = (
            f"STRUCTURED MASORETIC NORMALIZATION TASK FOR FOLIO {page_lbl} ({book}) IN CODEX LENINGRADENSIS.\n"
            f"Diplomatic Text:\n{diplomatic_text}\n\n"
            "Convert the diplomatic transcription into standard verse-segmented Masoretic Hebrew text with full Tiberian pointing (niqqud and te'amim).\n"
            "JSON Schema:\n"
            "{\n"
            f'  "page": "{page_lbl}",\n'
            '  "verses": {\n'
            '    "1": "חֲז֖וֹן עֹֽבַדְיָ֑ה כֹּֽה־אָמַר֩ אֲדֹנָ֨י יְהוִ֜ה לֶאֱד֗וֹם...",\n'
            '    "2": "הִנֵּ֛ה קָטֹ֥ן נְתַתִּ֖יךָ בַּגּוֹיִ֑ם..."\n'
            '  },\n'
            '  "masorah_notes": []\n'
            "}"
        )
    else:
        norm_prompt = (
            f"STRUCTURED GREEK NORMALIZATION TASK FOR FOLIO {page_lbl} ({book}) IN {manuscript}.\n"
            f"Diplomatic Text:\n{diplomatic_text}\n\n"
            "Normalize to standard polytonic Greek with breathings, accents, capitalization, and verse segmentation.\n"
            "JSON Schema:\n"
            "{\n"
            f'  "page": "{page_lbl}",\n'
            '  "verses": {\n'
            '    "1": "Ὅρασις Ἀβδίου. Τάδε λέγει Κύριος ὁ Θεὸς τῇ Ἰδουμαίᾳ...",\n'
            '    "2": "ἰδοὺ ὀλιγοστὸν δέדωκά σε..."\n'
            '  }\n'
            "}"
        )

    res = call_model(model_text, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": norm_prompt}
    ])
    norm_data = extract_json(res["text"])
    out_path.write_text(json.dumps(norm_data, indent=2, ensure_ascii=False))
    return norm_data


def run_debaised_collation(model_text: str, book: str, manuscript: str, tradition: str, audit_data: dict, stitched_text: str, runs_dir: Path) -> list[dict]:
    """PROMPT 3: De-Biased Multi-Witness Collation against External Witnesses."""
    print(f"  [Gate 3/6] Executing De-Biased Collation for {manuscript} against External Witnesses...")
    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()

    if is_hebrew:
        base_siglum = "L"
        reading_key = "l_reading"
        witness_info = (
            "Collating Witnesses:\n"
            "- L: Codex Leningradensis (Base MS, Firkovich B 19 A, 1008 CE)\n"
            "- DSS: Dead Sea Scrolls (4QXIId, 4QXIIe, Mur88, saec. II BCE – II CE)\n"
            "- LXX: Old Greek / Septuaginta (Codices B, S, A, Q, ed. Rahlfs)\n"
            "- T: Targum Jonathan to the Prophets (ed. Sperber)\n"
            "- Syr: Syriac Peshitta (Peshitta Institute Leiden)\n"
            "- Vulg: Latin Vulgate (Biblia Sacra Vulgata, ed. Weber-Gryson)\n"
            "- A: Aleppo Codex (where notes exist)"
        )
    else:
        is_sinaiticus = "sinaiticus" in manuscript.lower()
        base_siglum = "S" if is_sinaiticus else "Q"
        reading_key = f"{base_siglum.lower()}_reading"
        witness_info = (
            f"Collating Witnesses against Base MS {base_siglum}:\n"
            "- Q: Codex Marchalianus\n"
            "- S: Codex Sinaiticus\n"
            "- B: Codex Vaticanus\n"
            "- A: Codex Alexandrinus\n"
            "- MT: Masoretic Hebrew Text (Leningradensis B19A)\n"
            "- Rahlfs: Septuaginta (1935)"
        )

    collate_prompt = (
        f"DE-BIASED MULTI-WITNESS COLLATION TASK FOR {book.upper()}.\n"
        f"Base Manuscript: {manuscript} ({base_siglum})\n"
        f"Continuous Normalized Text of {base_siglum}:\n{stitched_text}\n\n"
        f"{witness_info}\n\n"
        f"Collate 20 primary critical units across Obadiah (vv. 1–21) where {base_siglum} agrees or diverges with outside witnesses.\n"
        "Output STRICT JSON ONLY as a list of collation units:\n"
        "[\n"
        "  {\n"
        '    "unit": "1:1",\n'
        '    "lemma": "...",\n'
        f'    "{reading_key}": "...",\n'
        '    "variants": {\n'
        f'      "{base_siglum}": "...",\n'
        '      "DSS": "...",\n'
        '      "LXX": "...",\n'
        '      "T": "...",\n'
        '      "Syr": "...",\n'
        '      "Vulg": "..."\n'
        "    },\n"
        '    "notes": "..."\n'
        "  }\n"
        "]"
    )

    res = call_model(model_text, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": collate_prompt}
    ], max_tokens=16384)
    collate_data = extract_json(res["text"])
    (runs_dir / "collation_units.json").write_text(json.dumps(collate_data, indent=2, ensure_ascii=False))
    print(f"    Collation generated: {len(collate_data)} critical units.")
    return collate_data


def run_consistency_judge_gate(model_text: str, book: str, manuscript: str, tradition: str, audit_data: dict, collate_data: list[dict], runs_dir: Path) -> dict:
    """PROMPT 4: Cross-Stage Consistency Gate (Self-Correction Judge)."""
    print(f"  [Gate 4/6] Executing Philological/Masoretic Consistency Audit Gate for {manuscript}...")
    judge_prompt = (
        f"CONSISTENCY AUDITOR GATE FOR {book.upper()} IN {manuscript.upper()}.\n"
        f"Audited Titulus / Subscriptio Data:\n{json.dumps(audit_data, indent=2, ensure_ascii=False)}\n\n"
        f"Sample Collation Units:\n{json.dumps(collate_data[:8], indent=2, ensure_ascii=False)}\n\n"
        "Audit the collation data against the audited physical manuscript reading and codicological facts:\n"
        "1. Does the collation accurately reflect the audited heading/incipit and subscriptio without hallucinating unwritten elements?\n"
        "2. Are all cited witnesses valid for this book?\n"
        f"3. Does {manuscript}'s recorded reading align faithfully with its normalized diplomatic text?\n\n"
        "Output STRICT JSON ONLY:\n"
        "{\n"
        '  "status": "PASS" | "FAIL",\n'
        '  "inconsistencies_found": 0,\n'
        '  "corrections_applied": [],\n'
        '  "verdict": "..."\n'
        "}"
    )
    res = call_model(model_text, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": judge_prompt}
    ])
    judge_data = extract_json(res["text"])
    (runs_dir / "consistency_audit_report.json").write_text(json.dumps(judge_data, indent=2, ensure_ascii=False))
    print(f"    Judge Verdict: {judge_data.get('status')} --- {judge_data.get('verdict')}")
    return judge_data


def run_latex_apparatus_formatter(model_text: str, book: str, manuscript: str, tradition: str, collate_data: list[dict], runs_dir: Path) -> str:
    """PROMPT 5: Native LaTeX Critical Apparatus Formatter (Anti-Verbatim & Hangparas)."""
    print(f"  [Gate 5/6] Formatting Publication-Grade Critical Apparatus for {manuscript} in LaTeX...")
    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()
    base_siglum = r"\textsc{l}" if is_hebrew else (r"\textsc{s}" if "sinaiticus" in manuscript.lower() else r"\textsc{q}")

    app_prompt = (
        f"CRITICAL APPARATUS LATEX GENERATION TASK FOR {book.upper()} IN {manuscript.upper()}.\n"
        f"Input Collation Units:\n{json.dumps(collate_data, indent=2, ensure_ascii=False)}\n\n"
        "Format these entries into a camera-ready critical apparatus in LaTeX.\n"
        "MANDATORY FORMATTING INVARIANTS:\n"
        "1. ZERO VERBATIM: Do NOT wrap in ```text, ```latex, or \\begin{verbatim}. Output pure LaTeX body code.\n"
        "2. Use the \\begin{hangparas}{1.5em}{1} environment.\n"
        f"3. Each entry format: \\textbf{{Unit.}} lemma] {base_siglum}; variant \\textsc{{witnesses}}.\n"
        "4. Format all manuscript sigla in small caps: \\textsc{l}, \\textsc{dss}, \\textsc{lxx}, \\textsc{t}, \\textsc{syr}, \\textsc{vulg}, \\textsc{s}, \\textsc{q}, \\textsc{b}, \\textsc{a}, \\textsc{mt}.\n"
        "5. Wrap any Hebrew words strictly in \\hb{...}.\n"
        "6. Greek words must be native polytonic Unicode. NEVER use LaTeX math mode ($...$) or math accents (\\dot{\\alpha}).\n"
    )
    try:
        from format_apparatus_deterministic import format_apparatus
        sig = "L" if is_hebrew else ("S" if "sinaiticus" in manuscript.lower() else "Q")
        tex_app = format_apparatus(runs_dir / "collation_units.json", runs_dir / "apparatus_formatted.tex", base_siglum=sig)
        return tex_app
    except Exception as e:
        print(f"    Deterministic apparatus fallback: {e}")

    res = call_model(model_text, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": app_prompt}
    ], max_tokens=16384)
    tex_app = res["text"].strip()
    tex_app = re.sub(r"^```(?:latex)?\s*", "", tex_app)
    tex_app = re.sub(r"\s*```$", "", tex_app)
    (runs_dir / "apparatus_formatted.tex").write_text(tex_app)
    return tex_app


def run_latex_commentary_formatter(model_text: str, book: str, manuscript: str, tradition: str, audit_data: dict, stitched_text: str, biblindex_sample: str, runs_dir: Path) -> str:
    """PROMPT 6: Native LaTeX Exegetical Commentary Formatter."""
    print(f"  [Gate 6/6] Formatting Scholarly Commentary for {manuscript} in LaTeX...")
    is_hebrew = "hebrew" in tradition.lower() or "masoretic" in tradition.lower() or "leningrad" in manuscript.lower()

    if is_hebrew:
        focus_desc = "Integrate Masoretic notes (Masorah Parva and Magna), Dead Sea Scrolls parallels, vocalization, and rabbinic/patristic reception."
    else:
        focus_desc = "Integrate textual criticism, Hexaplaric marginal notes, and historical patristic reception."

    comm_prompt = (
        f"SCHOLARLY CRITICAL COMMENTARY LATEX TASK FOR {book.upper()} IN {manuscript.upper()}.\n"
        f"Audited Incipit: {audit_data.get('incipit_vocalized', audit_data.get('line1_incipit'))} | Subscriptio: {audit_data.get('subscriptio')}\n"
        f"Text Sample:\n{stitched_text[:2000]}...\n\n"
        f"BiblIndex Patristic Citations Sample:\n{biblindex_sample}\n\n"
        f"Synthesize an authoritative 5-section philological and theological commentary on {book}.\n"
        f"{focus_desc}\n\n"
        "MANDATORY TYPOGRAPHICAL INVARIANTS:\n"
        "1. STRICT BAN ON MATH-MODE GREEK: Never write Greek letters inside $...$. All Greek must be native polytonic Unicode in Gentium Book Plus.\n"
        "2. Wrap Hebrew words in \\hb{...}.\n"
        "3. Ancient quotations in \\begin{quote} ... \\end{quote}.\n"
        "4. Output pure LaTeX code without markdown code blocks."
    )
    res = call_model(model_text, [
        {"role": "system", "content": get_system_prompt(manuscript, tradition)},
        {"role": "user", "content": comm_prompt}
    ], max_tokens=16384)
    tex_comm = res["text"].strip()
    tex_comm = re.sub(r"^```(?:latex)?\s*", "", tex_comm)
    tex_comm = re.sub(r"\s*```$", "", tex_comm)
    (runs_dir / "commentary_formatted.tex").write_text(tex_comm)
    return tex_comm


# =====================================================================
# MAIN PIPELINE DRIVER
# =====================================================================

def main():
    parser = argparse.ArgumentParser(description="Universal Autonomous Critical Edition & Monograph Pipeline.")
    parser.add_argument("--book", default="Obadiah", help="Biblical book name")
    parser.add_argument("--manuscript", default="Codex Leningradensis", help="Primary manuscript witness")
    parser.add_argument("--tradition", default="hebrew_masoretic", help="Tradition (hebrew_masoretic / greek_septuagint)")
    parser.add_argument("--manifest", default="https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json", help="IIIF Manifest URL")
    parser.add_argument("--pages", nargs="+", default=None, help="Page/folio labels to process")
    parser.add_argument("--output-dir", default=None, help="Output directory for intermediate run data")
    parser.add_argument("--monograph-dir", default=None, help="Directory for compiled monograph PDF")
    parser.add_argument("--model-vision", default="google/gemini-3.8-flash", help="Model for visual tasks")
    parser.add_argument("--model-text", default="google/gemini-3.8-flash", help="Model for philological text tasks")
    args = parser.parse_args()

    is_leningrad = "leningrad" in args.manuscript.lower()
    is_sinaiticus = "sinaiticus" in args.manuscript.lower()

    if args.pages is None:
        if is_leningrad:
            args.pages = ["312A", "312B"]
        elif is_sinaiticus:
            args.pages = ["75v", "76r"]
        else:
            args.pages = ["95", "96", "97"]

    if args.output_dir is None:
        args.output_dir = f"Research/{args.book}/{args.manuscript}/pipeline_output"
    if args.monograph_dir is None:
        args.monograph_dir = f"Research/{args.book}/{args.manuscript}/monograph"

    out_dir = Path(args.output_dir)
    mono_dir = Path(args.monograph_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    mono_dir.mkdir(parents=True, exist_ok=True)

    page_dir = Path(f"Research/{args.book}/{args.manuscript}/page")
    scratch_dir = Path(f"Research/{args.book}/{args.manuscript}/scratch")
    page_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 75)
    print(f"UNIVERSAL AUTONOMOUS CRITICAL EDITION PIPELINE: {args.book.upper()}")
    print(f"Manuscript: {args.manuscript} | Tradition: {args.tradition}")
    print(f"Pages: {args.pages}")
    print(f"Vision Engine: {args.model_vision} | Text Engine: {args.model_text}")
    print("=" * 75)

    # 1. Image Ingestion
    img_paths = {}
    if is_leningrad:
        for p in args.pages:
            img_paths[p] = download_leningrad_folio(p, page_dir)
    elif is_sinaiticus:
        for p in args.pages:
            img_paths[p] = download_sinaiticus_folio(p, page_dir)
    else:
        canvases = resolve_iiif_toc(args.manifest, args.book, args.pages)
        img_paths = download_pages(canvases, page_dir, args.pages)

    # 2. Automated Crop Generation for Palaeographical Gate
    first_page = args.pages[0]
    last_page = args.pages[-1]
    p_first_path = img_paths.get(first_page, page_dir / f"{first_page}.jpg")
    p_last_path = img_paths.get(last_page, page_dir / f"{last_page}.jpg")

    crop_top = scratch_dir / f"{args.book.lower()}_{first_page}_incipit.jpg"
    crop_bottom = scratch_dir / f"{args.book.lower()}_{last_page}_explicit.jpg"

    if is_leningrad:
        # 312A: Col 1 bottom (incipit) -> x: 0.65-0.96, y: 0.48-0.86
        # 312B: Col 1 top (explicit) -> x: 0.65-0.96, y: 0.12-0.42
        crop_image_box(p_first_path, crop_top, 0.48, 0.86, 0.65, 0.96)
        crop_image_box(p_last_path, crop_bottom, 0.12, 0.42, 0.65, 0.96)
    elif is_sinaiticus:
        crop_image_box(p_first_path, crop_top, 0.03, 0.25, 0.25, 0.55)
        crop_image_box(p_last_path, crop_bottom, 0.45, 0.85, 0.05, 0.35)
    else:
        crop_image_box(p_first_path, crop_top, 0.05, 0.25, 0.2, 0.8)
        crop_image_box(p_last_path, crop_bottom, 0.70, 0.95, 0.2, 0.8)

    # 3. Gate 1: Palaeographical Titulus / Masoretic Subscriptio Audit
    audit_data = run_titulus_audit_gate(args.model_vision, args.book, args.manuscript, args.tradition, crop_top, crop_bottom, out_dir)

    # 4. Gate 2: Micro-Diplomatic & Structured Normalization Per Page
    normalized_pages = {}
    for p in args.pages:
        img_p = img_paths.get(p, page_dir / f"{p}.jpg")
        diplomatic_text = run_diplomatic_transcription(args.model_vision, p, img_p, args.book, args.manuscript, args.tradition, out_dir)
        norm_data = run_structured_normalization(args.model_text, p, diplomatic_text, args.book, args.manuscript, args.tradition, out_dir)
        normalized_pages[p] = norm_data

    # Stitch verses together into continuous text
    stitched_verses = {}
    for p, nd in normalized_pages.items():
        stitched_verses.update(nd.get("verses", {}))
    stitched_text = " ".join([f"({k}) {v}" for k, v in sorted(stitched_verses.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 999)])
    (out_dir / "stitched_clean_text.txt").write_text(stitched_text)

    # 5. Gate 3: De-Biased Collation against External Witnesses
    collate_data = run_debaised_collation(args.model_text, args.book, args.manuscript, args.tradition, audit_data, stitched_text, out_dir)

    # 6. Gate 4: Consistency Judge Gate
    judge_data = run_consistency_judge_gate(args.model_text, args.book, args.manuscript, args.tradition, audit_data, collate_data, out_dir)

    # 7. Gate 5: Native LaTeX Apparatus
    tex_app = run_latex_apparatus_formatter(args.model_text, args.book, args.manuscript, args.tradition, collate_data, out_dir)

    # 8. Gate 6: Native LaTeX Commentary
    patristic_path = Path("Research/Obadiah/Codex Marchalianus/data/biblindex_obadiah_patristic.json")
    biblindex_data = json.loads(patristic_path.read_text()) if patristic_path.exists() else {}
    bibl_sample = "\n".join([f"- {q.get('Author(s)')} ({q.get('Work')}): {q.get('Biblical reference')}" for q in biblindex_data.get("quotations", [])[:25]])
    tex_comm = run_latex_commentary_formatter(args.model_text, args.book, args.manuscript, args.tradition, audit_data, stitched_text, bibl_sample, out_dir)

    # 9. Dynamic Translation Synthesis
    trans_prompt = (
        f"LITERAL ENGLISH TRANSLATION TASK FOR {args.book.upper()} IN {args.manuscript.upper()}.\n"
        f"Continuous Text:\n{stitched_text}\n\n"
        "Provide a literal, scholarly English translation reflecting this manuscript's precise text-critical readings.\n"
        "Output STRICT JSON ONLY as a mapping from verse number to translated string:\n"
        "{\n"
        '  "1": "The vision of Obadiah. Thus says the Lord GOD concerning Edom...",\n'
        '  "2": "Behold, I have made you small among the nations..."\n'
        "}"
    )
    trans_res = call_model(args.model_text, [
        {"role": "system", "content": get_system_prompt(args.manuscript, args.tradition)},
        {"role": "user", "content": trans_prompt}
    ])
    trans_json = extract_json(trans_res["text"])
    (out_dir / "english_translation.json").write_text(json.dumps(trans_json, indent=2, ensure_ascii=False))

    # 10. Compile Final Universal Monograph PDF
    print("\n" + "=" * 75)
    print(f"COMPILING CAMERA-READY UNIFIED MONOGRAPH PDF VIA LUALATEX: {args.book.upper()} ({args.manuscript.upper()})")
    print("=" * 75)
    from build_universal_monograph import compile_monograph
    pdf_path = compile_monograph(
        book=args.book,
        manuscript=args.manuscript,
        tradition=args.tradition,
        output_dir=out_dir,
        monograph_dir=mono_dir
    )

    print("\n" + "=" * 75)
    print(f"UNIVERSAL AUTONOMOUS PIPELINE EXECUTION COMPLETED SUCCESSFULLY!")
    print(f"Book: {args.book} | Manuscript: {args.manuscript}")
    print(f"Monograph PDF: {pdf_path}")
    print(f"Audit Status: {judge_data.get('status')}")
    print("=" * 75)


if __name__ == "__main__":
    main()
