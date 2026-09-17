"""
TEI ingestion for 4Q530 (4QEnGiants^b ar, Book of Giants).

Converts the diplomatic TEI transcription into benchmark ground-truth entries,
mirroring the schema used by greek_q_transcriptions.json.

Two things make this corpus harder than the Greek page:

1. The witness is heavily lacunose: <gap reason="lost"/> is rendered as [...]
   in the ground truth so that a model's lacuna handling can be scored against
   a real target rather than an empty one.

2. The transcription is segmented by *reconstructed scroll column*; the
   photographs are per *physical fragment*. Three ground-truth units therefore
   do not correspond to any single photograph, and are benchmarked against
   crops of the DJD 31 Planche II composite instead (built by
   build_composite.py + build_column_images.py, indexed in column_units.json).
   Column ii is additionally split across two XML divs — f6 and f10-12 — that
   cut through the middle of line 3; they are re-joined here by line number.

Usage:
    python parse_tei_4q530.py [--xml PATH] [--out PATH] [--images DIR]
"""

import argparse
import json
import os
import re

from lxml import etree

TEI = "{http://www.tei-c.org/ns/1.0}"

# Editorial symbols the transcriber uses inline to mark uncertain letters.
# They are kept in the diplomatic layer and stripped from the normalized one.
UNCERTAIN_MARKS = "°•·"

COLUMN_DIR = os.path.join("transcription", "4Q530_columns")

# The XML segments the text morphologically: <w> elements are morphemes, so
# "עלוהי" stands as <w>עלו</w> <w>הי</w>. That is right for the MSD layer and
# wrong for a diplomatic one — Qumran scribes separate words with spaces, and
# scoring a model's word division against morpheme boundaries would charge it
# for the encoder's analysis. 4Q530.txt carries the scribal spacing for every
# line of every unit, so it supplies the word-division layer; the XML keeps
# supplying the characters, the lemmata and the counts.
LINE_SOURCE = "4Q530.txt"

# unit id -> the label(s) used in 4Q530.txt, in order.
TXT_KEYS = {
    "4Q530_f1i+f1ii": ["f1i", "f1ii"],
    "4Q530_f2ii+6_12": ["f2ii+6_12(?)"],
}


def load_scribal_lines(path=LINE_SOURCE):
    """{label: [line, ...]} from the plain-text edition, in document order."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for raw in f:
            m = re.match(r"4Q530 (\S+):(\d+)\s+(.*)", raw.rstrip("\n"))
            if m:
                out.setdefault(m.group(1), []).append(m.group(3).strip())
    return out

STOCK_ANOMALIES = [
    "lacunae", "uncertain letters", "Herodian square script",
    "no word division at line breaks",
]


def fragment_lines(div, normalized=False):
    """Serialize one div as (line_number, text) pairs, gaps rendered [...]."""
    lines, cur = [], []
    state = {"n": None}

    def flush():
        if cur:
            lines.append((state["n"], " ".join(cur)))
            cur.clear()

    for node in div.iter():
        tag = node.tag
        if not isinstance(tag, str):
            continue
        tag = tag.replace(TEI, "")
        if tag == "lb":
            flush()
            state["n"] = node.get("n")
        elif tag == "gap":
            cur.append("[...]")
        elif tag in ("w", "num", "pc"):
            s = re.sub(r"\s+", "", "".join(node.itertext()))
            if normalized:
                s = s.translate({ord(c): None for c in UNCERTAIN_MARKS})
                s = s.replace("[", "").replace("]", "")
                s = s.replace("(", "").replace(")", "")
            if s:
                cur.append(s)
    flush()
    return [(n, t) for n, t in lines if t.strip()]


def fragment_text(div, normalized=False):
    return "\n".join(t for _, t in fragment_lines(div, normalized))


def join_by_line(divs, normalized=False):
    """Re-join divs that split a single column, matching on <lb n=...>.

    f6 ends mid-line-3 and f10-12 resumes at line 3; concatenating the two
    div texts would produce 25 lines for a 24-line column and would break the
    line alignment for every line after it.
    """
    order, buckets = [], {}
    for div in divs:
        for n, text in fragment_lines(div, normalized):
            if n not in buckets:
                buckets[n] = []
                order.append(n)
            buckets[n].append(text)
    return "\n".join(" ".join(buckets[n]) for n in order)


# ---------------------------------------------------------------- units
# Ground-truth units that are not one photographed fragment. Each is scored
# against a crop of the Planche II composite; see column_units.json for the
# member fragments and the intercolumnium split.
COLUMN_UNITS = {
    "4Q530_f2ii+6_12": {
        "divs": ["f6", "f10-12"],
        "image": os.path.join(COLUMN_DIR, "4Q530_f2ii+6_12.jpg"),
        "siglum": "4Q530 (4QEnGiants^b ar) - col. ii (frgs. 2ii+6+10-12)",
        "title": "Book of Giants, 4Q530 reconstructed column ii",
        "note": ("Reconstructed scroll column ii, 24 lines (DJD 31 p.9: "
                 "'24 lignes dans cette colonne (col. ii)'). Assembled from "
                 "the Planche II composite, not from a single photograph; the "
                 "XML's f6 / f10-12 divs are re-joined on line 3."),
    },
    "4Q530_f2i+3": {
        "divs": ["f2i+3"],
        "image": os.path.join(COLUMN_DIR, "4Q530_f2i+3.jpg"),
        "note": ("Cropped from the Planche II composite at the "
                 "intercolumnium so that the image shows column i only. The "
                 "raw photograph 4Q530_f2i+3.jpg also shows f2ii, which "
                 "belongs to column ii and is not in this div."),
    },
    "4Q530_f7ii": {
        "divs": ["f7ii"],
        "image": os.path.join(COLUMN_DIR, "4Q530_f7ii.jpg"),
        "note": ("Cropped from the Planche II composite at the "
                 "intercolumnium so that the image shows f7 col. ii only "
                 "(DJD 31: 'Intercolonnements: fragments 2 i-ii, 7 i-ii'). "
                 "f7i belongs to scroll col. ii 1ff."),
    },
}

# Divs that cannot be scored as they stand and have no column crop.
KNOWN_PROBLEMS = {}


def build_entry(page_id, siglum, title, dip, norm, divs, image, note=None,
                scribal=None):
    has_image = bool(image) and os.path.exists(image)
    entry = {
        "page_id": page_id,
        "siglum": siglum,
        "image_url": image if has_image else "",
        "section_title": title,
        "diplomatic_ground_truth": scribal or dip,
        "morpheme_ground_truth": dip,
        "normalized_ground_truth": norm,
        "lines": len(dip.splitlines()),
        "word_count": sum(len(d.findall(f".//{TEI}w")) for d in divs),
        "lacuna_count": sum(len(d.findall(f".//{TEI}gap")) for d in divs),
        "scribal_anomalies": list(STOCK_ANOMALIES),
        "reference_edition": "Puech, DJD 31 (2001), 9-115",
        "transcribed_by": "Demarquis Moss",
        "verification_status": ("READY_FOR_BENCHMARK" if has_image
                                else "NEEDS_IMAGE"),
    }
    if scribal:
        entry["word_division_source"] = LINE_SOURCE
    if note:
        entry["image_note"] = note
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", default="transcription/data/raw_xml/4Q530-1.xml")
    ap.add_argument("--out", default="aramaic_4q530_transcriptions.json")
    ap.add_argument("--images", default="transcription",
                    help="directory searched for a per-fragment plate image")
    ap.add_argument("--ir", action="store_true",
                    help="prefer the infrared exposure (4Q530_<frag>_ir.jpg). "
                         "Dead Sea Scroll ink is read under IR, not in colour: "
                         "the Leon Levy colour plates of the small fragments "
                         "show darkened leather and a modern inventory stamp "
                         "with no legible script, so a colour-image benchmark "
                         "measures nothing about transcription.")
    ap.add_argument("--group", action="append", default=["f1i+f1ii=f1i,f1ii"],
                    help="NAME=div,div - divs photographed together on one "
                         "fragment, merged into a single benchmark entry so the "
                         "ground truth matches what the image actually shows")
    args = ap.parse_args()

    groups = {}
    for g in args.group:
        name, divs = g.split("=", 1)
        groups[name] = divs.split(",")
    grouped_divs = {d for divs in groups.values() for d in divs}
    unit_divs = {d for u in COLUMN_UNITS.values() for d in u["divs"]}

    scribal_lines = load_scribal_lines()

    def scribal_for(page_id):
        keys = TXT_KEYS.get(page_id, [page_id.replace("4Q530_", "")])
        lines = [l for k in keys for l in scribal_lines.get(k, [])]
        return "\n".join(lines) if lines else None

    def image_for(name):
        """Path to the exposure to benchmark against, IR first if asked."""
        stem = os.path.join(args.images, f"4Q530_{name}")
        for cand in ([f"{stem}_ir.jpg"] if args.ir else []) + [f"{stem}.jpg"]:
            if os.path.exists(cand):
                return cand
        return ""

    tree = etree.parse(args.xml)
    entries = []
    collected = {}

    for div in tree.iter(f"{TEI}div"):
        if div.get("subtype") != "fragment":
            continue
        frag = div.get("n")
        dip = fragment_text(div, normalized=False)
        if not dip.strip():
            continue
        if frag in grouped_divs or frag in unit_divs:
            collected[frag] = div
            continue

        candidate = image_for(frag)
        entries.append(build_entry(
            f"4Q530_{frag}",
            f"4Q530 (4QEnGiants^b ar) - frg. {frag}",
            f"Book of Giants, 4Q530 fragment {frag}",
            dip, fragment_text(div, normalized=True), [div], candidate,
            scribal=scribal_for(f"4Q530_{frag}")))

    # Divs photographed together on one physical fragment.
    for name, divs in groups.items():
        have = [collected[d] for d in divs if d in collected]
        if not have:
            continue
        candidate = image_for(name)
        entries.append(build_entry(
            f"4Q530_{name}",
            f"4Q530 (4QEnGiants^b ar) - frg. {name}",
            f"Book of Giants, 4Q530 fragment {name}",
            "\n".join(fragment_text(d) for d in have),
            "\n".join(fragment_text(d, normalized=True) for d in have),
            have, candidate,
            scribal=scribal_for(f"4Q530_{name}")))

    # Column-scoped units, scored against composite crops.
    for page_id, unit in COLUMN_UNITS.items():
        have = [collected[d] for d in unit["divs"] if d in collected]
        if not have:
            continue
        frag = unit["divs"][0]
        entries.append(build_entry(
            page_id,
            unit.get("siglum", f"4Q530 (4QEnGiants^b ar) - {page_id[6:]}"),
            unit.get("title", f"Book of Giants, 4Q530 {page_id[6:]}"),
            join_by_line(have), join_by_line(have, normalized=True),
            have, unit["image"], unit["note"],
            scribal=scribal_for(page_id)))

    for e in entries:
        prob = KNOWN_PROBLEMS.get(e["page_id"])
        if prob:
            e["verification_status"] = prob["status"]
            e["problem"] = prob["why"]
            e["image_url"] = ""
        e["source_xml"] = args.xml

    entries.sort(key=lambda e: e["page_id"])
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)

    ready = [e for e in entries
             if e["verification_status"] == "READY_FOR_BENCHMARK"]
    print(f"{len(entries)} units -> {args.out}  "
          f"({len(ready)} ready, {len(entries) - len(ready)} not)")
    print(f"{sum(e['lacuna_count'] for e in entries)} lacunae, "
          f"{sum(e['word_count'] for e in entries)} words total; "
          f"{sum(e['word_count'] for e in ready)} words benchmarkable")
    for e in entries:
        print(f"  {e['page_id']:18s} {e['lines']:2d} lines  "
              f"{e['word_count']:3d} words  {e['lacuna_count']:2d} gaps  "
              f"{e['verification_status']}")


if __name__ == "__main__":
    main()
