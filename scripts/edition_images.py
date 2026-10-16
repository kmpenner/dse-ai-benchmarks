#!/usr/bin/env python3
"""edition_images.py: page images for the critical edition pipeline.

  acquire_pages(profile, page_dir)       -> {label: Path}   adapters keyed by profile.images.kind
  map_pages(model, profile, out_dir)     -> [labels]        LLM over IIIF canvas labels / ranges
  plan_regions(model, profile, ...)      -> [region]        vision LLM layout plan per page
  crop_region(img, region, dst)          -> Path

No adapter knows any manuscript by name: URLs, file names and tile geometry all come
from the profile.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from io import BytesIO
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import httpx
from PIL import Image

from edition_llm import call_json, image_part
from edition_profile import (UA, ENUMS, ANCHOR_HELP, manifest_canvases, manifest_ranges, image_url_for,
                             local_image_for, system_prompt, _resolve)

Image.MAX_IMAGE_PIXELS = None
MIN_BYTES = 10_000


def _fresh(dst: Path) -> bool:
    return dst.exists() and dst.stat().st_size > MIN_BYTES


def _get(url: str, timeout: float = 120.0) -> bytes:
    r = httpx.get(url, headers=UA, timeout=timeout, follow_redirects=True)
    r.raise_for_status()
    return r.content


def _save_image_bytes(content: bytes, dst: Path) -> Path:
    with Image.open(BytesIO(content)) as im:
        im.convert("RGB").save(dst, "JPEG", quality=92)
    return dst


# ---------------------------------------------------------------------------
# Adapters
# ---------------------------------------------------------------------------
def _iiif_service_image(service: str) -> bytes:
    last = None
    for size in ("max", "full"):
        try:
            return _get(f"{service.rstrip('/')}/full/{size}/0/default.jpg")
        except httpx.HTTPError as e:
            last = e
    raise last  # type: ignore[misc]


def _acquire_iiif_manifest(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    m = httpx.get(profile["images"]["manifest"], headers=UA, timeout=60.0, follow_redirects=True).json()
    by_label = {}
    for c in manifest_canvases(m):
        by_label.setdefault(c["label"], c)
    out = {}
    for lbl in labels:
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            c = by_label.get(lbl)
            if not c:
                raise KeyError(f"page {lbl!r} not among the manifest's canvas labels")
            print(f"  Downloading IIIF canvas {lbl}...")
            content = _iiif_service_image(c["service"]) if c.get("service") else _get(c["image"])
            _save_image_bytes(content, dst)
        out[lbl] = dst
    return out


def _acquire_iiif_image(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    out = {}
    for lbl in labels:
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            service = image_url_for(profile, lbl)
            print(f"  Downloading IIIF image {lbl}...")
            _save_image_bytes(_iiif_service_image(service), dst)
        out[lbl] = dst
    return out


def _acquire_direct(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    out = {}
    for lbl in labels:
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            url = image_url_for(profile, lbl)
            print(f"  Downloading {lbl} from {url}...")
            _save_image_bytes(_get(url), dst)
        out[lbl] = dst
    return out


def _acquire_tiles(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    im = profile["images"]
    size = int(im.get("tile_size") or 256)
    out = {}
    for lbl in labels:
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            f = (im.get("page_map") or {}).get(lbl, lbl)
            dims = _get(im["dimension_url"].format(file=f, label=lbl), 30.0).decode().strip()
            w, h = (int(x) for x in dims.replace("x", ",").split(",")[:2])
            cols, rows = -(-w // size), -(-h // size)
            print(f"  Stitching {cols}x{rows} tiles for {lbl}...")
            canvas = Image.new("RGB", (w, h), "black")

            def tile(c, r):
                return c, r, _get(im["tile_template"].format(file=f, label=lbl, x=c, y=r), 30.0)

            with ThreadPoolExecutor(max_workers=16) as pool:
                for c, r, content in pool.map(lambda cr: tile(*cr), [(c, r) for r in range(rows) for c in range(cols)]):
                    canvas.paste(Image.open(BytesIO(content)), (c * size, r * size))
            canvas.save(dst, "JPEG", quality=90)
        out[lbl] = dst
    return out


def _acquire_pdf(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    im = profile["images"]
    src = im["pdf"]
    if src.startswith("http"):
        local = page_dir / "source.pdf"
        if not local.exists():
            local.write_bytes(_get(src, 300.0))
        pdf = local
    else:
        pdf = _resolve(src)
    out = {}
    for i, lbl in enumerate(labels):
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            n = int((im.get("page_map") or {}).get(lbl, lbl if str(lbl).isdigit() else i + 1))
            stem = page_dir / f"_pdf_{lbl}"
            subprocess.run(["pdftoppm", "-f", str(n), "-l", str(n), "-r", "300", "-jpeg", "-singlefile",
                            str(pdf), str(stem)], check=True)
            stem.with_suffix(".jpg").rename(dst)
        out[lbl] = dst
    return out


def _acquire_local(profile: dict, labels: list[str], page_dir: Path) -> dict[str, Path]:
    out = {}
    for lbl in labels:
        src = local_image_for(profile, lbl)
        if not src:
            raise FileNotFoundError(f"no local image for page {lbl!r}")
        dst = page_dir / f"{lbl}.jpg"
        if not _fresh(dst):
            if src.suffix.lower() in (".jpg", ".jpeg"):
                shutil.copyfile(src, dst)
            else:
                with Image.open(src) as im:
                    im.convert("RGB").save(dst, "JPEG", quality=92)
        out[lbl] = dst
    return out


ADAPTERS = {
    "iiif_manifest": _acquire_iiif_manifest,
    "iiif_image": _acquire_iiif_image,
    "direct_jpg": _acquire_direct,
    "tile_server": _acquire_tiles,
    "pdf": _acquire_pdf,
    "local": _acquire_local,
}


def acquire_pages(profile: dict, page_dir: Path, labels: list[str] | None = None) -> dict[str, Path]:
    page_dir.mkdir(parents=True, exist_ok=True)
    labels = labels or profile["images"].get("pages") or []
    kind = profile["images"].get("kind")
    # Images already on disk from an earlier run are reused whatever the source kind.
    if labels and all(_fresh(page_dir / f"{lbl}.jpg") for lbl in labels):
        return {lbl: page_dir / f"{lbl}.jpg" for lbl in labels}
    if kind == "web_canvas":
        raise RuntimeError("images.kind is web_canvas: capture each page in a browser (screenshots or the "
                           "canvas's tile requests) into a local folder, then set images.kind=local and "
                           "images.local_dir in the profile.")
    if kind not in ADAPTERS:
        raise RuntimeError(f"no image adapter for images.kind={kind!r}")
    if not labels:
        raise RuntimeError("images.pages is empty: run page mapping or list the pages in the profile")
    return ADAPTERS[kind](profile, labels, page_dir)


# ---------------------------------------------------------------------------
# Page mapping (which canvases hold the requested passage)
# ---------------------------------------------------------------------------
def map_pages(model: str, profile: dict, out_dir: Path) -> list[str]:
    """Pick the canvases holding the requested scope from a IIIF manifest's labels and ranges."""
    cache = out_dir / "page_map.json"
    if cache.exists():
        return json.loads(cache.read_text())["pages"]
    m = httpx.get(profile["images"]["manifest"], headers=UA, timeout=60.0, follow_redirects=True).json()
    canv = manifest_canvases(m)
    labels = [c["label"] for c in canv]
    rs = profile["reference_system"]
    user = (
        f"Work: {profile['work']['title']} in {profile['witness']['name']}.\n"
        f"Requested scope: {rs.get('scope_start')} to {rs.get('scope_end')} ({rs.get('unit')}).\n"
        f"Layout: {json.dumps(profile.get('layout', {}), ensure_ascii=False)}\n\n"
        f"Manifest ranges (table of contents):\n{json.dumps(manifest_ranges(m, canv), ensure_ascii=False)[:20000]}\n\n"
        f"All canvas labels in order:\n{json.dumps(labels, ensure_ascii=False)[:30000]}\n\n"
        "Which canvases contain the requested scope (include the page where it begins and the page where it "
        "ends, so that headings and closing formulae are visible)? Use only labels from the list. "
        'Output JSON: {"pages": [labels in reading order], "reasoning": "..."}'
    )
    res = call_json(model, "You map a requested passage to manuscript page images. Output strict JSON only.",
                    user, stage="page_map", max_tokens=4096)
    pages = [p for p in res.get("pages", []) if p in set(labels)]
    if not pages:
        raise RuntimeError(f"page mapping returned no valid canvas labels: {res}")
    cache.write_text(json.dumps({"pages": pages, "reasoning": res.get("reasoning", "")}, indent=2, ensure_ascii=False))
    return pages


# ---------------------------------------------------------------------------
# Region plan (replaces hardcoded crop fractions and column notes)
# ---------------------------------------------------------------------------
REGION_KINDS = ["text_column", "anchor", "marginalia", "other_text", "decoration"]


def plan_regions(model: str, profile: dict, label: str, img_path: Path, out_dir: Path) -> list[dict]:
    cache = out_dir / f"page_{label}_regions.json"
    if cache.exists():
        return json.loads(cache.read_text())["regions"]
    rs = profile["reference_system"]
    anchors = profile.get("anchors") or []
    prompt = (
        f"LAYOUT PLAN for page {label} of {profile['witness']['name']}.\n"
        f"The edition covers {profile['work']['title']}, {rs.get('unit')} {rs.get('scope_start')} to "
        f"{rs.get('scope_end')}. Other texts may share the page.\n"
        f"Known layout: {json.dumps(profile.get('layout', {}), ensure_ascii=False)}\n"
        f"Anchors to locate if present: {', '.join(f'{a} ({ANCHOR_HELP.get(a, a)})' for a in anchors) or 'none'}.\n\n"
        "Divide the page into regions: each text column (or block of running text), each anchor, and margin "
        "notes. For each give a bounding box as fractions of the image width/height [x0, y0, x1, y1] "
        "(0 = left/top, 1 = right/bottom), generous enough not to cut letters (pad ~2%). "
        "If a column holds both the end of another work and the start of this one, split it into two regions "
        "at the boundary. Set contains_target true only for regions holding text of the requested scope; "
        "order gives the reading order of the target regions (1 = first). "
        "Describe what each region holds, including the first and last words or references you can read.\n"
        f"kind is one of {REGION_KINDS}; anchor_type one of {ENUMS['anchors']} or null.\n"
        'Output JSON: {"regions": [{"id": "c1", "kind": "...", "anchor_type": null, "contains_target": true, '
        '"order": 1, "box": [x0, y0, x1, y1], "first_ref": "...", "last_ref": "...", "description": "..."}], '
        '"page_notes": "..."}'
    )
    res = call_json(model, system_prompt(profile),
                    [{"type": "text", "text": prompt}, image_part(img_path, max_side=2400)],
                    stage="regions", max_tokens=6000)
    regions = []
    for i, r in enumerate(res.get("regions", []) if isinstance(res, dict) else []):
        try:
            x0, y0, x1, y1 = (min(1.0, max(0.0, float(v))) for v in r["box"])
        except (KeyError, TypeError, ValueError):
            continue
        if x1 - x0 < 0.02 or y1 - y0 < 0.01:
            continue
        r["box"] = [x0, y0, x1, y1]
        r["id"] = str(r.get("id") or f"r{i + 1}")
        r["kind"] = r.get("kind") if r.get("kind") in REGION_KINDS else "other_text"
        r["anchor_type"] = r.get("anchor_type") if r.get("anchor_type") in ENUMS["anchors"] else None
        r["contains_target"] = bool(r.get("contains_target"))
        regions.append(r)
    cache.write_text(json.dumps({"regions": regions, "page_notes": res.get("page_notes", "")},
                                indent=2, ensure_ascii=False))
    return regions


def crop_region(src: Path, region: dict, dst: Path) -> Path:
    with Image.open(src) as img:
        w, h = img.size
        x0, y0, x1, y1 = region["box"]
        img.convert("RGB").crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))).save(dst, "JPEG", quality=92)
    return dst


def target_regions(regions: list[dict]) -> list[dict]:
    t = [r for r in regions if r["contains_target"] and r["kind"] in ("text_column", "other_text")]
    return sorted(t, key=lambda r: (r.get("order") is None, r.get("order") or 0))


def anchor_regions(regions: list[dict]) -> list[dict]:
    return [r for r in regions if r["kind"] == "anchor" or r.get("anchor_type")]
