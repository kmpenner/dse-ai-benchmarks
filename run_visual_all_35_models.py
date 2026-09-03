"""
Evaluate all 35 models on the 3 Multimodal Visual Transcription tasks:
1. Greek: Codex Marchalianus p. 11 (resac2026/crop_greek_marchalianus_p11_lines1_4.jpg)
2. Latin: Vat. lat. 629 f. 3v (resac2026/crop_latin_vatlat629_f3v_lines1_4.jpg)
3. Aramaic: 4Q530 Frag. 6 (raw/images/4Q530_thumbs/img08.jpg)
Save complete 35-model visual results and build the 16-task master dataset.
"""
import os
import asyncio
import httpx
import pandas as pd
from pathlib import Path
from dss_bench.translate import OpenRouterClient
from dss_bench.phase_bench import _answer, _score, load_benchmarks, Cache

TASK_IDS = [
    "trans-greek-marchalianus-p11",
    "trans-latin-vatlat629-f3v",
    "trans-aramaic-4q530-f2ii"
]

TASK_COL_MAP = {
    "trans-greek-marchalianus-p11": "V: Greek (Marchalianus)",
    "trans-latin-vatlat629-f3v": "V: Latin (Isidore)",
    "trans-aramaic-4q530-f2ii": "V: Aramaic (4Q530 DSS)"
}

async def run_all_35_visual():
    doc = load_benchmarks(Path("dss-benchmark-merged/data/benchmarks.json"))
    benchmarks = [b for b in doc["benchmarks"] if b["id"] in TASK_IDS]
    rubric = doc.get("rubrics", {}).get("transcription", {})
    
    csv_13 = "resac2026/dss_benchmark_31models_13tasks.csv"
    df_main = pd.read_csv(csv_13)
    all_models = list(df_main["Model"])
    
    client = OpenRouterClient()
    cache = Cache(Path(".dss_cache_visual_suite.sqlite"))
    scorers = ["minimax/minimax-m3", "deepseek/deepseek-v4-flash"]
    
    sem = asyncio.Semaphore(4)
    
    async def process_model(model: str, http: httpx.AsyncClient):
        async with sem:
            row = {"Model": model}
            scores = []
            
            for b in benchmarks:
                bid = b["id"]
                col = TASK_COL_MAP[bid]
                text, cost, _, err = await _answer(
                    client, http, model, b["prompt"], cache,
                    temperature=0.0, image_path=b.get("image_path")
                )
                
                if text and not text.startswith("ERROR:"):
                    t_scores = []
                    for s in scorers:
                        sc, raw, sc_cost, _ = await _score(client, http, s, b, text, rubric, cache)
                        if sc is not None:
                            t_scores.append(sc)
                    m_score = sum(t_scores) / len(t_scores) if t_scores else 0.0
                else:
                    m_score = 0.0
                    
                row[col] = round(m_score, 1)
                scores.append(m_score)
                print(f"  {model:32s} | {col:25s}: {m_score:5.1f}")
                
            row["Visual Transcription Avg"] = round(sum(scores) / len(scores), 1) if scores else 0.0
            print(f"[DONE] {model:32s} | Visual Avg: {row['Visual Transcription Avg']:5.1f}")
            return row

    timeout = httpx.Timeout(120.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as http:
        tasks = [process_model(m, http) for m in all_models]
        results = await asyncio.gather(*tasks)
        
    df_vis = pd.DataFrame(results)
    df_vis.to_csv("resac2026/visual_transcription_results_all35.csv", index=False)
    
    # Merge into 16-task master dataset
    df_16 = df_main.merge(df_vis, on="Model")
    
    # Calculate 16-task consensus
    all_16_cols = [
        'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    df_16["End-to-End Consensus (16 Tasks)"] = df_16[all_16_cols].mean(axis=1).round(1)
    df_16 = df_16.sort_values("End-to-End Consensus (16 Tasks)", ascending=False).reset_index(drop=True)
    
    out_16_csv = "resac2026/dss_benchmark_35models_16tasks.csv"
    out_16_xlsx = "resac2026/dss_benchmark_35models_16tasks.xlsx"
    df_16.to_csv(out_16_csv, index=False)
    df_16.to_excel(out_16_xlsx, index=False)
    print(f"\nSaved 16-task master dataset to {out_16_csv} and {out_16_xlsx}")

if __name__ == "__main__":
    asyncio.run(run_all_35_visual())
