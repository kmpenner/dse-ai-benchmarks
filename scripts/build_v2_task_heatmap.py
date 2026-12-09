"""Per-task × per-model heatmap for editio-bench v2 / v2.1 (Gate 1 pending: not citable)."""
import csv, glob, os, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams["svg.fonttype"] = "none"
csv.field_size_limit(10**9)

KNOWLEDGE_TASKS = ["v2-q175-catalogue-k", "v2-q175-apparatus-k", "v2-q175-reception-k"]
REASONING_TASKS = [
    "v2-q175-layout-r", "v2-q175-transcribe-r", "v2-q175-reconcile-r", "v2-q175-normalize-r",
    "v2-q175-parse-r", "v2-q175-ner-r", "v2-q175-collate-r", "v2-q175-translate-r",
    "v2-q175-commentary-1_16-20-r", "v2-q175-commentary-1_21-24-r",
]
STRUCTURE_TASKS = [
    "v2-q175-catalogue-s", "v2-q175-layout-s", "v2-q175-transcribe-s", "v2-q175-reconcile-s",
    "v2-q175-normalize-s", "v2-q175-parse-s", "v2-q175-ner-s", "v2-q175-collate-s",
    "v2-q175-apparatus-s", "v2-q175-translate-s", "v2-q175-reception-s", "v2-q175-commentary-s",
]
MEMO_TASKS = ["v2-q175-memo-text", "v2-q175-memo-translation"]
TASKS_ORDER = KNOWLEDGE_TASKS + REASONING_TASKS + STRUCTURE_TASKS + MEMO_TASKS


def canon_task_id(tid: str) -> str:
    """Normalize legacy v2.0 -k reasoning task IDs to v2.1 -r IDs."""
    tid = re.sub(r"^v2[._]1-q175-", "v2-q175-", tid)
    r_cand = re.sub(r"-k$", "-r", tid)
    return r_cand if r_cand in REASONING_TASKS else tid


import argparse
from v2_suite_files import suite_files, suite_rescores, run_tag, out_name, coverage_filter

ap = argparse.ArgumentParser()
ap.add_argument("--suite", choices=["v2", "v2.1"], default="v2.1",
                help="v2 and v2.1 have different task IDs and judge panels; never pool them")
SUITE = ap.parse_args().suite

R = os.path.join(os.path.dirname(__file__), "..", "editio-bench", "results")
files = suite_files(R, SUITE)
resc = suite_rescores(R, SUITE, canon_task_id)
files = coverage_filter(files, resc, canon_task_id, n_tasks=27)
# drop runs with no scored rows (failed/empty): an all-N/A row breaks the
# row mean (nan) and the cost/latency log scale ($0.0000 / seconds)
filtered = []
for f in files:
    try:
        rs = list(csv.DictReader(open(f)))
    except Exception:
        continue
    if any((r.get("score_consensus") or "").strip() not in ("", "N/A") for r in rs):
        filtered.append(f)
files = filtered
rows, costs, tasks = {}, {}, TASKS_ORDER
for f in files:
    rs = list(csv.DictReader(open(f)))
    tag = run_tag(f)
    sc = {}; ct = {}
    for r in rs:
        cid = canon_task_id(r["benchmark"])
        try: ct[cid] = (float(r["answer_cost_usd"] or 0), float(r["answer_latency_s"] or 0))
        except ValueError: ct[cid] = (np.nan, np.nan)
        k = (r["model"], cid)
        v = resc.get(k, r["score_consensus"])
        sc[cid] = float(v) if v not in ("", None, "N/A") else np.nan
    rows[tag] = sc; costs[tag] = ct
M = np.array([[rows[m].get(t, np.nan) for t in tasks] for m in rows])
k_mean = np.nanmean(M[:, :3], axis=1)
r_mean = np.nanmean(M[:, 3:13], axis=1)
s_mean = np.nanmean(M[:, 13:25], axis=1)
ed = np.nanmean(M[:, :25], axis=1)
order = np.argsort(-ed)
M, names, ed = M[order], [list(rows)[i] for i in order], ed[order]
k_mean, r_mean, s_mean = k_mean[order], r_mean[order], s_mean[order]
fig, ax = plt.subplots(figsize=(31, 0.85 * len(names) + 3))
im = ax.imshow(M, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        c, l = costs[names[i]].get(tasks[j], (np.nan, np.nan))
        if np.isnan(M[i, j]):
            ax.text(j, i, "–", ha="center", va="center", fontsize=8); continue
        ax.text(j, i - 0.18, f"{M[i,j]:.0f}", ha="center", va="center", fontsize=9, weight="bold")
        ax.text(j, i + 0.22, f"${c:.3f}\n{l:.0f}s", ha="center", va="center", fontsize=5.5, linespacing=1.0)
ax.set_xticks(range(len(tasks)), [t.replace("v2-q175-", "") for t in tasks], rotation=60, ha="right", fontsize=8)
ax.set_yticks(
    range(len(names)),
    [f"{n}  (Ed:{e:.1f} | K:{km:.0f} R:{rm:.0f} S:{sm:.0f})"
     for n, e, km, rm, sm in zip(names, ed, k_mean, r_mean, s_mean)],
    fontsize=7.5
)
ax.axvline(2.5, color="k", lw=1.5); ax.axvline(12.5, color="k", lw=1.5); ax.axvline(24.5, color="k", lw=1.5)
ax.set_title(f"editio-bench {SUITE} — per-task consensus scores, Codex Marchalianus p. 175\n"
             "(-k Knowledge [3] | -r Reasoning [10] | -s Structure [12] | Memorization [2]; row label = 25-task Editorial + K/R/S means) — Gate 1 pending, not citable", fontsize=10)
fig.colorbar(im, ax=ax, fraction=0.02)
fig.tight_layout()
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "resac2026")
out = os.path.join(OUT_DIR, out_name("v2_task_heatmap.png", SUITE))
fig.savefig(out, dpi=130); fig.savefig(out.replace(".png", ".svg")); print(out)
for n, e in zip(names, ed): print(f"{e:6.2f} {n}")

# Unified Efficiency Loss: L = ((1-pts)/pts) * (answer cost * answer latency), whole run, lower is better.
# The free MiniMax run cost $0; price it at the paid endpoint's rate ($0.15/$0.60 per M tokens) from its
# cached token counts (55,377 prompt + 179,950 completion), so its loss is comparable. Latency stays as run.
PAID = {
    "minimax/minimax-m3.1-flash:free_none": 0.1163,
    "particle-ai/particle-1:free_none": 0.0292,
}
loss = []
for n, e in zip(names, ed):
    c = PAID.get(n) or sum(v[0] for v in costs[n].values() if not np.isnan(v[0]))
    l = sum(v[1] for v in costs[n].values() if not np.isnan(v[1]))
    pts = e / 100
    loss.append((n, e, c, l, np.inf if pts <= 0 else (1 - pts) / pts * c * l))
loss.sort(key=lambda t: t[4])
fin = [t for t in loss if np.isfinite(t[4]) and t[4] > 0]
fig, ax = plt.subplots(figsize=(11, 0.38 * len(fin) + 1.8))
y = np.arange(len(fin))[::-1]
# orange highlight = the 2026-10-27 v2 additions; meaningless on other suites
new = {"openai/gpt-6.1-terra_none", "moonshotai/kimi-k3.1-pro_none"} if SUITE == "v2" else set()
NEW_NOTE = "orange = new 2026-10-27 models — " if SUITE == "v2" else ""
ax.barh(y, [t[4] for t in fin], color=["#d97706" if t[0] in new else "#2563eb" for t in fin])
ax.set_xscale("log")
ax.set_yticks(y, [t[0] for t in fin], fontsize=8)
for yi, t in zip(y, fin):
    ax.text(t[4] * 1.08, yi, f"L={t[4]:.3g}   ({t[1]:.1f} pts, ${t[2]:.3f}, {t[3]:.0f}s)", va="center", fontsize=7)
ax.set_xlim(min(t[4] for t in fin) / 2, max(t[4] for t in fin) * 60)
ax.set_xlabel("Unified Efficiency Loss  L = ((1−pts)/pts) × cost × latency   (log scale; lower is better)")
ax.set_title(f"editio-bench {SUITE} — Unified Efficiency Loss (25-task editorial mean; whole-run answer cost and latency)\n"
             f"{NEW_NOTE}Gate 1 pending, not citable", fontsize=10)
fig.tight_layout()
lo = os.path.join(OUT_DIR, out_name("v2_loss_chart.png", SUITE))
fig.savefig(lo, dpi=130); fig.savefig(lo.replace(".png", ".svg"))
print("\nLOSS"); [print(f"{t[4]:10.3f} {t[1]:6.2f} ${t[2]:.4f} {t[3]:7.1f}s {t[0]}") for t in loss]

# Bubble chart: x = answer cost, y = answer latency (whole run), bubble area = 25-task editorial mean.
def provider(n):
    for k, p in [("claude", "Anthropic"), ("gpt", "OpenAI"), ("gemini", "Google"), ("gemma", "Google"),
                 ("flash-lite", "Google"), ("meta", "Meta"), ("kimi", "Moonshot"), ("deepseek", "DeepSeek"),
                 ("minimax", "MiniMax")]:
        if k in n: return p
    return "Other"
PCOL = {"Anthropic": "#d97706", "OpenAI": "#10b981", "Google": "#2563eb", "Meta": "#7c3aed",
        "Moonshot": "#db2777", "DeepSeek": "#0891b2", "MiniMax": "#65a30d", "Other": "#64748b"}
FLOOR = 0.003
fig, ax = plt.subplots(figsize=(14, 9.5))
size = lambda q: (q / 100) ** 3 * 2600 + 25
for p in PCOL:
    sub = [t for t in loss if provider(t[0]) == p]
    if sub:
        ax.scatter([max(t[2], FLOOR) for t in sub], [t[3] for t in sub], s=[size(t[1]) for t in sub],
                   color=PCOL[p], alpha=0.6, edgecolors="#1e293b", linewidths=0.8, label=p, zorder=3)
texts = []
for t in loss:
    if t[0] == "gemini-3.7-flash_low": continue  # identical to the none run
    lab = t[0].split("/")[-1].replace("_none", "").replace("_", " ") + f"  {t[1]:.1f}" + ("  (paid-rate est.)" if t[0] in PAID else "")
    bold = t[0] in new
    texts.append(ax.text(max(t[2], FLOOR), t[3], lab, fontsize=7.5, zorder=4,
                         weight="bold" if bold else "normal", color="#b45309" if bold else "#0f172a"))
from adjustText import adjust_text
ax.set_xscale("log"); ax.set_yscale("log")
adjust_text(texts, ax=ax, expand=(1.3, 1.6), arrowprops=dict(arrowstyle="-", color="#64748b", lw=0.5))
for q in (25, 50, 75):
    ax.scatter([], [], s=size(q), color="#94a3b8", alpha=0.6, edgecolors="#1e293b", label=f"editorial mean {q}")
lg = None
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Answer cost for the 27-task run (USD, log scale) — cheaper ←   [MiniMax free run priced at paid rates]")
ax.set_ylabel("Answer latency for the 27-task run (s, log scale) — faster ↓")
ax.set_title(f"editio-bench {SUITE} (Codex Marchalianus p. 175): cost vs latency, bubble area = 25-task editorial mean\n"
             f"{'bold ' + NEW_NOTE if NEW_NOTE else ''}Gate 1 pending, not citable", fontsize=11)
ax.grid(True, which="both", ls="--", lw=0.5, alpha=0.5)
ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8, labelspacing=1.4, borderpad=1)
fig.tight_layout()
bo = os.path.join(OUT_DIR, out_name("v2_cost_latency_bubble.png", SUITE))
fig.savefig(bo, dpi=130); fig.savefig(bo.replace(".png", ".svg"))
