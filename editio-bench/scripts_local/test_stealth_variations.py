import asyncio
import base64
import json
import time
import sys
from pathlib import Path
import httpx

EDITIO_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = EDITIO_ROOT.parent
sys.path.insert(0, str(EDITIO_ROOT))

from editio_bench.translate import OpenRouterClient
from editio_bench.phase_bench import _score

async def test_variations():
    doc = json.loads((EDITIO_ROOT / "data" / "benchmarks.json").read_text())
    rubrics = doc.get("rubrics", {})
    benches = {b["id"]: b for b in doc["benchmarks"]}
    
    tasks_to_test = ["trans-greek-marchalianus-p11", "trans-latin-vatlat629-f3v"]
    
    variations = [
        {
            "name": "Var 1: Negative-Constraint Prompt (Anti-Scratchpad)",
            "system": "You are a strict diplomatic philologist. Output ONLY the two requested transcription layers directly. Do NOT output internal notes, drafting steps, or stream-of-consciousness.",
            "prompt_suffix": "\n\nCRITICAL: Output ONLY the markdown blocks for Layer 1 and Layer 2. Begin immediately with '### (1) DIPLOMATIC LAYER'.",
            "temp": 0.0,
            "extra": None
        },
        {
            "name": "Var 2: Structured Format Anchor",
            "system": "You are a strict diplomatic philologist.",
            "prompt_suffix": "\n\nFormat your response EXACTLY as:\n### (1) DIPLOMATIC LAYER\n[lines]\n\n### (2) NORMALIZED LAYER\n[lines]",
            "temp": 0.0,
            "extra": None
        },
        {
            "name": "Var 3: Temperature 0.2 + Frequency Penalty 0.4",
            "system": "You are a strict diplomatic philologist. Output ONLY the two requested transcription layers.",
            "prompt_suffix": "\n\nBegin directly with the transcription.",
            "temp": 0.2,
            "extra": {"frequency_penalty": 0.4}
        }
    ]
    
    client = OpenRouterClient()
    scorers = ["minimax/minimax-m3", "google/gemini-3.8-flash"]
    
    async with httpx.AsyncClient(timeout=300.0) as http:
        for tid in tasks_to_test:
            bench = benches[tid]
            img_path = REPO_ROOT / bench["image_path"]
            b64_img = base64.b64encode(img_path.read_bytes()).decode("utf-8")
            
            print(f"\n=======================================================")
            print(f"TESTING TASK: {tid} ({bench['language']})")
            print(f"=======================================================")
            
            for var in variations:
                print(f"\n--- Running {var['name']} ---")
                user_text = bench["prompt"] + var["prompt_suffix"]
                msgs = [
                    {"role": "system", "content": var["system"]},
                    {"role": "user", "content": [
                        {"type": "text", "text": user_text},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}}
                    ]}
                ]
                
                t0 = time.monotonic()
                try:
                    resp = await client.chat(
                        http, "unbiased/pareto", msgs,
                        temperature=var["temp"], max_tokens=4096, extra=var["extra"]
                    )
                    lat = round(time.monotonic() - t0, 2)
                    text = (resp["choices"][0]["message"].get("content") or "").strip()
                    toks = resp.get("usage", {}).get("completion_tokens", 0)
                    print(f"Latency: {lat}s | Completion Tokens: {toks}")
                    print(f"Output Preview:\n{text[:300]}...")
                    print(f"Output Tail:\n{text[-200:]}")
                    
                    # Grade with scorers
                    rubric = rubrics.get("transcription", {})
                    sc_results = {}
                    for s in scorers:
                        _, s_val, s_err, _, _ = await _score(client, http, s, bench, text, rubric, cache=None)
                        sc_results[s] = s_val
                    print(f"Scores: Minimax={sc_results.get('minimax/minimax-m3')}, Gemini={sc_results.get('google/gemini-3.8-flash')}")
                except Exception as e:
                    print(f"ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(test_variations())
