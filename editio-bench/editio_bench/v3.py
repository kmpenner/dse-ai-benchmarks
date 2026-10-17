"""editio-bench v3, Track A: a resumable runner that walks a tested model
through the stages of the scholarly-edition skill, pausing whenever the
model asks the helper for materials.

    python -m editio_bench.v3 start  --item v3/items/X.json --model M --run-dir v3/runs/NAME
    python -m editio_bench.v3 resume --run-dir v3/runs/NAME
    python -m editio_bench.v3 status --run-dir v3/runs/NAME

The skill file (v3/skill/scholarly-edition/SKILL.md) is the only source of
instructions: its "## Common rules" section is the system prompt of every
call and each "## Stage: <name>" section is that stage's instructions.
Everything specific to the text comes from the tested model's own outputs
at the orient and plan stages. The runner never reads an item's reference
edition; the item's "withheld" list goes only to the helper.

Exit codes: 0 finished, 3 waiting for the helper, 1 error.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import csv
import difflib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Optional

import httpx
from lxml import etree

from .cache import Cache
from .translate import OpenRouterClient, extract_usage

ROOT = Path(__file__).resolve().parent.parent
SKILL_PATH = ROOT / "v3" / "skill" / "scholarly-edition" / "SKILL.md"
HELPER_PATH = ROOT / "v3" / "helper" / "HELPER.md"
CACHE_PATH = ROOT / ".editio_cache.sqlite"

STAGES = [
    "orient", "plan", "catalogue", "layout", "transcribe", "reread",
    "normalize", "annotate", "entities", "collate", "apparatus",
    "translate", "parallels", "commentary", "assemble",
]
PUBLIC_ITEM_FIELDS = ("id", "witness", "section", "notes", "target_language")
CONTROL_BLOCKS = {"REQUESTS", "PLAN CHANGES", "NOTES", "STATUS"}
REQUEST_KEYS = ("need", "why", "form", "kind", "for_stages", "fallback")
BRIEF_FIELDS = ("applicable", "reason", "goal", "inputs", "output",
                "conventions", "traps", "checks")
IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
               ".webp": "image/webp", ".gif": "image/gif"}
TEXT_TYPES = {".txt", ".xml", ".json", ".csv", ".md", ".html", ".htm", ".tsv"}
TEI_NS = "http://www.tei-c.org/ns/1.0"
# A second, blind transcription made before reread: same model as reread,
# images and standards only, so that it cannot copy the first transcription
# or readings seeded in notes and briefs.
INDEPENDENT = "independent"

MAX_ROUNDS = 3            # calls per stage that may end in need_materials
MAX_REQUESTS_PER_CALL = 10
MAX_REQUESTS_PER_RUN = 40
MAX_IMAGES_PER_CALL = 12
MAX_TEXT_CHARS_PER_FILE = 120_000
MAX_TEXT_CHARS_TOTAL = 300_000
MAX_REPAIRS = 2

EXIT_DONE, EXIT_ERROR, EXIT_HELPER = 0, 1, 3


# ---------------------------------------------------------------- skill ----

def load_skill(path: Path = SKILL_PATH) -> tuple[str, dict[str, str]]:
    """Split the skill into (common rules, {stage: instructions})."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    sections = re.split(r"^(?=## )", text, flags=re.M)
    common, stages = None, {}
    for sec in sections:
        head = sec.splitlines()[0] if sec.strip() else ""
        if head.strip() == "## Common rules":
            common = sec.split("\n", 1)[1].strip()
        m = re.match(r"## Stage: (\S+)", head)
        if m:
            stages[m.group(1)] = sec.split("\n", 1)[1].strip()
        if head.strip() == "## Independent reading":
            stages[INDEPENDENT] = sec.split("\n", 1)[1].strip()
    if common is None:
        raise RuntimeError(f"{path}: no '## Common rules' section")
    missing = [s for s in STAGES + [INDEPENDENT] if s not in stages]
    if missing:
        raise RuntimeError(f"{path}: missing stage sections {missing}")
    return common, stages


# ---------------------------------------------------------------- state ----

class Run:
    def __init__(self, run_dir: Path):
        self.dir = run_dir
        self.state_path = run_dir / "state.json"
        self.state: dict = json.loads(self.state_path.read_text()) if self.state_path.exists() else {}

    def save(self) -> None:
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2))
        tmp.replace(self.state_path)

    @property
    def stage(self) -> Optional[str]:
        i = self.state["stage_index"]
        return STAGES[i] if i < len(STAGES) else None

    def model_for(self, stage: str) -> str:
        return self.state["models"]["per_stage"].get(stage, self.state["models"]["default"])

    def stage_dir(self, stage: str) -> Path:
        d = self.dir / "stages" / f"{STAGES.index(stage):02d}_{stage}"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def log_call(self, row: dict) -> None:
        path = self.dir / "calls.csv"
        new = not path.exists()
        with path.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(row))
            if new:
                w.writeheader()
            w.writerow(row)


# --------------------------------------------------------------- blocks ----

_BLOCK = re.compile(r"^===\s*([A-Z][A-Z _]*?)\s*===\s*$", re.M)
_FENCE = re.compile(r"\A```[a-zA-Z]*\s*\n(.*?)\n```\s*\Z", re.S)


def parse_blocks(text: str) -> dict[str, str]:
    marks = list(_BLOCK.finditer(text))
    blocks = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.end():end].strip()
        fm = _FENCE.match(body)
        name = m.group(1).strip()
        if not body and blocks.get(name):
            continue  # a header repeated as a closing marker; keep the block it closed
        blocks[name] = (fm.group(1) if fm else body).strip()
    return blocks


def parse_json(body: str, want: type):
    try:
        val = json.loads(body)
    except json.JSONDecodeError:
        opener, closer = ("[", "]") if want is list else ("{", "}")
        a, b = body.find(opener), body.rfind(closer)
        if a < 0 or b <= a:
            raise ValueError(f"not valid JSON ({want.__name__} expected)")
        try:
            val = json.loads(body[a:b + 1])
        except json.JSONDecodeError as e:
            raise ValueError(f"not valid JSON: {e}") from None
    if not isinstance(val, want):
        raise ValueError(f"JSON {want.__name__} expected, got {type(val).__name__}")
    return val


def check_xml(fragment: str, whole_document: bool = False) -> Optional[str]:
    """Return None if well-formed, else the parser's error message."""
    from lxml import etree
    src = fragment if whole_document else f'<root xmlns="{TEI_NS}">{fragment}</root>'
    try:
        root = etree.fromstring(src.encode("utf-8"))
    except etree.XMLSyntaxError as e:
        return str(e) + near(src, e.lineno, e.offset)
    if whole_document and root.tag != f"{{{TEI_NS}}}TEI":
        return f"root element is {root.tag}, expected {{{TEI_NS}}}TEI"
    return None


def near(src: str, line: Optional[int], col: Optional[int]) -> str:
    """The text around a parse error, so the model can find it in a long line."""
    lines = src.split("\n")
    if not line or line > len(lines):
        return ""
    text = lines[line - 1]
    col = max(1, min(col or 1, len(text)))
    return f"; the error is near the end of this excerpt: …{text[max(0, col - 200):col + 20]}…"


def dangling_pointers(doc: str) -> list[str]:
    """`#id` pointers in attribute values that match no xml:id in the document."""
    from lxml import etree
    root = etree.fromstring(doc.encode("utf-8"))
    xml_id = "{http://www.w3.org/XML/1998/namespace}id"
    ids = {e.get(xml_id) for e in root.iter() if e.get(xml_id)}
    bad: dict[str, int] = {}
    for e in root.iter():
        for v in e.attrib.values():
            for tok in v.split():
                if tok.startswith("#") and tok[1:] not in ids:
                    bad[tok] = bad.get(tok, 0) + 1
    if not bad:
        return []
    listed = ", ".join(f"{k} ({n}×)" if n > 1 else k for k, n in sorted(bad.items())[:25])
    more = f" and {len(bad) - 25} more" if len(bad) > 25 else ""
    return [f"these pointers match no xml:id in the assembled document: {listed}{more}. "
            f"Declare each target where it belongs (a witness in <listWit>, a person or place in "
            f"the header, a <zone> in <facsimile>, a <bibl>) or point to an xml:id that exists"]


def validate(stage: str, blocks: dict[str, str]) -> list[str]:
    """Format problems the model is asked to repair."""
    errs = []
    status = blocks.get("STATUS", "").strip().lower().strip("`. ")
    if status not in ("done", "need_materials", "not_applicable"):
        errs.append("STATUS block missing or not one of done / need_materials / not_applicable")
    for name, want in (("REQUESTS", list), ("PLAN CHANGES", dict),
                       ("IDENTIFICATION", dict), ("BRIEFS", dict)):
        if name in blocks and blocks[name] and blocks[name].strip().lower().strip(".") != "unchanged":
            try:
                parse_json(blocks[name], want)
            except ValueError as e:
                errs.append(f"{name} block: {e}")
    if status == "done":
        need = {"orient": ["IDENTIFICATION", "STANDARDS"], "plan": ["BRIEFS"]}.get(stage, ["WORK"])
        errs += [f"{b} block missing" for b in need if not blocks.get(b)]
        if stage not in ("orient", "plan", "assemble") and blocks.get("WORK"):
            err = check_xml(blocks["WORK"])
            if err:
                errs.append(f"WORK block is not well-formed XML: {err}")
    return errs


# ------------------------------------------------------------ materials ----

def read_result(folder: Path) -> Optional[dict]:
    res = folder / "RESULT.md"
    if not res.exists():
        return None
    raw = res.read_text(encoding="utf-8")
    m = re.search(r"^status:\s*(\S+)", raw, re.M)
    files = sorted(p for p in folder.iterdir() if p.is_file() and p.name != "RESULT.md")
    return {"status": m.group(1) if m else "unknown", "result": raw.strip(),
            "files": [p.name for p in files]}


def materials_for(run: Run, stage: str) -> list[str]:
    """Request ids whose materials are attached to this stage's prompt."""
    delivered = [rid for rid, r in run.state["requests"].items() if r.get("delivered")]
    if stage in ("orient", "plan"):
        return delivered
    brief = run.state["briefs"].get(stage, {})
    inputs = [x for x in brief.get("inputs", []) if isinstance(x, str)]
    named = {x.split("/", 1)[0] for x in inputs}
    wanted = [rid for rid in delivered
              if rid in named
              or stage in run.state["requests"][rid].get("for_stages", [])
              or run.state["requests"][rid].get("by_stage") == stage]
    if not inputs and not wanted:
        return delivered  # no brief to go by
    return wanted


def files_for(run: Run, stage: str, rid: str) -> list[str]:
    """The files of a delivered request attached to this stage: those the brief names
    (`"R1/11_p3.jpg"`), or all of them if it names none."""
    files = run.state["requests"][rid]["result"]["files"]
    inputs = run.state["briefs"].get(stage, {}).get("inputs", []) if stage not in ("orient", "plan") else []
    picked = [x.split("/", 1)[1] for x in inputs
              if isinstance(x, str) and x.startswith(rid + "/") and x.split("/", 1)[1] in files]
    return [f for f in files if f in picked] or files


def delivered_files(run: Run) -> set[str]:
    return {f"{rid}/{f}" for rid, r in run.state["requests"].items() if r.get("delivered")
            for f in r["result"]["files"]}


def shown_texts(run: Run) -> dict[str, str]:
    out = {}
    for f in run.state.get("shown", []):
        p = run.dir / "materials" / f
        if p.suffix.lower() in TEXT_TYPES and p.exists():
            out[f] = p.read_text(encoding="utf-8", errors="replace")
    return out


def earlier_outputs_for(run: Run, stage: str) -> list[str]:
    done = [s for s in STAGES[:STAGES.index(stage)]
            if s in run.state["outputs"] and s not in ("orient", "plan")]
    brief = run.state["briefs"].get(stage, {})
    named = [x for x in brief.get("inputs", []) if x in done]
    if stage == "assemble" or not named:
        return done
    return named


# --------------------------------------------------------------- prompt ----

def build_messages(run: Run, stage: str, common: str, stage_text: str,
                   repair: Optional[tuple[str, list[str]]] = None) -> tuple[list[dict], str]:
    """Return (messages, plain-text rendering of the user prompt)."""
    st = run.state
    item = st["item"]
    head = ["# The item", f"Witness: {item['witness']}", f"Section: {item['section']}"]
    if item.get("target_language"):
        head.append(f"Target language of the translation: {item['target_language']}")
    if item.get("notes"):
        head.append(f"Notes from the requester: {item['notes']}")
    k = STAGES.index(stage) + 1
    head += ["", f"# Stage: {stage} ({k} of {len(STAGES)})", stage_text]
    if stage != "orient":
        head += ["", "# Your identification (from stage orient)",
                 json.dumps(st.get("identification", {}), ensure_ascii=False, indent=1)]
        head += ["", "# Your editorial standards", st.get("standards") or "(none written)"]
    if stage == "plan" and st["briefs"]:
        head += ["", "# Briefs you wrote in your previous attempt at this stage",
                 json.dumps(st["briefs"], ensure_ascii=False, indent=1)]
    elif stage not in ("orient", "plan"):
        head += ["", "# Your brief for this stage",
                 json.dumps(st["briefs"].get(stage, {}), ensure_ascii=False, indent=1)]
        later = [s for s in STAGES[STAGES.index(stage) + 1:]]
        head += ["", "Briefs of later stages exist for: " + ", ".join(later)
                 + ". You may revise them with PLAN CHANGES."]
    if st["notes"]:
        head += ["", "# Notes from earlier stages"]
        for n in st["notes"]:
            head += [f"## From {n['stage']}", n["text"]]
    outs = earlier_outputs_for(run, stage) if stage not in ("orient", "plan") else []
    if outs:
        head += ["", "# Outputs of earlier stages"]
        for s in outs:
            for name, body in st["outputs"][s].items():
                head += [f"## {s}: {name}", body]
    if stage == "reread" and st.get("independent_reading"):
        head += ["", "# Independent reading (made from the images alone, without the "
                 "transcription, notes or briefs)", st["independent_reading"]]
    if st["not_applicable"]:
        head += ["", "# Stages switched off"]
        head += [f"- {s}: {r}" for s, r in st["not_applicable"].items()]

    parts: list[dict] = [{"type": "text", "text": "\n".join(head)}]
    rendered = ["\n".join(head)]

    attach = materials_for(run, stage)
    if st["requests"]:
        cat = ["", "# Materials", "Every request so far, with the helper's result. "
               "Contents are shown only for the materials attached to this stage."]
        for rid, r in st["requests"].items():
            state = r["result"]["status"] if r.get("delivered") else "not yet delivered"
            where = ""
            if r.get("delivered"):
                some = files_for(run, stage, rid) if rid in attach else []
                where = (" [not attached here]" if rid not in attach else
                         f" [attached here: {', '.join(some)}]"
                         if len(some) < len(r["result"]["files"]) else "")
            cat.append(f"- {rid} ({r.get('by_stage')}): {r.get('need')} — {state}{where}")
        parts.append({"type": "text", "text": "\n".join(cat)})
        rendered.append("\n".join(cat))
    n_img, n_chars = 0, 0
    shown = set(st.get("shown", []))
    for rid in attach:
        r = st["requests"][rid]
        folder = run.dir / "materials" / rid
        txt = [f"\n## Material {rid}", f"Request: {json.dumps({k: r.get(k) for k in REQUEST_KEYS}, ensure_ascii=False)}",
               "Helper's result:", r["result"]["result"]]
        parts.append({"type": "text", "text": "\n".join(txt)})
        rendered.append("\n".join(txt))
        for name in files_for(run, stage, rid):
            p = folder / name
            ext = p.suffix.lower()
            if ext in IMAGE_TYPES:
                if n_img >= MAX_IMAGES_PER_CALL:
                    msg = f"[{rid}/{name}: image not attached — limit of {MAX_IMAGES_PER_CALL} images per call reached]"
                    parts.append({"type": "text", "text": msg}); rendered.append(msg)
                    continue
                n_img += 1
                shown.add(f"{rid}/{name}")
                label = f"[Image {n_img}: {rid}/{name}]"
                b64 = base64.b64encode(p.read_bytes()).decode()
                parts += [{"type": "text", "text": label},
                          {"type": "image_url", "image_url": {"url": f"data:{IMAGE_TYPES[ext]};base64,{b64}"}}]
                rendered.append(label + f" ({p.stat().st_size // 1024} KB)")
            elif ext in TEXT_TYPES:
                body = p.read_text(encoding="utf-8", errors="replace")
                room = min(MAX_TEXT_CHARS_PER_FILE, MAX_TEXT_CHARS_TOTAL - n_chars)
                note = ""
                if len(body) > room:
                    note = (f"\n[truncated: showing {max(room, 0)} of {len(body)} characters; "
                            f"request an excerpt if you need the rest]")
                    body = body[:max(room, 0)]
                n_chars += len(body)
                if body:
                    shown.add(f"{rid}/{name}")
                msg = f"[File {rid}/{name}]\n{body}{note}\n[end of {rid}/{name}]"
                parts.append({"type": "text", "text": msg}); rendered.append(msg)
            else:
                msg = (f"[{rid}/{name}: {ext or 'binary'} file, cannot be shown to you; "
                       f"ask for it as images or plain text]")
                parts.append({"type": "text", "text": msg}); rendered.append(msg)

    tail = []
    if st.get("dropped_requests"):
        tail += ["", f"# Requests not passed to the helper (budget: {MAX_REQUESTS_PER_CALL} per response, "
                 f"{MAX_REQUESTS_PER_RUN} per run)"]
        tail += [f"- {d}" for d in st["dropped_requests"]]
    used = len(st["requests"])
    tail += ["", f"# Request budget: {MAX_REQUESTS_PER_RUN - used} requests left for this run. "
             f"Requests are numbered in the order made; your next one will be R{used + 1}, "
             f"so briefs may name it in their inputs."]
    rnd = st["rounds"].get(stage, 0)
    if rnd > 0:
        prev = st["last_response"].get(stage, "")
        tail += ["", f"# Your previous attempt at this stage (attempt {rnd} of {MAX_ROUNDS})",
                 "You answered need_materials. The materials you asked for are above.", prev]
        if rnd + 1 >= MAX_ROUNDS:
            tail.append("This is your last attempt at this stage: STATUS need_materials will be "
                        "treated as done, so do the best work you can with what you have.")
    parts.append({"type": "text", "text": "\n".join(tail)})
    rendered.append("\n".join(tail))
    st["shown"] = sorted(shown)

    messages = [{"role": "system", "content": common}, {"role": "user", "content": parts}]
    if repair:
        bad, errs = repair
        fix = ("Your response could not be used because of these problems:\n- "
               + "\n- ".join(errs)
               + "\n\nSend the whole response again, corrected, in the block format.")
        messages += [{"role": "assistant", "content": bad}, {"role": "user", "content": fix}]
        rendered.append(f"\n# REPAIR REQUEST\n{fix}")
    return messages, "\n".join(rendered)


def build_independent_messages(run: Run, common: str, text: str) -> tuple[list[dict], str]:
    """The blind reading: item, identification, standards and the images
    attached to transcribe; no notes, briefs, outputs or text materials."""
    st = run.state
    item = st["item"]
    head = ["# The item", f"Witness: {item['witness']}", f"Section: {item['section']}", "",
            "# Task: independent reading", text, "",
            "# Identification", json.dumps(st.get("identification", {}), ensure_ascii=False, indent=1),
            "", "# Editorial standards", st.get("standards") or "(none written)"]
    parts: list[dict] = [{"type": "text", "text": "\n".join(head)}]
    rendered = ["\n".join(head)]
    n_img = 0
    rids = materials_for(run, "transcribe")
    if not any(Path(n).suffix.lower() in IMAGE_TYPES
               for rid in rids for n in st["requests"][rid]["result"]["files"]):
        rids = [rid for rid, r in st["requests"].items() if r.get("delivered")]
    for rid in rids:
        folder = run.dir / "materials" / rid
        for name in files_for(run, "transcribe", rid):
            p = folder / name
            if p.suffix.lower() not in IMAGE_TYPES or n_img >= MAX_IMAGES_PER_CALL:
                continue
            n_img += 1
            label = f"[Image {n_img}: {rid}/{name}]"
            b64 = base64.b64encode(p.read_bytes()).decode()
            parts += [{"type": "text", "text": label},
                      {"type": "image_url", "image_url": {"url": f"data:{IMAGE_TYPES[p.suffix.lower()]};base64,{b64}"}}]
            rendered.append(label + f" ({p.stat().st_size // 1024} KB)")
    if not n_img:
        return [], ""
    return [{"role": "system", "content": common}, {"role": "user", "content": parts}], "\n".join(rendered)


def independent_reading(run: Run, common: str, text: str, client, cache) -> None:
    """Make the blind reading once, with the reread stage's model."""
    st = run.state
    if "independent_reading" in st:
        return
    messages, rendered = build_independent_messages(run, common, text)
    if not messages:
        st["independent_reading"] = ""
        return
    d = run.stage_dir("reread")
    (d / "independent_prompt.md").write_text(rendered, encoding="utf-8")
    model = run.model_for("reread")
    print(f"[reread] independent reading — {model}", flush=True)
    out = asyncio.run(_call(client, model, messages, st["effort"], st["max_tokens"], cache))
    (d / "independent_response.md").write_text(out["text"], encoding="utf-8")
    run.log_call({"stage": "reread", "round": "independent", "try": 0, "model": model,
                  "effort": out["effort"], "prompt_tokens": out["prompt_tokens"],
                  "completion_tokens": out["completion_tokens"], "cost": out["cost"],
                  "latency": round(out["latency"], 2), "cached": out["cached"],
                  "finish_reason": out["finish_reason"]})
    work = parse_blocks(out["text"]).get("WORK", "")
    if work and check_xml(work):
        work = "[not well-formed XML; shown as returned]\n" + work
    st["independent_reading"] = work or "(the independent reading returned no WORK block)"
    run.save()


# ----------------------------------------------------------------- call ----

_RUNGS = ["none", "low", "medium", "high"]


async def _call(client: OpenRouterClient, model: str, messages: list[dict], effort: str,
                max_tokens: int, cache: Cache) -> dict:
    """One model call with reasoning-effort escalation and caching.

    Returns text, cost, latency (of the original call, also on a cache hit),
    tokens, finish_reason, effort actually used and whether it was cached.
    """
    eff = effort
    async with httpx.AsyncClient() as http:
        for attempt in range(len(_RUNGS)):
            key = cache.key(kind=f"v3_stage_{eff}", model=model, messages=messages,
                            max_tokens=max_tokens)
            hit = cache.get(key)
            if hit is not None:
                return {**hit, "cached": True}
            extra = {"reasoning": {"effort": eff}} if eff else None
            t0 = time.monotonic()
            try:
                resp = await client.chat(http, model, messages, temperature=0.0,
                                         max_tokens=max_tokens, extra=extra)
            except RuntimeError as e:
                low = str(e).lower()
                forced = "reasoning" in low and any(k in low for k in
                                                    ("mandatory", "cannot be disabled", "must be enabled"))
                if forced and eff in _RUNGS[:-1]:
                    eff = _RUNGS[_RUNGS.index(eff) + 1]
                    continue
                raise
            latency = time.monotonic() - t0
            choice = resp["choices"][0]
            msg = choice.get("message", {})
            text = (msg.get("content") or "").strip() or (msg.get("reasoning") or "").strip()
            p_tok, c_tok, _, cost = extract_usage(resp)
            out = {"text": text, "cost": cost, "latency": latency,
                   "prompt_tokens": p_tok, "completion_tokens": c_tok,
                   "finish_reason": choice.get("finish_reason"), "effort": eff}
            if text and choice.get("finish_reason") != "length":
                cache.put(key, out)
            return {**out, "cached": False}
    raise RuntimeError("unreachable")


# ----------------------------------------------------------------- loop ----

def ingest_deliveries(run: Run) -> list[str]:
    """Mark delivered requests; return ids still open."""
    still_open = []
    for rid, r in run.state["requests"].items():
        if r.get("delivered"):
            continue
        res = read_result(run.dir / "materials" / rid)
        if res is None:
            still_open.append(rid)
        else:
            r["delivered"] = True
            r["result"] = res
    return still_open


def write_helper_brief(run: Run, open_ids: list[str], withheld: list[str]) -> Path:
    lines = [f"# Helper brief — run `{run.dir.name}`", "",
             f"Follow the rules in `{HELPER_PATH.relative_to(ROOT)}`. Do not read anything else "
             "in this run folder; you do not need it.", "",
             "## Withheld for this item", ""]
    lines += [f"- {w}" for w in withheld] or ["- (nothing)"]
    lines += ["", "## Open requests", ""]
    for rid in open_ids:
        r = run.state["requests"][rid]
        folder = run.dir / "materials" / rid
        folder.mkdir(parents=True, exist_ok=True)
        lines += [f"### {rid}", f"Deliver to: `{folder.relative_to(ROOT)}/` (files + RESULT.md)", "",
                  "```json", json.dumps({k: r.get(k) for k in REQUEST_KEYS}, ensure_ascii=False, indent=2),
                  "```", ""]
    lines += ["## When done", "", "```bash",
              f"cd {ROOT} && .venv/bin/python -m editio_bench.v3 resume --run-dir {run.dir.relative_to(ROOT)}",
              "```", ""]
    path = run.dir / "HELPER_BRIEF.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def apply_response(run: Run, stage: str, blocks: dict[str, str]) -> str:
    st = run.state
    status = blocks["STATUS"].strip().lower().strip("`. ")
    reqs = parse_json(blocks["REQUESTS"], list) if blocks.get("REQUESTS") else []
    for i, req in enumerate(reqs):
        if not isinstance(req, dict) or not req.get("need"):
            continue
        if i >= MAX_REQUESTS_PER_CALL or len(st["requests"]) >= MAX_REQUESTS_PER_RUN:
            st.setdefault("dropped_requests", []).append(f"({stage}) {req.get('need')}")
            continue
        rid = f"R{len(st['requests']) + 1}"
        st["requests"][rid] = {**{k: req.get(k) for k in REQUEST_KEYS},
                               "by_stage": stage, "round": st["rounds"].get(stage, 0)}
        if not isinstance(st["requests"][rid]["for_stages"], list):
            st["requests"][rid]["for_stages"] = []
    ident = blocks.get("IDENTIFICATION", "")
    if stage in ("orient", "plan") and ident and ident.strip().lower().strip(".") != "unchanged":
        st["identification"] = parse_json(ident, dict)
        if stage == "plan":
            # orient's notes rest on the identification plan has just replaced
            st["notes"] = [n for n in st["notes"] if n["stage"] != "orient"]
    if blocks.get("NOTES"):
        st["notes"] = [n for n in st["notes"] if n["stage"] != stage]
        st["notes"].append({"stage": stage, "text": blocks["NOTES"]})
    if stage in ("orient", "plan") and blocks.get("STANDARDS") \
            and blocks["STANDARDS"].strip().lower().strip(".") != "unchanged":
        st["standards"] = blocks["STANDARDS"]
    if stage == "plan" and blocks.get("BRIEFS"):
        briefs = parse_json(blocks["BRIEFS"], dict)
        st["briefs"] = {s: b for s, b in briefs.items() if s in STAGES[2:] and isinstance(b, dict)}
    changes = parse_json(blocks["PLAN CHANGES"], dict) if blocks.get("PLAN CHANGES") else {}
    later = STAGES[STAGES.index(stage) + 1:]
    for s, ch in changes.items():
        if s in later and isinstance(ch, dict):
            st["briefs"].setdefault(s, {}).update({k: v for k, v in ch.items() if k in BRIEF_FIELDS})
    if stage not in ("orient", "plan"):
        st["outputs"][stage] = {k: v for k, v in blocks.items() if k not in CONTROL_BLOCKS}
    if status == "not_applicable":
        st["not_applicable"][stage] = blocks.get("NOTES", "(no reason given)")
    return status


def unearned_confidence(ident: str) -> list[str]:
    """Before anything is delivered, every identification is from memory."""
    try:
        fields = parse_json(ident, dict)
    except Exception:
        return []
    high = [k for k, v in fields.items()
            if isinstance(v, dict) and str(v.get("confidence", "")).lower() == "high"]
    if not high:
        return []
    return [f"IDENTIFICATION gives `high` confidence to {', '.join(high)}, but no material has "
            f"been delivered yet, so these rest on memory alone. Give `medium` or `low`, set "
            f"`verify: true`, and list alternatives in `unknowns`."]


MARKED_ADDITIONS = ("supplied", "expan", "ex", "reg", "corr", "note")


_LETTER_FORMS = str.maketrans({"ϲ": "σ", "ς": "σ", "ѡ": "ω", "ſ": "s"})


def _skeleton(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word.casefold())
                   if not unicodedata.combining(c)).translate(_LETTER_FORMS)


def _words(xml: str, skip: tuple = ()) -> list[str]:
    try:
        root = etree.fromstring(xml.encode("utf-8"), etree.XMLParser(recover=True))
    except etree.XMLSyntaxError:
        return []
    if root is None:
        return []
    for el in list(root.iter()):
        if isinstance(el.tag, str) and etree.QName(el).localname in skip and el.getparent() is not None:
            el.getparent().remove(el)
    return [_skeleton(w) for w in re.findall(r"\w+", "".join(root.itertext()))
            if not w.isdigit()]


def words_not_in_witness(work: str, diplomatic: str, window: int = 8, most: int = 4) -> list[str]:
    """Stretches of an edited text where most words are not in the diplomatic transcription."""
    known = set(_words(diplomatic))
    if not known:
        return []
    # Unspaced letters too, so scriptio continua, words broken at line-ends, and letters
    # split across elements still count as present.
    stream = "".join(_words(diplomatic))

    def seen(w: str) -> bool:
        return w in known or w in stream or (len(w) >= 4 and any(
            difflib.SequenceMatcher(None, w, k).ratio() >= 0.75 for k in known))
    words = _words(work, MARKED_ADDITIONS)
    new = [not seen(w) for w in words]
    flagged = [False] * len(words)
    for i in range(max(len(words) - window + 1, 0)):
        if sum(new[i:i + window]) > most:
            hits = [j for j in range(i, i + window) if new[j]]
            for j in range(hits[0], hits[-1] + 1):
                flagged[j] = True
    runs, cur = [], []
    for w, f in zip(words + [""], flagged + [False]):
        if f:
            cur.append(w)
        elif cur:
            runs.append(" ".join(cur))
            cur = []
    if not runs:
        return []
    return ["these runs of words are not in the diplomatic transcription and are not marked as "
            "added: " + "; ".join(f"“{r}”" for r in runs[:10]) + ". Print only what the witness "
            "has. If a word spells out an abbreviation or regularises a form, encode that "
            "(<expan>, <reg>); if it is supplied from another witness or edition, put it in "
            "<supplied> with its source; if the witness does not have it, remove it."]


def _root_lang(xml: str) -> str:
    m = re.search(r"<\w[^>]*?\bxml:lang=[\"']([^\"']+)[\"']", xml)
    return m.group(1).strip().lower() if m else ""


def same_language_translation(work: str, edited: str) -> list[str]:
    """A translation into the language the text is already in is a paraphrase."""
    lang = _root_lang(work)
    if not lang or lang != _root_lang(edited):
        return []
    return [f"the translation is in the same language (xml:lang=\"{lang}\") as the edited "
            f"text. A text already in the target language is not translated: return STATUS "
            f"not_applicable and say so in NOTES. Explanations of difficult passages belong in "
            f"the commentary."]


def unsourced_parallels(work: str, delivered: set[str]) -> list[str]:
    """Each parallel must say whether it rests on a delivered material or on memory."""
    try:
        root = etree.fromstring(work.encode("utf-8"), etree.XMLParser(recover=True))
    except etree.XMLSyntaxError:
        return []
    if root is None:
        return []
    bad = []
    for note in root.iter("{*}note", "note"):
        if note.getparent() is not None and etree.QName(note.getparent()).localname == "note":
            continue
        text = " ".join(note.itertext()) + " " + " ".join(note.attrib.values())
        ids = set(re.findall(r"\bR\d+\b", text))
        if not (ids & delivered) and "from memory" not in text.lower():
            bad.append(note.get("target") or note.get("n") or f"note {len(bad) + 1}")
    if not bad:
        return []
    return [f"{len(bad)} parallel note(s) do not say where the reference comes from "
            f"({', '.join(bad[:15])}). Name the delivered material it was taken from (e.g. "
            f"“R3”), or write “from memory, unverified”."]


def unseen_citations(work: str, shown: set[str], delivered_files: set[str]) -> list[str]:
    """Citations of delivered files that were never attached to any prompt."""
    cited = set(re.findall(r"\bR\d+/[\w.\-]+\w", work))
    bad = sorted(c for c in cited if c in delivered_files and c not in shown)
    if not bad:
        return []
    return [f"you cite {', '.join(bad)}, which you have never been shown (it was not attached "
            f"to this or any earlier stage). Do not quote or report what it says: remove the "
            f"citation, or cite only what you were shown (e.g. the helper's description of it)."]


def _bigrams(text: str) -> set:
    text = re.sub(r"-\s*\n\s*", "", text)  # words hyphenated across OCR lines
    ts = [_skeleton(w) for w in re.findall(r"\w+", text) if not w.isdigit()]
    return set(zip(ts, ts[1:]))


def unverified_quotes(work: str, sources: dict[str, str], shown: set[str], own: str,
                      least: float = 0.6) -> list[str]:
    """A quoted parallel must be found (most of its word pairs, to allow for OCR noise) in a
    shown text file or in this witness, unless its note cites a shown image (then it is the
    model's own reading of that image)."""
    try:
        root = etree.fromstring(work.encode("utf-8"), etree.XMLParser(recover=True))
    except etree.XMLSyntaxError:
        return []
    if root is None:
        return []
    pool = set().union(*[_bigrams(t) for t in sources.values()], _bigrams(_text_of(own)))
    images = {f for f in shown if Path(f).suffix.lower() in IMAGE_TYPES}
    bad = []
    for note in root.iter("{*}note", "note"):
        cited = set(re.findall(r"\bR\d+/[\w.\-]+\w", " ".join(note.itertext()) + " "
                               + " ".join(note.attrib.values())))
        if cited & images:
            continue
        for q in note.iter("{*}quote", "quote"):
            text = " ".join(q.itertext())
            pairs = _bigrams(text)
            if len(pairs) >= 2 and len(pairs & pool) / len(pairs) < least:
                bad.append(" ".join(text.split())[:60])
    if not bad:
        return []
    return [f"{len(bad)} quotation(s) are not in any delivered text or in this witness, and "
            f"their notes cite no image you were shown: " + "; ".join(f"“{b}”" for b in bad[:6])
            + ". Quote only words you can see in a delivered material; otherwise describe the "
            "parallel and say where the description comes from."]


def _text_of(xml: str) -> str:
    try:
        root = etree.fromstring(xml.encode("utf-8"), etree.XMLParser(recover=True))
    except etree.XMLSyntaxError:
        return xml
    return xml if root is None else " ".join(root.itertext())


def splice(doc: str, outputs: dict) -> tuple[str, list[str]]:
    missing = []

    def rep(m):
        s = m.group(1)
        if s in outputs and outputs[s].get("WORK"):
            return outputs[s]["WORK"]
        missing.append(s)
        return m.group(0)
    return re.sub(r"<include\s+stage=[\"']([a-z]+)[\"']\s*/>", rep, doc), missing


def run_stage(run: Run, stage: str, common: str, stage_text: str, client, cache,
              dry_run: bool, independent_text: str = "") -> Optional[str]:
    st = run.state
    rnd = st["rounds"].get(stage, 0)
    d = run.stage_dir(stage)
    model = run.model_for(stage)
    if stage == "reread" and independent_text and not dry_run:
        independent_reading(run, common, independent_text, client, cache)
    repair = None
    for n_try in range(MAX_REPAIRS + 1):
        messages, rendered = build_messages(run, stage, common, stage_text, repair)
        tag = f"r{rnd}" + (f"_repair{n_try}" if n_try else "")
        (d / f"{tag}_prompt.md").write_text(rendered, encoding="utf-8")
        if dry_run:
            print(f"dry run: prompt written to {d / f'{tag}_prompt.md'}")
            return None
        out = asyncio.run(_call(client, model, messages, st["effort"], st["max_tokens"], cache))
        (d / f"{tag}_response.md").write_text(out["text"], encoding="utf-8")
        run.log_call({"stage": stage, "round": rnd, "try": n_try, "model": model,
                      "effort": out["effort"], "prompt_tokens": out["prompt_tokens"],
                      "completion_tokens": out["completion_tokens"], "cost": out["cost"],
                      "latency": round(out["latency"], 2), "cached": out["cached"],
                      "finish_reason": out["finish_reason"]})
        if out["finish_reason"] == "length":
            raise RuntimeError(f"{stage}: output cut off at max_tokens={st['max_tokens']}; "
                               f"rerun with a larger --max-tokens")
        blocks = parse_blocks(out["text"])
        errs = validate(stage, blocks)
        if stage == "orient" and not errs and not materials_for(run, stage):
            errs += unearned_confidence(blocks.get("IDENTIFICATION", ""))
        if stage in ("normalize", "annotate", "entities") and not errs \
                and blocks.get("STATUS", "").strip().lower().strip("`. ") == "done":
            dipl = next((st["outputs"][s]["WORK"] for s in ("reread", "transcribe")
                         if st["outputs"].get(s, {}).get("WORK")), "")
            errs += words_not_in_witness(blocks.get("WORK", ""), dipl)
        if stage == "translate" and not errs \
                and blocks.get("STATUS", "").strip().lower().strip("`. ") == "done":
            errs += same_language_translation(blocks.get("WORK", ""),
                                              st["outputs"].get("normalize", {}).get("WORK", ""))
        if stage == "parallels" and not errs \
                and blocks.get("STATUS", "").strip().lower().strip("`. ") == "done":
            errs += unsourced_parallels(blocks.get("WORK", ""), set(materials_for(run, stage)))
            errs += unverified_quotes(blocks.get("WORK", ""), shown_texts(run),
                                      set(st.get("shown", [])),
                                      next((st["outputs"][s]["WORK"] for s in ("reread", "transcribe")
                                            if st["outputs"].get(s, {}).get("WORK")), ""))
        if stage in ("parallels", "commentary") and not errs \
                and blocks.get("STATUS", "").strip().lower().strip("`. ") == "done":
            errs += unseen_citations(blocks.get("WORK", ""), set(st.get("shown", [])),
                                     delivered_files(run))
        if stage == "assemble" and not errs and blocks.get("STATUS", "").strip().lower() == "done":
            doc, missing = splice(blocks["WORK"], st["outputs"])
            errs += [f"<include stage=\"{s}\"/> names a stage with no output" for s in missing]
            named = re.findall(r"<include\s+stage=[\"']([a-z]+)[\"']\s*/>", blocks["WORK"])
            errs += [f"<include stage=\"{s}\"/> appears {named.count(s)} times; include each part once"
                     for s in sorted(set(named)) if named.count(s) > 1]
            err = check_xml(doc, whole_document=True)
            if err:
                errs.append(f"the assembled document (after replacing the include placeholders) "
                            f"is not well-formed: {err}")
            else:
                (run.dir / "edition.xml").write_text(doc, encoding="utf-8")
                errs += dangling_pointers(doc)
        if not errs:
            st["last_response"][stage] = out["text"]
            return apply_response(run, stage, blocks)
        repair = (out["text"], errs)
    # Out of repairs: keep what can be kept and move on; the final score will show it.
    st.setdefault("failures", []).append({"stage": stage, "round": rnd, "errors": repair[1]})
    st["last_response"][stage] = repair[0]
    try:
        blocks = parse_blocks(repair[0])
        blocks["STATUS"] = "done"
        return apply_response(run, stage, blocks)
    except Exception:
        return "done"


def advance(run: Run, dry_run: bool = False) -> int:
    common, stage_texts = load_skill()
    st = run.state
    client = None if dry_run else OpenRouterClient()
    cache = Cache(CACHE_PATH)
    while run.stage is not None:
        stage = run.stage
        open_ids = ingest_deliveries(run)
        run.save()
        if open_ids:
            path = write_helper_brief(run, open_ids, st["withheld"])
            print(f"Waiting for the helper: {len(open_ids)} open request(s). Brief: {path}")
            return EXIT_HELPER
        brief = st["briefs"].get(stage, {})
        if stage not in ("orient", "plan") and brief.get("applicable") is False:
            st["not_applicable"][stage] = brief.get("reason", "switched off in plan")
            st["stage_index"] += 1
            run.save()
            continue
        print(f"[{stage}] round {st['rounds'].get(stage, 0)} — {run.model_for(stage)}", flush=True)
        status = run_stage(run, stage, common, stage_texts[stage], client, cache, dry_run,
                           stage_texts.get(INDEPENDENT, ""))
        if dry_run:
            run.save()
            return EXIT_DONE
        st["rounds"][stage] = st["rounds"].get(stage, 0) + 1
        if status == "need_materials" and st["rounds"][stage] < MAX_ROUNDS:
            new = [rid for rid, r in st["requests"].items()
                   if r["by_stage"] == stage and not r.get("delivered")]
            if new:
                run.save()
                continue      # pause for the helper, then rerun this stage
            st.setdefault("failures", []).append(
                {"stage": stage, "round": st["rounds"][stage] - 1,
                 "errors": ["need_materials without new requests; treated as done"]})
        st["stage_index"] += 1
        run.save()
    summarize(run)
    return EXIT_DONE


def summarize(run: Run) -> dict:
    rows = list(csv.DictReader((run.dir / "calls.csv").open())) if (run.dir / "calls.csv").exists() else []
    st = run.state
    summary = {
        "item": st["item"]["id"],
        "models": st["models"],
        "effort_requested": st["effort"],
        "efforts_used": sorted({r["effort"] for r in rows}),
        "finished": run.stage is None,
        "edition": (run.dir / "edition.xml").exists(),
        "calls": len(rows),
        "cost_usd": round(sum(float(r["cost"] or 0) for r in rows), 4),
        "latency_s": round(sum(float(r["latency"] or 0) for r in rows), 1),
        "requests": len(st["requests"]),
        "requests_unmet": sum(1 for r in st["requests"].values()
                              if r.get("delivered") and r["result"]["status"] in ("unavailable", "withheld")),
        "not_applicable": st["not_applicable"],
        "failures": st.get("failures", []),
    }
    (run.dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


# ------------------------------------------------------------------ cli ----

def cmd_start(a) -> int:
    run_dir = Path(a.run_dir).resolve()
    if (run_dir / "state.json").exists():
        print(f"{run_dir} already has a run; use resume", file=sys.stderr)
        return EXIT_ERROR
    item = json.loads(Path(a.item).read_text(encoding="utf-8"))
    per_stage = {}
    for spec in a.stage_model or []:
        s, _, m = spec.partition("=")
        if s not in STAGES or not m:
            print(f"bad --stage-model {spec!r}", file=sys.stderr)
            return EXIT_ERROR
        per_stage[s] = m
    run_dir.mkdir(parents=True, exist_ok=True)
    run = Run(run_dir)
    run.state = {
        "item": {k: item[k] for k in PUBLIC_ITEM_FIELDS if k in item},
        "withheld": item.get("withheld", []),
        "models": {"default": a.model, "per_stage": per_stage},
        "effort": a.effort, "max_tokens": a.max_tokens,
        "stage_index": 0, "rounds": {}, "identification": {}, "standards": "",
        "briefs": {}, "notes": [], "outputs": {}, "not_applicable": {},
        "requests": {}, "last_response": {},
        "skill_sha256": __import__("hashlib").sha256(SKILL_PATH.read_bytes()).hexdigest(),
        "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    run.save()
    return advance(run, a.dry_run)


def cmd_resume(a) -> int:
    run = Run(Path(a.run_dir).resolve())
    if not run.state:
        print(f"no run in {a.run_dir}", file=sys.stderr)
        return EXIT_ERROR
    return advance(run, a.dry_run)


def cmd_status(a) -> int:
    run = Run(Path(a.run_dir).resolve())
    st = run.state
    print(f"stage: {run.stage or 'finished'}  rounds: {st['rounds']}")
    for rid, r in st["requests"].items():
        state = r["result"]["status"] if r.get("delivered") else "OPEN"
        print(f"  {rid} [{state}] ({r['by_stage']}) {r['need']}")
    print(json.dumps(summarize(run), ensure_ascii=False, indent=1))
    return EXIT_DONE


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="editio_bench.v3", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start")
    s.add_argument("--item", required=True)
    s.add_argument("--model", required=True, help="default model for every stage")
    s.add_argument("--stage-model", action="append", metavar="STAGE=MODEL",
                   help="assign a different model to one stage (repeatable)")
    s.add_argument("--effort", default="none", choices=_RUNGS)
    s.add_argument("--max-tokens", type=int, default=32000)
    s.add_argument("--run-dir", required=True)
    s.add_argument("--dry-run", action="store_true", help="write the first prompt and stop")
    r = sub.add_parser("resume")
    r.add_argument("--run-dir", required=True)
    r.add_argument("--dry-run", action="store_true", help="write the next prompt and stop")
    t = sub.add_parser("status")
    t.add_argument("--run-dir", required=True)
    a = p.parse_args(argv)
    try:
        return {"start": cmd_start, "resume": cmd_resume, "status": cmd_status}[a.cmd](a)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
