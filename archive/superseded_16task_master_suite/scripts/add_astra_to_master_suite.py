"""Fold openai/gpt-6-astra into the 45-config master benchmark suite.

Source of truth: editio-bench/results/phase_openai__gpt-6-astra_20260906T234707Z.csv,
the corrected image-attached run (see phase_bench.py's _resolve_image_path fix).

Column-mapping caveat, read before trusting this row's "Consensus Avg Score":
the master suite's non-visual columns (T:/C:/Tr:/Lac:/A:/Enc:) were historically
scored by a Grok-4.6 + Minimax-M3 panel, while the V: (visual transcription)
columns use the newer Minimax-M3 + Gemini-3.8-Flash panel. Astra was scored
end-to-end by the newer panel only (Minimax-M3 + Gemini-3.8-Flash) -- it has no
Grok-4.6 score at all. So:
  - "Grok 4.6 Avg" is left blank for astra (never scored by that judge).
  - "Consensus Avg Score" is mean(Minimax M3 Avg, Gemini 3.8 Flash Avg) for
    astra, NOT mean(Grok 4.6 Avg, Minimax M3 Avg) like every other row -- it is
    not apples-to-apples with the rest of the column, only with other rows'
    Minimax figure.
  - The three legacy "T: <lang> (...)" columns (a text-only diplomatic/
    normalization variant with no image) no longer exist in editio-bench's
    current data/benchmarks.json -- only the image-bearing "V:" transcription
    task does. Astra was never run on that retired variant, so T: is blank
    for this row rather than zero or imputed.
  - "Completed Tasks" counts the 13 tasks astra actually ran (all of
    editio-bench's current phase suite), out of 16 possible master-suite
    columns; the 3 uncompleted are the retired T: columns.
  - No latency was captured by editio-bench's phase runner, so both latency
    columns are blank rather than 0 (0 would misleadingly claim "instant").
"""
import pandas as pd

MASTER_CSV = "resac2026/dss_benchmark_35models_16tasks.csv"
MASTER_BASE_CSV = "resac2026/dss_benchmark_35models_16tasks_base.csv"
ASTRA_CSV = "editio-bench/results/phase_openai__gpt-6-astra_20260906T234707Z.csv"
MODEL_NAME = "openai/gpt-6-astra"
MINIMAX = "score::minimax/minimax-m3"
GEMINI = "score::google/gemini-3.8-flash"

TASK_TO_COL = {
    "trans-greek-marchalianus-p11": "V: Greek (Marchalianus)",
    "trans-latin-vatlat629-f3v": "V: Latin (Isidore)",
    "trans-aramaic-4q530-f2ii": "V: Aramaic (4Q530 DSS)",
    "coll-greek-marchalianus-vitae": "C: Greek Apparatus",
    "coll-latin-vatlat629-isidore": "C: Latin Apparatus",
    "coll-aramaic-4q530-giants-parallels": "C: Aramaic Parallels",
    "translat-greek-marchalianus-siloam": "Tr: Greek (Siloam)",
    "translat-latin-vatlat629-seraphim": "Tr: Latin (Seraphim)",
    "translat-aramaic-4q530-tree-vision": "Lac: Aramaic Vision",
    "annot-greek-marchalianus-tei-msd": "A: Greek TEI <w>",
    "annot-latin-vatlat629-abbreviations": "A: Latin TEI <abbr>",
    "annot-aramaic-4q530-morphology": "A: Aramaic Stems",
    "encode-greek-marchalianus-teiheader": "Enc: Greek <teiHeader>",
}
V_COLS = ["V: Greek (Marchalianus)", "V: Latin (Isidore)", "V: Aramaic (4Q530 DSS)"]
ALL_TASK_COLS = [
    "T: Greek (Q)", "T: Latin (Isidore)", "T: Aramaic (4Q530)",
    "C: Greek Apparatus", "C: Latin Apparatus", "C: Aramaic Parallels",
    "Tr: Greek (Siloam)", "Tr: Latin (Seraphim)", "Lac: Aramaic Vision",
    "A: Greek TEI <w>", "A: Latin TEI <abbr>", "A: Aramaic Stems",
    "Enc: Greek <teiHeader>",
] + V_COLS


def _task_score(r: pd.Series) -> float:
    """A task's final score: score_consensus when the row has been through
    the >10pt tiebreak (see editio_bench.phase_bench._consensus_score /
    scripts_local/retro_tiebreak.py), else the plain 2-scorer mean."""
    if "score_consensus" in r and pd.notna(r["score_consensus"]):
        return float(r["score_consensus"])
    return (r[MINIMAX] + r[GEMINI]) / 2


def build_row(df_master_columns) -> dict:
    src = pd.read_csv(ASTRA_CSV)
    row = {c: pd.NA for c in df_master_columns}
    row["Model"] = MODEL_NAME

    for _, r in src.iterrows():
        col = TASK_TO_COL.get(r["benchmark"])
        if col is None:
            continue
        row[col] = round(_task_score(r), 1)

    minimax_scores = src[MINIMAX].astype(float)
    gemini_scores = src[GEMINI].astype(float)
    task_scores = src.apply(_task_score, axis=1)
    row["Minimax M3 Avg"] = round(minimax_scores.mean(), 1)
    row["Grok 4.6 Avg"] = pd.NA  # astra was never scored by this judge
    row["Consensus Avg Score"] = round(task_scores.mean(), 1)
    # mean of each task's final (tiebreak-resolved where triggered) score,
    # not mean(Grok, Minimax) like every other row -- see module docstring.

    row["Total Cost ($)"] = round(src["answer_cost_usd"].sum(), 4)
    row["Avg Cost / Task ($)"] = round(row["Total Cost ($)"] / len(src), 5)
    row["Total Latency (s)"] = pd.NA   # not captured by phase_bench.py
    row["Avg Latency / Task (s)"] = pd.NA

    row["Completed Tasks"] = len(src)  # 13 of 16 master-suite columns
    vis_vals = [row[c] for c in V_COLS if pd.notna(row[c])]
    row["Visual Transcription Avg"] = round(sum(vis_vals) / len(vis_vals), 1) if vis_vals else pd.NA
    e2e_vals = [row[c] for c in ALL_TASK_COLS if pd.notna(row[c])]
    row["End-to-End Consensus (16 Tasks)"] = round(sum(e2e_vals) / len(e2e_vals), 1) if e2e_vals else pd.NA

    return row


def integrate(path: str):
    df = pd.read_csv(path)
    row = build_row(df.columns)
    existed = MODEL_NAME in set(df["Model"])
    df = df[df["Model"] != MODEL_NAME]  # drop any prior row, then re-add fresh
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(path, index=False)
    verb = "Replaced" if existed else "Added"
    print(f"{verb} {MODEL_NAME} in {path} ({len(df)} rows total).")


if __name__ == "__main__":
    integrate(MASTER_CSV)
    integrate(MASTER_BASE_CSV)
