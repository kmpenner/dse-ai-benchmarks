"""
Greek Transcription Benchmark Runner (Codex Marchalianus / Q)
SSHRC IDG Project: Generative AI in Digital Humanities Research Methodology

Supports local image files via Base64 encoding for vision LLMs (OpenRouter).
"""

import os
import json
import base64
import argparse
from datetime import datetime
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import requests

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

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

def encode_image_to_base64(image_path):
    with open(image_path, "rb") as img_file:
        encoded = base64.b64encode(img_file.read()).decode("utf-8")
    ext = os.path.splitext(image_path)[1].lower()
    mime = "image/jpeg" if ext in ['.jpg', '.jpeg'] else "image/png"
    return f"data:{mime};base64,{encoded}"

def load_ground_truth(file_path):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def run_model_benchmark(model_name, entry):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://stfx.ca",
        "X-Title": "SSHRC-IDG-Greek-Transcription"
    }

    user_content = []
    
    # Process image (local file or URL)
    local_img = entry.get("local_image_path", "")
    if local_img and os.path.exists(local_img):
        print(f"  --> Encoding local image: {os.path.basename(local_img)}")
        base64_url = encode_image_to_base64(local_img)
        user_content.append({
            "type": "image_url",
            "image_url": {"url": base64_url}
        })
    elif entry.get("image_url"):
        user_content.append({
            "type": "image_url",
            "image_url": {"url": entry["image_url"]}
        })

    prompt_text = f"Transcribe the attached manuscript page of Codex Marchalianus ({entry.get('siglum', 'Vat. gr. 2125')})."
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
        output_text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        return {
            "model": model_name,
            "status": "SUCCESS",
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
    script_dir = os.path.dirname(__file__)
    default_input = os.path.join(script_dir, "..", "data", "greek_q_transcriptions.json")
    default_output = os.path.join(script_dir, "..", "results")

    parser = argparse.ArgumentParser(description="Run Greek Q Transcription Benchmarks")
    parser.add_argument("--models", nargs="+", default=["google/gemini-2.5-pro", "anthropic/claude-3.7-sonnet"], help="OpenRouter model IDs")
    parser.add_argument("--input", default=default_input, help="Path to transcriptions JSON")
    parser.add_argument("--output_dir", default=default_output, help="Directory to save logs")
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
                "image_filename": entry.get("image_filename"),
                "diplomatic_ground_truth": entry.get("diplomatic_ground_truth"),
                "result": res,
                "timestamp": datetime.now().isoformat()
            })

    output_file = os.path.join(args.output_dir, f"greek_q_results_{int(datetime.now().timestamp())}.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDone! Benchmark results written to {output_file}")

if __name__ == "__main__":
    main()
