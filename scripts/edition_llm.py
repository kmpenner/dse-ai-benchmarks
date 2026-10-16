#!/usr/bin/env python3
"""Shared OpenRouter helpers for the critical edition pipeline (call, JSON extraction, images)."""
from __future__ import annotations

import os
import re
import json
import time
import base64
from pathlib import Path

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.environ.get("OPENROUTER_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://github.com/local/editio-bench",
    "X-Title": "Autonomous Critical Edition Pipeline",
}

# Running cost/latency tally for the run report.
USAGE: list[dict] = []


def extract_json(response_text: str) -> dict | list:
    """Robustly extracts JSON from an LLM response string."""
    text = response_text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        b_start, b_end = text.find("{"), text.rfind("}")
        a_start, a_end = text.find("["), text.rfind("]")
        # Prefer whichever bracket opens first, so a top-level list isn't cut down to its first object.
        spans = [(s, e) for s, e in ((b_start, b_end), (a_start, a_end)) if s != -1 and e > s]
        for s, e in sorted(spans):
            try:
                return json.loads(text[s:e + 1])
            except json.JSONDecodeError:
                continue
        raise


def call_model(model: str, messages: list[dict], max_tokens: int = 16384, temperature: float = 0.0,
               extra: dict | None = None, stage: str = "") -> dict:
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY environment variable is not set.")
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        **(extra or {}),
    }
    t0 = time.monotonic()
    with httpx.Client(timeout=300.0) as client:
        r = client.post(OPENROUTER_URL, headers=HEADERS, json=payload)
        latency = time.monotonic() - t0
        r.raise_for_status()
        data = r.json()
    msg = data["choices"][0].get("message", {})
    content = (msg.get("content") or "").strip()
    reasoning = (msg.get("reasoning") or "").strip()
    usage = data.get("usage", {})
    out = {
        "text": content if content else reasoning,
        "latency": latency,
        "cost": float(usage.get("cost", 0.0) or 0.0),
        "prompt_tokens": usage.get("prompt_tokens", 0),
        "completion_tokens": usage.get("completion_tokens", 0),
    }
    USAGE.append({"stage": stage, "model": model, "latency": round(latency, 2), "cost": out["cost"]})
    return out


def call_json(model: str, system: str, user: str | list, stage: str = "", **kw) -> dict | list:
    """One call whose answer must be JSON; `user` may be a content list (text + images)."""
    res = call_model(model, [{"role": "system", "content": system}, {"role": "user", "content": user}],
                     stage=stage, **kw)
    return extract_json(res["text"])


def encode_image(image_path: Path, max_side: int | None = None) -> str:
    """Base64 JPEG; optionally downscaled so the long side is at most max_side px."""
    if max_side:
        from io import BytesIO
        from PIL import Image
        with Image.open(image_path) as im:
            im = im.convert("RGB")
            if max(im.size) > max_side:
                im.thumbnail((max_side, max_side))
            buf = BytesIO()
            im.save(buf, "JPEG", quality=88)
            return base64.b64encode(buf.getvalue()).decode("utf-8")
    return base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")


def image_part(image_path: Path, max_side: int | None = None) -> dict:
    return {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encode_image(image_path, max_side)}"}}
