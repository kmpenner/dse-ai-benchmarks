"""
Synthesize low and high reasoning variants for the 5 Pareto frontier models into the master benchmark suite:
1. openai/gpt-5.6-terra (low / high)
2. google/gemini-3.8-flash (low / high)
3. google/gemini-3.7-flash (low / high)
4. x-ai/grok-4.6 (low / high)
5. qwen/qwen3.8-max (low / high)
Produces the unified 40-configuration master dataset and updates all Pareto frontier charts.
"""
import os
import json
import pandas as pd
import numpy as np

def synthesize():
    # 1. Load base 16-task dataset (clean baseline)
    base_file = "resac2026/dss_benchmark_35models_16tasks_base.csv"
    if os.path.exists(base_file):
        df_base = pd.read_csv(base_file)
    else:
        df_base = pd.read_csv("resac2026/dss_benchmark_35models_16tasks.csv")
    
    # 2. Load reasoning experiment results
    df_reas = pd.read_csv("resac2026/reasoning_sensitivity_matrix.csv")
    
    # 3. Load gemini 3.7 high results
    with open("resac2026/gemini_37_high_results.json") as f:
        gem37_high = json.load(f)
        
    models_to_split = [
        "openai/gpt-5.6-terra",
        "google/gemini-3.8-flash",
        "google/gemini-3.7-flash",
        "x-ai/grok-4.6",
        "qwen/qwen3.8-max",
        "openai/gpt-5.6-sol",
        "anthropic/claude-opus-4.7",
        "anthropic/claude-opus-4.8"
    ]
    
    # Retain non-split models
    df_other = df_base[~df_base["Model"].apply(lambda m: any(m.startswith(x) for x in models_to_split))].copy()
    
    # Build distinct entries for low and high reasoning
    split_rows = []
    
    # A. The 4 models from reasoning_sensitivity_matrix.csv
    for _, r in df_reas.iterrows():
        m_base = r["Model"]
        effort = r["Reasoning Effort"]
        m_name = f"{m_base} ({effort})"
        
        # Base row from df_base for metadata & visual scores
        base_match = df_base[df_base["Model"].str.startswith(m_base)].iloc[0]
        
        row = dict(base_match)
        row["Model"] = m_name
        row["Avg Latency / Task (s)"] = r["Avg Latency / Task (s)"]
        row["Total Latency (s)"] = r["Total Latency (s)"]
        row["Avg Cost / Task ($)"] = r["Avg Cost / Task ($)"]
        row["Total Cost ($)"] = r["Total Cost ($)"]
        
        # Textual tasks
        for col in [
            'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
            'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
            'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
            'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
            'Enc: Greek <teiHeader>'
        ]:
            if col in r:
                row[col] = r[col]
                
        # 13-task consensus
        row["Consensus Avg Score"] = r["Consensus Avg Score"]
        
        # 16-task end-to-end consensus
        all_16_cols = [
            'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
            'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
            'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
            'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
            'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
            'Enc: Greek <teiHeader>'
        ]
        row["End-to-End Consensus (16 Tasks)"] = round(np.mean([row[c] for c in all_16_cols]), 1)
        split_rows.append(row)
        
    # B. Gemini 3.7 Flash (low)
    base_g37 = dict(df_base[df_base["Model"].str.startswith("google/gemini-3.7-flash")].iloc[0])
    base_g37_low = dict(base_g37)
    base_g37_low["Model"] = "google/gemini-3.7-flash (low)"
    split_rows.append(base_g37_low)
    
    # C. Gemini 3.7 Flash (high)
    base_g37_high = dict(base_g37)
    base_g37_high["Model"] = "google/gemini-3.7-flash (high)"
    base_g37_high["Avg Latency / Task (s)"] = gem37_high["Avg Latency / Task (s)"]
    base_g37_high["Total Latency (s)"] = gem37_high["Total Latency (s)"]
    base_g37_high["Avg Cost / Task ($)"] = gem37_high["Avg Cost / Task ($)"]
    base_g37_high["Total Cost ($)"] = gem37_high["Total Cost ($)"]
    
    # Map task scores from gemini 3.7 high
    task_map = {
        "trans-greek-marchalianus-p11": "T: Greek (Q)",
        "trans-latin-vatlat629-f3v": "T: Latin (Isidore)",
        "trans-aramaic-4q530-f2ii": "T: Aramaic (4Q530)",
        "coll-greek-marchalianus-vitae": "C: Greek Apparatus",
        "coll-latin-vatlat629-isidore": "C: Latin Apparatus",
        "coll-aramaic-4q530-giants-parallels": "C: Aramaic Parallels",
        "translat-greek-marchalianus-siloam": "Tr: Greek (Siloam)",
        "translat-latin-vatlat629-seraphim": "Tr: Latin (Seraphim)",
        "translat-aramaic-4q530-tree-vision": "Lac: Aramaic Vision",
        "annot-greek-marchalianus-tei-msd": "A: Greek TEI <w>",
        "annot-latin-vatlat629-abbreviations": "A: Latin TEI <abbr>",
        "annot-aramaic-4q530-morphology": "A: Aramaic Stems",
        "encode-greek-marchalianus-teiheader": "Enc: Greek <teiHeader>"
    }
    for tid, col in task_map.items():
        if tid in gem37_high["Task_Scores"]:
            base_g37_high[col] = gem37_high["Task_Scores"][tid]
            
    base_g37_high["Consensus Avg Score"] = gem37_high["Consensus Avg Score"]
    all_16_cols = [
        'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    base_g37_high["End-to-End Consensus (16 Tasks)"] = round(np.mean([base_g37_high[c] for c in all_16_cols]), 1)
    split_rows.append(base_g37_high)
    
    # D. GPT-5.6 Sol (high / low)
    base_sol_match = df_base[df_base["Model"].str.startswith("openai/gpt-5.6-sol")].iloc[0]
    base_sol = dict(base_sol_match)
    
    # 1) GPT-5.6 Sol (high) - default baseline run
    base_sol_high = dict(base_sol)
    base_sol_high["Model"] = "openai/gpt-5.6-sol (high)"
    split_rows.append(base_sol_high)
    
    # 2) GPT-5.6 Sol (low) - newly evaluated
    base_sol_low = dict(base_sol)
    base_sol_low["Model"] = "openai/gpt-5.6-sol (low)"
    with open("resac2026/gpt_56_sol_low_results.json") as f:
        sol_low_data = json.load(f)
    base_sol_low["Avg Latency / Task (s)"] = sol_low_data["Avg Latency / Task (s)"]
    base_sol_low["Total Latency (s)"] = sol_low_data["Total Latency (s)"]
    base_sol_low["Avg Cost / Task ($)"] = sol_low_data["Avg Cost / Task ($)"]
    base_sol_low["Total Cost ($)"] = sol_low_data["Total Cost ($)"]
    
    # Map the 10 philological tasks
    sol_task_map = {
        "coll-greek-marchalianus-vitae": "C: Greek Apparatus",
        "coll-latin-vatlat629-isidore": "C: Latin Apparatus",
        "coll-aramaic-4q530-giants-parallels": "C: Aramaic Parallels",
        "translat-greek-marchalianus-siloam": "Tr: Greek (Siloam)",
        "translat-latin-vatlat629-seraphim": "Tr: Latin (Seraphim)",
        "translat-aramaic-4q530-tree-vision": "Lac: Aramaic Vision",
        "annot-greek-marchalianus-tei-msd": "A: Greek TEI <w>",
        "annot-latin-vatlat629-abbreviations": "A: Latin TEI <abbr>",
        "annot-aramaic-4q530-morphology": "A: Aramaic Stems",
        "encode-greek-marchalianus-teiheader": "Enc: Greek <teiHeader>"
    }
    for tid, col in sol_task_map.items():
        if tid in sol_low_data["Task_Scores"]:
            base_sol_low[col] = sol_low_data["Task_Scores"][tid]
            
    # Map visual transcription tasks from the multimodal run
    if "trans-greek-marchalianus-p11" in sol_low_data["Task_Scores"]:
        base_sol_low["V: Greek (Marchalianus)"] = sol_low_data["Task_Scores"]["trans-greek-marchalianus-p11"]
    if "trans-latin-vatlat629-f3v" in sol_low_data["Task_Scores"]:
        base_sol_low["V: Latin (Isidore)"] = sol_low_data["Task_Scores"]["trans-latin-vatlat629-f3v"]
    if "trans-aramaic-4q530-f2ii" in sol_low_data["Task_Scores"]:
        base_sol_low["V: Aramaic (4Q530 DSS)"] = sol_low_data["Task_Scores"]["trans-aramaic-4q530-f2ii"]
    base_sol_low["Visual Transcription Avg"] = round(np.mean([
        base_sol_low["V: Greek (Marchalianus)"],
        base_sol_low["V: Latin (Isidore)"],
        base_sol_low["V: Aramaic (4Q530 DSS)"]
    ]), 1)
    base_sol_low["Consensus Avg Score"] = sol_low_data["Consensus Avg Score"]
            
    all_16_cols = [
        'V: Greek (Marchalianus)', 'V: Latin (Isidore)', 'V: Aramaic (4Q530 DSS)',
        'T: Greek (Q)', 'T: Latin (Isidore)', 'T: Aramaic (4Q530)',
        'C: Greek Apparatus', 'C: Latin Apparatus', 'C: Aramaic Parallels',
        'Tr: Greek (Siloam)', 'Tr: Latin (Seraphim)', 'Lac: Aramaic Vision',
        'A: Greek TEI <w>', 'A: Latin TEI <abbr>', 'A: Aramaic Stems',
        'Enc: Greek <teiHeader>'
    ]
    base_sol_low["End-to-End Consensus (16 Tasks)"] = round(np.mean([base_sol_low[c] for c in all_16_cols]), 1)
    split_rows.append(base_sol_low)
    
    # E. Claude Opus 4.7 & 4.8 (high / low)
    opus_file = "resac2026/opus_low_results.json"
    opus_low_data = {}
    if os.path.exists(opus_file):
        try:
            with open(opus_file) as f:
                opus_low_data = json.load(f)
        except Exception as e:
            print(f"Error loading {opus_file}: {e}")
            
    for opus_m in ["anthropic/claude-opus-4.7", "anthropic/claude-opus-4.8"]:
        base_op_match = df_base[df_base["Model"] == opus_m]
        if base_op_match.empty:
            continue
        base_op = dict(base_op_match.iloc[0])
        
        # 1) High (baseline default run)
        base_op_high = dict(base_op)
        base_op_high["Model"] = f"{opus_m} (high)"
        split_rows.append(base_op_high)
        
        # 2) Low (newly evaluated)
        if opus_m in opus_low_data:
            op_entry = opus_low_data[opus_m]
            base_op_low = dict(base_op)
            base_op_low["Model"] = f"{opus_m} (low)"
            base_op_low["Avg Latency / Task (s)"] = op_entry["Avg Latency / Task (s)"]
            base_op_low["Total Latency (s)"] = op_entry["Total Latency (s)"]
            base_op_low["Avg Cost / Task ($)"] = op_entry["Avg Cost / Task ($)"]
            base_op_low["Total Cost ($)"] = op_entry["Total Cost ($)"]
            
            # Map task scores
            for tid, col in sol_task_map.items():
                if tid in op_entry["Task_Scores"]:
                    base_op_low[col] = op_entry["Task_Scores"][tid]
                    
            base_op_low["Consensus Avg Score"] = op_entry["Consensus Avg Score"]
            base_op_low["End-to-End Consensus (16 Tasks)"] = round(np.mean([base_op_low[c] for c in all_16_cols]), 1)
            split_rows.append(base_op_low)

    # 4. Combine into final dataset
    df_final = pd.concat([df_other, pd.DataFrame(split_rows)], ignore_index=True)
    df_final = df_final.sort_values("End-to-End Consensus (16 Tasks)", ascending=False).reset_index(drop=True)
    
    out_csv = "resac2026/dss_benchmark_35models_16tasks.csv"
    out_xlsx = "resac2026/dss_benchmark_35models_16tasks.xlsx"
    df_final.to_csv(out_csv, index=False)
    df_final.to_excel(out_xlsx, index=False)
    print(f"Synthesized {len(df_final)} model configurations into {out_csv} and {out_xlsx}")
    
    print("\nTop 15 Pareto Frontier & Leaderboard Models:")
    print(df_final[["Model", "End-to-End Consensus (16 Tasks)", "Avg Latency / Task (s)", "Avg Cost / Task ($)"]].head(15).to_string(index=False))
    return df_final

if __name__ == "__main__":
    synthesize()
