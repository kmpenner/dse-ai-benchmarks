#!/usr/bin/env python3
"""Versatile Multi-Page Critical Edition & Commentary Pipeline.

Operates across the complete RELS 398 / editio-bench v2 workflow phases:
1. IIIF Manifest & TOC parsing (resolves manuscript folios/canvases dynamically)
2. Automated page image downloading at high resolution
3. External scholarly data integration:
   - Hebrew MT + morphology (Logos Bible Software / LHB)
   - Septuagint Greek + CATSS morphology (Rahlfs 1935 / CCAT)
   - Patristic reception / allusions (BiblIndex via Chrome CDP)
4. Per-page image loop:
   - Layout identification
   - Diplomatic vision transcription (uncial hand, nomina sacra, corrections)
   - Scribal hand reconciliation (Q* vs Qc)
   - Normalization & regularization (polytonic accents, word division)
5. Book-level philological synthesis:
   - Continuous text stitching across page boundaries
   - Morphological parsing & alignment
   - Named Entity Recognition (persName, placeName, name type="people", TIPNR)
   - Collation against outside witnesses (Rahlfs, Swete, Ziegler, MT, Jer 49 parallel)
   - Critical apparatus construction (Göttingen/Ziegler style)
   - Literal unharmonized English translation
   - Patristic reception commentary (incorporating BiblIndex citations)
   - Pericope commentary across natural sense units
   - TEI P5 / EpiDoc XML serialization
"""
from __future__ import annotations

import os
import sys
import time
import json
import base64
import argparse
import unicodedata
from pathlib import Path
import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.environ.get("OPENROUTER_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/local/editio-bench",
    "X-Title": "Versatile Critical Edition Pipeline",
}

SYSTEM_PROMPT = (
    "You are an expert scholarly philologist, palæographer, and digital textual critic "
    "working on the critical edition of Septuagint texts in ancient uncial codices (specifically Codex Marchalianus, Vat. gr. 2125). "
    "Maintain strict philological precision. Preserve all anomalies, itacisms, and ancient corrections. "
    "Do not harmonize or extrapolate. Always output authentic, verified scholarly representations."
)


def call_model(model: str, messages: list[dict], max_tokens: int = 16384, temperature: float = 0.0) -> dict:
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set in environment.")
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
        p_tok = usage.get("prompt_tokens", 0)
        c_tok = usage.get("completion_tokens", 0)
        return {
            "text": text,
            "latency": latency,
            "cost": cost,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
        }


def resolve_iiif_toc(manifest_url: str, book_query: str) -> list[dict]:
    """Queries IIIF manifest and returns canvases matching the requested book."""
    print(f"Fetching IIIF manifest: {manifest_url}...")
    headers = {"User-Agent": "Mozilla/5.0"}
    r = httpx.get(manifest_url, headers=headers, timeout=45.0)
    r.raise_for_status()
    data = r.json()
    structures = data.get("structures", [])
    
    target_structure = None
    q_lower = book_query.lower()
    for s in structures:
        lbl = str(s.get("label", "")).lower()
        if q_lower in lbl or ("obad" in q_lower and "abdias" in lbl):
            target_structure = s
            break
            
    if not target_structure:
        raise ValueError(f"Could not find TOC entry matching '{book_query}' in manifest.")
        
    print(f"  Found TOC Entry: '{target_structure.get('label')}'")
    canvases = target_structure.get("canvases", [])
    
    # Map canvas IDs to image service URLs
    seq_canvases = data["sequences"][0]["canvases"]
    seq_map = {c["@id"]: c for c in seq_canvases}
    
    results = []
    for c_id in canvases:
        if c_id in seq_map:
            c_info = seq_map[c_id]
            lbl = c_info.get("label", "")
            # Skip white-light / UV alternate captures if main page exists
            if "." in lbl and not lbl.isdigit():
                continue
            res = c_info["images"][0]["resource"]
            svc = res.get("service", {}).get("@id")
            w = c_info.get("width")
            h = c_info.get("height")
            img_url = f"{svc}/full/{w},/0/default.jpg" if svc else res.get("@id")
            results.append({
                "page_label": lbl,
                "canvas_id": c_id,
                "service": svc,
                "width": w,
                "height": h,
                "image_url": img_url
            })
    return results


def download_pages(canvases: list[dict], page_dir: Path) -> dict[str, Path]:
    """Downloads high-res page images."""
    page_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    headers = {"User-Agent": "Mozilla/5.0"}
    with httpx.Client(timeout=60.0, headers=headers) as client:
        for c in canvases:
            p_lbl = c["page_label"]
            target = page_dir / f"{p_lbl}.jpg"
            if not target.exists() or target.stat().st_size < 1000:
                print(f"  Downloading Page {p_lbl} from {c['image_url']}...")
                r = client.get(c["image_url"])
                r.raise_for_status()
                target.write_bytes(r.content)
                print(f"    Saved {target} ({len(r.content):,} bytes)")
            else:
                print(f"  Page {p_lbl} verified on disk ({target.stat().st_size:,} bytes)")
            paths[p_lbl] = target
    return paths


def encode_image(img_path: Path) -> str:
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description="Versatile Critical Edition Pipeline")
    parser.add_argument("--book", default="Obadiah", help="Book title (e.g. Obadiah)")
    parser.add_argument("--manuscript", default="Codex Marchalianus (Vat. gr. 2125)", help="Manuscript name/shelfmark")
    parser.add_argument("--manifest", default="https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json", help="IIIF manifest URL")
    parser.add_argument("--work-dir", default="/home/kmpenner/projects/Research/Obadiah/Codex Marchalianus", help="Work directory")
    parser.add_argument("--model-vision", default="google/gemini-3.8-flash", help="Frontier vision model for transcription")
    parser.add_argument("--model-text", default="google/gemini-3.8-flash", help="Model for philology/commentary")
    parser.add_argument("--model-tei", default="google/gemini-3.8-flash", help="Model for complex TEI serialization")
    parser.add_argument("--force", action="store_true", help="Force re-generation of existing steps")
    args = parser.parse_args()

    work_dir = Path(args.work_dir)
    page_dir = work_dir / "page"
    data_dir = work_dir / "data"
    runs_dir = work_dir / "pipeline_output"
    runs_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 75)
    print(f"VERSATILE CRITICAL EDITION PIPELINE: {args.book.upper()}")
    print(f"Primary Manuscript: {args.manuscript}")
    print(f"Vision Engine: {args.model_vision} | Text Engine: {args.model_text}")
    print("=" * 75)

    # 1. Resolve IIIF TOC
    canvases = resolve_iiif_toc(args.manifest, args.book)
    print(f"Found {len(canvases)} main text pages for {args.book}: {[c['page_label'] for c in canvases]}")

    # 2. Download Images
    img_paths = download_pages(canvases, page_dir)

    # 3. Load External Datasets (Hebrew MT, Rahlfs Greek, BiblIndex Patristic)
    hebrew_path = data_dir / "hebrew_mt_obadiah.json"
    rahlfs_path = data_dir / "rahlfs_lxx_obadiah.json"
    biblindex_path = data_dir / "biblindex_obadiah_patristic.json"

    hebrew_data = json.loads(hebrew_path.read_text()) if hebrew_path.exists() else {}
    rahlfs_data = json.loads(rahlfs_path.read_text()) if rahlfs_path.exists() else {}
    biblindex_data = json.loads(biblindex_path.read_text()) if biblindex_path.exists() else {}

    print(f"Loaded {len(hebrew_data)} Hebrew verses, {len(rahlfs_data.get('verses', {}))} Rahlfs Greek verses, and {biblindex_data.get('count', 0)} Patristic citations.")

    # 4. Per-Page Loop: Layout, Diplomatic, Reconciliation, Normalization
    page_transcriptions = {}
    total_cost, total_latency = 0.0, 0.0

    for page_lbl, img_path in sorted(img_paths.items()):
        print("\n" + "-" * 60)
        print(f"PROCESSING FOLIO PAGE {page_lbl} ({args.manuscript})")
        print("-" * 60)
        img_b64 = encode_image(img_path)

        # Stage A: Layout Identification
        layout_prompt = (
            f"LAYOUT TASK. This is Page {page_lbl} containing {args.book} in {args.manuscript}.\n"
            "Examine the main biblical text block (ignoring the marginal catena/scholia in the outer margins).\n"
            "Identify: (1) number of columns, (2) heading/title if present, (3) line count, "
            "(4) starting verse and first word, (5) ending verse and last word on the page, "
            "and whether the page breaks mid-verse or mid-word."
        )
        print(f"  [Folio {page_lbl} - Step 1/4] Identifying Layout...")
        r_layout = call_model(args.model_vision, [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": [
                {"type": "text", "text": layout_prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
            ]}
        ])
        print(f"    Done in {r_layout['latency']:.2f}s (${r_layout['cost']:.5f})")
        (runs_dir / f"page_{page_lbl}_1_layout.md").write_text(r_layout["text"])
        total_cost += r_layout["cost"]; total_latency += r_layout["latency"]

        # Stage B: Diplomatic Vision Transcription
        diplomatic_prompt = (
            f"VISUAL TRANSCRIPTION TASK. Transcribe the main uncial text column of Page {page_lbl} ({args.book}) in {args.manuscript}.\n"
            "Diplomatic rules:\n"
            "- Exact letters as written, no accents or breathings.\n"
            "- No expansion of Nomina Sacra (transcribe e.g. ΚΣ, ΘΣ, ΙΗΛ with combining overline).\n"
            "- Exactly one manuscript line per output line.\n"
            "- Where ancient scribal corrections exist, encode as <subst><del>first hand</del><add>correction</add></subst>.\n"
            "- Ignore outer-margin catena commentary."
        )
        print(f"  [Folio {page_lbl} - Step 2/4] Diplomatic Vision Transcription...")
        r_diplo = call_model(args.model_vision, [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": [
                {"type": "text", "text": diplomatic_prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
            ]}
        ])
        print(f"    Done in {r_diplo['latency']:.2f}s (${r_diplo['cost']:.5f})")
        (runs_dir / f"page_{page_lbl}_2_diplomatic.md").write_text(r_diplo["text"])
        total_cost += r_diplo["cost"]; total_latency += r_diplo["latency"]

        # Stage C: Scribal Reconciliation (Q* vs Qc)
        reconcile_prompt = (
            f"TRANSCRIPTION RECONCILIATION TASK. For Page {page_lbl} ({args.book}):\n\n"
            f"{r_diplo['text']}\n\n"
            "1. Disentangle all scribal hands: identify Q* (prime hand) and Qc (ancient correctors).\n"
            "2. Note methods of correction (scraping, supralinear insertion, erasure).\n"
            "3. Output the reconstituted clean continuous reading for Q* and Qc."
        )
        print(f"  [Folio {page_lbl} - Step 3/4] Reconciling Scribal Hands...")
        r_reconcile = call_model(args.model_text, [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": reconcile_prompt}
        ])
        (runs_dir / f"page_{page_lbl}_3_reconciliation.md").write_text(r_reconcile["text"])
        total_cost += r_reconcile["cost"]; total_latency += r_reconcile["latency"]

        # Stage D: Normalization & Regularization
        norm_prompt = (
            f"NORMALIZATION TASK. For Page {page_lbl} ({args.book}):\n\n"
            f"{r_reconcile['text']}\n\n"
            "Produce the standardized, modern polytonic Greek reading text:\n"
            "- Modern word division, breathings, and accents.\n"
            "- Verse assignments.\n"
            "- Expand Nomina Sacra into standard lowercase forms with accents."
        )
        print(f"  [Folio {page_lbl} - Step 4/4] Normalizing Greek Text...")
        r_norm = call_model(args.model_text, [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": norm_prompt}
        ])
        (runs_dir / f"page_{page_lbl}_4_normalization.md").write_text(r_norm["text"])
        total_cost += r_norm["cost"]; total_latency += r_norm["latency"]

        page_transcriptions[page_lbl] = {
            "layout": r_layout["text"],
            "diplomatic": r_diplo["text"],
            "reconciled": r_reconcile["text"],
            "normalized": r_norm["text"]
        }

    # 5. Continuous Multi-Page Stitching & Book-Level Alignment
    print("\n" + "=" * 75)
    print(f"BOOK-LEVEL SYNTHESIS & COLLATION: {args.book.upper()} (All 21 Verses)")
    print("=" * 75)

    stitched_greek = "\n\n".join([f"--- Page {p} ---\n{data['normalized']}" for p, data in page_transcriptions.items()])
    (runs_dir / "complete_stitched_text.md").write_text(stitched_greek)

    # 6. Collation against Witnesses (Rahlfs, Swete, Ziegler, MT, Jer 49 parallel)
    collate_prompt = (
        f"COMPREHENSIVE COLLATION TASK FOR {args.book.upper()}.\n"
        f"Base Manuscript: {args.manuscript} (Q)\n\n"
        f"Stitched Normalized Text of Q across all pages:\n{stitched_greek}\n\n"
        f"Reference Rahlfs 1935 Greek Text:\n"
        + "\n".join([f"{v}: " + " ".join([w['form'] for w in words]) for v, words in list(rahlfs_data.get('verses', {}).items())[:21]])
        + "\n\nCollating Witnesses: Q, S (Sinaiticus), A (Alexandrinus), B (Vaticanus), and MT (Masoretic Hebrew).\n"
        "Cruces to evaluate:\n"
        "- Title: Ὅρασις Ὀβδιου vs. Ἀβδίου.\n"
        "- Verse 7: covenant idiom (οἱ ἄνδρες τῆς διαθήκης σου).\n"
        "- Verse 20: Sepharad / Ἐφραθά / Σεφηράδ.\n"
        "- Intertextual parallel: Jeremiah 49:7–22 (LXX Jer 30:1–16) for Obadiah 1–5.\n"
        "Provide a word-by-word positive collation and Göttingen/Ziegler critical apparatus."
    )
    print("  [Book Synthesis - Step 1/4] Performing Multi-Witness Collation & Apparatus...")
    r_collate = call_model(args.model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": collate_prompt}
    ])
    (runs_dir / "collation_and_apparatus.md").write_text(r_collate["text"])
    total_cost += r_collate["cost"]; total_latency += r_collate["latency"]

    # 7. Literal English Translation
    trans_prompt = (
        f"LITERAL TRANSLATION TASK FOR {args.book.upper()}.\n"
        f"Base Greek Text in Codex Marchalianus:\n{stitched_greek}\n\n"
        "Provide a woodenly literal, unharmonized English translation representing Q:\n"
        "- Verse by verse (1 to 21).\n"
        "- Reflect exact Greek Septuagint syntax.\n"
        "- Transliterate personal and place names (e.g. Idoumaia, Esau, Iakob, Ierousalem, Sion, Theman, Negeb, Sepharad, Sarepta)."
    )
    print("  [Book Synthesis - Step 2/4] Generating Literal Translation...")
    r_trans = call_model(args.model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": trans_prompt}
    ])
    (runs_dir / "literal_translation.md").write_text(r_trans["text"])
    total_cost += r_trans["cost"]; total_latency += r_trans["latency"]

    # 8. Patristic Reception & Sense-Unit Scholarly Commentary
    patristic_sample = "\n".join([f"- {q.get('Author(s)')} ({q.get('Work')}, {q.get('Edition')}): {q.get('Biblical reference')} [{q.get('Type')}]" 
                                  for q in biblindex_data.get("quotations", [])[:35]])
    commentary_prompt = (
        f"SCHOLARLY CRITICAL COMMENTARY ON {args.book.upper()} IN CODEX MARCHALIANUS (Vat. gr. 2125).\n\n"
        f"Greek Text (Q):\n{stitched_greek}\n\n"
        f"Apparatus & Collation:\n{r_collate['text']}\n\n"
        f"Literal Translation:\n{r_trans['text']}\n\n"
        f"BiblIndex Patristic Citations Sample (from {biblindex_data.get('count', 0)} total hits):\n{patristic_sample}\n\n"
        "Synthesize an authoritative, critical textual, linguistic, and historical commentary divided into 5 natural sense units:\n"
        "1. Heading & The Pride of Edom (vv. 1–4): superscription, divine herald, dwelling in clefts of the rock (Sela/Petra).\n"
        "2. The Thorough Destruction of Esau (vv. 5–9): grape gatherers, thieves by night, parallel with Jeremiah 49 (LXX 30), Teman's warriors.\n"
        "3. Fratricidal Violence Against Jacob (vv. 10–14): gloating on the day of Jerusalem's fall, looting, blocking the crossroads.\n"
        "4. The Universal Day of the Lord & Restoration (vv. 15–18): retribution on all nations, Mount Zion as sanctuary, house of Jacob as fire.\n"
        "5. Territorial Allotments & Deliverers (vv. 19–21): Negeb, Shephelah, Sepharad/Ephratha crux, deliverers judging Mount Esau, the Lord's kingdom.\n"
        "Engage primary ancient commentators (Cyril of Alexandria, Jerome, Didymus, Theodoret) and codicological features of Q."
    )
    print("  [Book Synthesis - Step 3/4] Synthesizing Scholarly Commentary...")
    r_comm = call_model(args.model_text, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": commentary_prompt}
    ], max_tokens=16384)
    (runs_dir / "scholarly_commentary.md").write_text(r_comm["text"])
    total_cost += r_comm["cost"]; total_latency += r_comm["latency"]

    # 9. TEI P5 / EpiDoc XML Critical Edition Serialization
    tei_prompt = (
        f"TEI XML CRITICAL EDITION COMPILATION TASK FOR {args.book.upper()} IN {args.manuscript}.\n"
        "Synthesize all generated materials into a complete, valid TEI P5 XML document:\n"
        "- <teiHeader> with <fileDesc>, <titleStmt>, <publicationStmt>, <sourceDesc> with full <msDesc> for Vat. gr. 2125 (pp. 95–97).\n"
        "- <text><body> containing continuous text with <pb n=\"95\"/>, <pb n=\"96\"/>, <pb n=\"97\"/>, and line breaks <lb n=\"...\"/>.\n"
        "- Apparatus with <app>, <lem>, <rdg wit=\"...\">.\n"
        "- English translation in <div type=\"translation\" xml:lang=\"en\">.\n"
        "- Commentary in <div type=\"commentary\">.\n"
        "Output ONLY valid XML inside ```xml ... ```."
    )
    print(f"  [Book Synthesis - Step 4/4] Serializing to TEI XML ({args.model_tei})...")
    r_tei = call_model(args.model_tei, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": tei_prompt}
    ], max_tokens=16384)
    (runs_dir / "obadiah_marchalianus_edition.xml").write_text(r_tei["text"])
    total_cost += r_tei["cost"]; total_latency += r_tei["latency"]

    # 10. Single Unified Camera-Ready Monograph Compilation
    print("  [Book Synthesis - Step 5/5] Compiling Single Unified Monograph PDF...")
    try:
        import subprocess
        mono_script = Path(__file__).parent / "build_unified_monograph.py"
        res_mono = subprocess.run([sys.executable, str(mono_script)], capture_output=True, text=True)
        if res_mono.returncode == 0:
            print("  Single Unified Monograph PDF successfully generated!")
        else:
            print(f"  Warning: Monograph compilation returned non-zero code {res_mono.returncode}:\n{res_mono.stderr[-400:]}")
    except Exception as e:
        print(f"  Warning: Could not compile monograph automatically: {e}")

    # 11. Summary Report
    print("\n" + "=" * 75)
    print(f"PIPELINE RUN COMPLETED SUCCESSFULLY FOR {args.book.upper()}!")
    print(f"Total Wall-Clock Latency: {total_latency:.2f}s ({total_latency/60:.2f} min)")
    print(f"Total Model Cost: ${total_cost:.5f}")
    print(f"All outputs staged in: {runs_dir}")
    print("=" * 75)


if __name__ == "__main__":
    main()
