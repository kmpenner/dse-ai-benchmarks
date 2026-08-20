"""
Greek Transcription Benchmark Runner (Codex Marchalianus / Q)
SSHRC IDG Project: Generative AI in Digital Humanities Research Methodology

Usage:
    python run_greek_q_benchmark.py
"""

import os
import json
import base64
import argparse
import mimetypes
from datetime import datetime
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import requests

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

DEFAULT_MODELS = [
    "google/gemini-3.1-pro-preview",
    "google/gemini-2.5-pro",
    "google/gemini-3.7-flash",
    "anthropic/claude-opus-4.8",
    "openai/gpt-5.5",
    "openai/gpt-4o",
    "qwen/qwen3-vl-235b-a22b-thinking"
]

SYSTEM_PROMPT = """You are an expert Greek paleographer and philologist specializing in Greek majuscule manuscripts (Codex Marchalianus / Vat. gr. 2125).

Academic Context & Purpose:
You are performing a scholarly, diplomatic transcription of an authentic 6th-century historical manuscript for academic digital humanities research. The manuscript contains ancient biblical and martyrological narratives (such as the Lives of the Prophets). Transcribe the historical text objectively, faithfully, and completely.

Task: Provide a diplomatic transcription of the Greek majuscule text shown in the attached high-resolution manuscript image.

Constraints:
1. Transcribe strictly the text visible on this specific manuscript page (Lives of the Prophets - Isaiah). Do NOT substitute text from other biblical books or chapters.
2. Preserve scriptio continua (do not insert spaces between words in the diplomatic layer).
3. Use lunate sigma (ϲ) where present.
4. Preserve Nomina Sacra abbreviations (e.g., ΘϹ, ΚϹ, ΙϹ, ΧϹ, ΠΡΩΝ, ΙΛΗΜ).
5. Use [...] for unreadable lacunae or damaged parchment. Do NOT fabricate missing text.
6. Provide a raw diplomatic transcription first, followed by a normalized edition (with word divisions, breathings, and accents) in a separate section.
"""

def load_ground_truth(file_path="greek_q_transcriptions.json"):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def encode_image_to_data_uri(image_path):
    if not os.path.isabs(image_path):
        candidates = [
            image_path,
            os.path.join("transcription", image_path),
            os.path.join(os.path.dirname(__file__), image_path),
            os.path.join(os.path.dirname(__file__), "transcription", image_path),
        ]
        for c in candidates:
            if os.path.exists(c):
                image_path = c
                break
    
    if not os.path.exists(image_path):
        print(f"Warning: Image file {image_path} not found.")
        return None

    mime_type, _ = mimetypes.guess_type(image_path)
    if not mime_type:
        mime_type = "image/jpeg"

    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"

def run_model_benchmark(model_name, entry):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://stfx.ca",
        "X-Title": "SSHRC-IDG-Greek-Transcription"
    }

    user_content = []
    image_src = entry.get("image_url", "")
    if image_src:
        if image_src.startswith("http://") or image_src.startswith("https://"):
            data_uri = image_src
        else:
            data_uri = encode_image_to_data_uri(image_src)

        if data_uri:
            user_content.append({
                "type": "image_url",
                "image_url": {"url": data_uri}
            })
    
    prompt_text = f"Transcribe this manuscript page ({entry.get('siglum', 'Q')}). Follow the system instructions strictly."
    user_content.append({"type": "text", "text": prompt_text})

    payload = {
        "model": model_name,
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content}
        ]
    }

    print(f"--> Calling {model_name} for {entry.get('page_id')}...")
    try:
        res = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=120)
        res.raise_for_status()
        data = res.json()
        choice = (data.get("choices") or [{}])[0]
        output_text = (choice.get("message") or {}).get("content") or ""
        finish = choice.get("finish_reason")
        choice_error = choice.get("error") or {}

        # An HTTP 200 does not mean the model answered. Content filters,
        # upstream timeouts and truncation all arrive inside a 200 response,
        # so classify from finish_reason rather than the status code.
        if choice_error or finish in ("error", "content_filter"):
            status = {"content_filter": "BLOCKED"}.get(finish, "UPSTREAM_ERROR")
        elif not output_text.strip():
            status = "EMPTY"
        elif finish == "length":
            status = "TRUNCATED"
        else:
            status = "SUCCESS"

        usage = data.get("usage", {})
        if status != "SUCCESS":
            print(f"    {status}: finish_reason={finish} "
                  f"{choice_error.get('message', '')}")
        return {
            "model": model_name,
            "status": status,
            "finish_reason": finish,
            "error": choice_error.get("message"),
            "output": output_text,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
            "raw_response": data
        }
    except Exception as e:
        print(f"    Failed: {e}")
        return {
            "model": model_name,
            "status": "ERROR",
            "error": str(e)
        }

def main():
    parser = argparse.ArgumentParser(description="Run Greek Q Transcription Benchmarks")
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS, help="OpenRouter model IDs")
    parser.add_argument("--input", default="greek_q_transcriptions.json", help="Path to transcriptions JSON")
    parser.add_argument("--output_dir", default="benchmark_results", help="Directory to save logs")
    args = parser.parse_args()

    entries = load_ground_truth(args.input)
    if not entries:
        print("No ground truth entries found.")
        return

    os.makedirs(args.output_dir, exist_ok=True)
    results = []

    for entry in entries:
        if entry.get("verification_status") == "NEEDS_DATA":
            print(f"Skipping {entry.get('page_id')}: Needs manual transcription data.")
            continue

        for model in args.models:
            res = run_model_benchmark(model, entry)
            results.append({
                "page_id": entry.get("page_id"),
                "siglum": entry.get("siglum"),
                "ground_truth": entry.get("diplomatic_ground_truth"),
                "result": res,
                "timestamp": datetime.now().isoformat()
            })

    output_file = os.path.join(args.output_dir, f"greek_q_results_{int(datetime.now().timestamp())}.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDone! Benchmark results written to {output_file}")

if __name__ == "__main__":
    main()
