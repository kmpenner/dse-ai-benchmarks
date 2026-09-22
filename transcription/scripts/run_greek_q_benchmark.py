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
import time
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
    "google/gemma-4-31b-it:free",
    "anthropic/claude-opus-4.8",
    "anthropic/claude-opus-5",
    "openai/gpt-5.5",
    "openai/gpt-5.6-sol",
    "openai/gpt-5.6-terra",
    "openai/gpt-5.6-luna",
    "openai/gpt-4o",
    "x-ai/grok-4.6",
    "moonshotai/kimi-k3",
    "qwen/qwen3.8-max",
    "qwen/qwen3-vl-235b-a22b-thinking",
    "meta/muse-spark-1.2",
    "xiaomi/mimo-v2.5"
]

SYSTEM_PROMPT = """You are an expert Greek paleographer and philologist specializing in Greek majuscule manuscripts (Codex Marchalianus / Vat. gr. 2125).

Academic Context & Purpose:
You are performing a scholarly, diplomatic transcription of an authentic 6th-century historical manuscript for academic digital humanities research. The manuscript contains ancient biblical and martyrological narratives (such as the Lives of the Prophets). Transcribe the historical text objectively, faithfully, and completely.

Task: Provide a complete diplomatic transcription of the Greek majuscule text shown in the attached high-resolution manuscript image.

Paleographic Guidance:
- The manuscript is written in authentic 6th-century majuscules on aged vellum. The carbon ink may be light, faint, or faded in places, but is extant across the column lines.
- Inspect the entire column carefully from top to bottom. Transcribe all visible majuscule letters and lines faithfully.
- Do NOT prematurely abandon faint or low-contrast lines as unreadable. Use [...] strictly where physical parchment damage, holes, or complete abrasions destroy the text.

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

# Models where reasoning tokens must be excluded or explicitly managed
# NOTE: "stealth/ox-alpha" was the internal testing name for z-ai/glm-5.3-flash
# (GLM-5.3-Flash); raw benchmark_results JSONs use the codename.
REASONING_EXCLUDED_MODELS = {
    "stealth/ox-alpha",
    "qwen/qwen3-vl-235b-a22b-thinking",
}

# Per-model timeout overrides for heavy reasoning models
MODEL_TIMEOUT_OVERRIDES = {
    "stealth/ox-alpha": 600,
    "qwen/qwen3.8-max": 600,
    "qwen/qwen3-vl-235b-a22b-thinking": 300,
}

# Models subject to strict upstream rate limiting / free preview tiers
RATE_SENSITIVE_MODELS = {
    "stealth/ox-alpha": 10,
}

def run_model_benchmark(model_name, entry, timeout=120, max_retries=3, retry_delay=15):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://stfx.ca",
        "X-Title": "SSHRC-IDG-Greek-Transcription"
    }

    user_content = []
    images = entry.get("images") or []
    if not images and entry.get("image_url"):
        images = [entry.get("image_url")]

    for img in images:
        if isinstance(img, dict):
            src = img.get("url") or img.get("path")
            desc = img.get("label", "")
        else:
            src = str(img)
            desc = ""

        if src:
            if src.startswith("http://") or src.startswith("https://"):
                data_uri = src
            else:
                data_uri = encode_image_to_data_uri(src)

            if data_uri:
                if desc:
                    user_content.append({"type": "text", "text": f"[{desc}]:"})
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": data_uri}
                })
    
    prompt_text = f"Transcribe this manuscript fragment ({entry.get('siglum', 'Q')}). Follow the system instructions strictly."
    if len(images) > 1:
        prompt_text = (
            f"Transcribe this manuscript fragment ({entry.get('siglum', '4Q530')}). "
            f"You are provided with {len(images)} complementary images: visible full-colour and infrared (IR) multi-spectral captures. "
            f"Use the infrared capture to resolve faded carbon ink strokes against darkened leather, and use the visible colour capture to identify physical holes, cracks, and surface contours. "
            f"Follow the system instructions strictly."
        )
    user_content.append({"type": "text", "text": prompt_text})

    payload = {
        "model": model_name,
        "temperature": 0.0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content}
        ]
    }

    if model_name in REASONING_EXCLUDED_MODELS:
        payload["reasoning"] = {"exclude": True}

    req_timeout = MODEL_TIMEOUT_OVERRIDES.get(model_name, timeout)

    if model_name in RATE_SENSITIVE_MODELS:
        cooldown = RATE_SENSITIVE_MODELS[model_name]
        print(f"  [Pacing] Waiting {cooldown}s cooldown for rate-sensitive model {model_name}...")
        time.sleep(cooldown)

    print(f"--> Calling {model_name} for {entry.get('page_id')} (timeout={req_timeout}s)...")
    for attempt in range(max_retries + 1):
        t0 = time.time()
        try:
            res = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=req_timeout)
            elapsed = round(time.time() - t0, 3)

            # Check for upstream 429 rate limit
            if res.status_code == 429:
                if attempt < max_retries:
                    sleep_s = retry_delay * (2 ** attempt)
                    print(f"    Rate limited (429). Retrying in {sleep_s}s (attempt {attempt + 1}/{max_retries})...")
                    time.sleep(sleep_s)
                    continue
                else:
                    res.raise_for_status()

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
                "elapsed_seconds": elapsed,
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
                "cost": usage.get("cost"),
                "raw_response": data
            }
        except Exception as e:
            elapsed = round(time.time() - t0, 3)
            if attempt < max_retries and ("429" in str(e) or "timeout" in str(e).lower() or "connection" in str(e).lower()):
                sleep_s = retry_delay * (2 ** attempt)
                print(f"    Transient error ({e}). Retrying in {sleep_s}s (attempt {attempt + 1}/{max_retries})...")
                time.sleep(sleep_s)
                continue

            print(f"    Failed ({elapsed}s): {e}")
            return {
                "model": model_name,
                "status": "ERROR",
                "elapsed_seconds": elapsed,
                "error": str(e)
            }

def main():
    parser = argparse.ArgumentParser(description="Run Greek Q Transcription Benchmarks")
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS, help="OpenRouter model IDs")
    parser.add_argument("--prompt_file", default=None,
                        help="Path to a corpus-specific system prompt "
                             "(e.g. prompts/aramaic_4q530.md). Defaults to the "
                             "built-in Greek majuscule prompt.")
    parser.add_argument("--input", default="greek_q_transcriptions.json", help="Path to transcriptions JSON")
    parser.add_argument("--output_dir", default="benchmark_results", help="Directory to save logs")
    parser.add_argument("--timeout", type=int, default=120,
                        help="Default per-request timeout in seconds.")
    parser.add_argument("--retries", type=int, default=3,
                        help="Max retries on 429 or network errors.")
    parser.add_argument("--retry_delay", type=int, default=15,
                        help="Initial retry delay in seconds for backoff.")
    args = parser.parse_args()

    global SYSTEM_PROMPT
    if args.prompt_file:
        with open(args.prompt_file, encoding="utf-8") as f:
            SYSTEM_PROMPT = f.read()
        print(f"Using system prompt from {args.prompt_file}")

    entries = load_ground_truth(args.input)
    if not entries:
        print("No ground truth entries found.")
        return

    os.makedirs(args.output_dir, exist_ok=True)
    results = []

    for entry in entries:
        status = entry.get("verification_status")
        if status != "READY_FOR_BENCHMARK":
            print(f"Skipping {entry.get('page_id')}: {status}")
            continue
        if not entry.get("image_url") and not entry.get("images"):
            print(f"Skipping {entry.get('page_id')}: no image")
            continue

        for model in args.models:
            res = run_model_benchmark(
                model,
                entry,
                timeout=args.timeout,
                max_retries=args.retries,
                retry_delay=args.retry_delay
            )
            results.append({
                "page_id": entry.get("page_id"),
                "siglum": entry.get("siglum"),
                "ground_truth": entry.get("diplomatic_ground_truth"),
                "result": res,
                "timestamp": datetime.now().isoformat()
            })

    if not results:
        print("Nothing to run.")
        return
    # Name the log after the corpus that produced it, not the Greek default.
    stem = os.path.splitext(os.path.basename(args.input))[0]
    output_file = os.path.join(
        args.output_dir, f"{stem}_results_{int(datetime.now().timestamp())}.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDone! Benchmark results written to {output_file}")

if __name__ == "__main__":
    main()
