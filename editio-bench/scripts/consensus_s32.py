#!/usr/bin/env python3
"""Step-1 (catalogue) ground truth for the Hebrew page Vat. ebr. 32 f. 52v.

Ruling (Ken, 2026-12-14): "both". The KTIV facts are the authority; a per-element majority of
three models (the 2026-10-13 method, consensus_v2.py) fills the msDesc elements KTIV does not
settle. Where a model majority contradicts a KTIV fact, KTIV wins and the conflict is logged.

Models approved by Ken 2026-12-14 (about $0.45): gemini-4-neon, claude-opus-5.5, gpt-6.3-astra
(the three best v2.1 catalogue-k runs without Fable). Effort none; astra escalates to minimal.

    set -a; . ../openrouter.env; set +a; python3 scripts/consensus_s32.py
"""
from __future__ import annotations

import asyncio
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "scripts"))

import httpx  # noqa: E402
import consensus_v2 as C  # noqa: E402
import score_v2 as S  # noqa: E402
from editio_bench.phase_bench import _answer  # noqa: E402
from editio_bench.translate import OpenRouterClient  # noqa: E402
from editio_bench.cache import Cache  # noqa: E402

MODELS = ["google/gemini-4-neon", "anthropic/claude-opus-5.5", "openai/gpt-6.3-astra"]
EFFORT = "none"
OUT = HERE / "data/v2/s32/consensus"
IMAGE = HERE / "data/v2/images/vatebr32_f52v.jpg"
BID = "v2-s32-catalogue"

SKELETON = """<msDesc xmlns="http://www.tei-c.org/ns/1.0" xml:id="V32" xml:lang="en">
  <msIdentifier>
    <country>…</country>
    <settlement>…</settlement>
    <repository>…</repository>
    <idno type="shelfmark">…</idno>
    <altIdentifier type="KTIV"><idno>…</idno></altIdentifier>
  </msIdentifier>
  <msContents>
    <!-- 1: Leviticus Rabbah; 2: the responsa; 3: Sifre Numbers; 4: Sifre Deuteronomy -->
    <msItem n="1"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
    <msItem n="2"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
    <msItem n="3"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
    <msItem n="4"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
  </msContents>
  <physDesc>
    <objectDesc form="…">
      <supportDesc material="…">
        <support>…</support>
        <extent><measure unit="leaf" quantity="…"/></extent>
        <condition>…</condition>
      </supportDesc>
      <layoutDesc><layout columns="…" writtenLines="…"/></layoutDesc>
    </objectDesc>
    <handDesc>
      <!-- h1: the main scribe; h2: the hand of ff. 38v–39r -->
      <handNote xml:id="h1" scope="…" script="…">…</handNote>
      <handNote xml:id="h2" scope="…" script="…">…</handNote>
    </handDesc>
    <additions>…</additions>
  </physDesc>
  <history>
    <origin><origPlace>…</origPlace><origDate notBefore="…" notAfter="…">…</origDate></origin>
    <provenance>…</provenance>
  </history>
  <additional>
    <listBibl>
      <!-- 1: the facsimile; 2: the Vatican catalogue of 2008 -->
      <bibl n="1"><editor>…</editor><title>…</title><date when="…"/></bibl>
      <bibl n="2"><editor>…</editor><title>…</title><date when="…"/></bibl>
    </listBibl>
  </additional>
</msDesc>"""

FACTS = """FACTS (from the National Library of Israel's KTIV catalogue records for this manuscript, translated from Hebrew):

Whole manuscript: Vatican, Biblioteca Apostolica Vaticana, Vat. ebr. 32. KTIV system number 990001986900205171. Title "Collection of midrash". 11th century. 115 leaves. Page 1a was not photographed because it is very faded. Published in facsimile with an introduction [by D. Rosenthal], Makor, Jerusalem 1972 (5732). Catalogued by Assemani (Rome 1756), Cassuto (Codices Vaticani Hebraici, 1956), and in Hebrew Manuscripts in the Vatican Library: Catalogue, ed. Benjamin Richler, palaeographical and codicological descriptions by Malachi Beit-Arié with Nurit Pasternak (Città del Vaticano 2008, Studi e Testi 438).

Part 1: Midrash Rabbah (Leviticus), ff. 1a–38a. Lacks a little at the beginning; two leaves missing after f. 6 and two after f. 22. At the end: "Ended is the aggadah of Vayikra Rabbah". On f. 38a the copyist added a liturgical grace after meals, acrostic, whose last lines apparently mark the letters of the name "Olshargo bar Levi". Scribe: Judah ben Moses. Former owner: Olshargo ben Levi.

Part 2: on ff. 38b–39a, in a different hand: a responsum of Paltoi Gaon on rolling the Torah scroll, and the answers that "our master Meshullam" (Meshullam ben Kalonymus) gave to heretics, with the colophon of their copyist: "Judah bar Moses wrote [them] for R. Olshargo bar Levi".

Part 3–4: Sifre, ff. 39b–115b: Sifre on Numbers (ff. 39b–77b) and on Deuteronomy (ff. 78a–115b). The name "Sifre" was written on f. 39a, originally blank. With marginal notes and corrections. Used for variant readings in the Sifre Numbers edition (Leipzig 1917); base text of Finkelstein's Sifre Deuteronomy (Berlin 1939/40) and of M. Kahana's Sifre Numbers (Jerusalem 2011, 2015).

Script (MiDRASH project classification; BiblIA dataset): Italian. The page shown (f. 52v) is written in one column of 46 lines."""

RULES = """Rules:
- Replace every … with a value from the facts or the image. Invent nothing. If the facts do not support an attribute's value, delete the attribute; if they do not support an element's content, leave the element empty.
- Keep the skeleton: do not add, remove, rename or reorder elements.
- Attribute values: years as four digits (1001, 1972); @form codex, roll or leaf; @material parch, paper or mixed; @scope sole, major or minor; @script square, semi-cursive or cursive; @mainLang an ISO 639 code; @from/@to folio numbers with r or v (1r, 38r); @columns, @writtenLines, @quantity whole numbers.
- Element content: a short English phrase, not a sentence.
- Return only the <msDesc> element, in one ```xml block."""

PROMPT = ("CATALOGUING TASK. The image is f. 52v of Vatican Library, Vat. ebr. 32 (a Hebrew manuscript of rabbinic midrash). "
          "Using the facts below and the image, catalogue the whole manuscript as a TEI P5 <msDesc> that fills this skeleton.\n\n"
          + SKELETON + "\n\n" + RULES + "\n\n" + FACTS)

# KTIV-authoritative values (field path as in score_v2.fields_of -> value). Override the vote; conflicts logged.
KTIV = {
    "msIdentifier/settlement": "Vatican City",
    "msIdentifier/repository": "Biblioteca Apostolica Vaticana",
    "msIdentifier/idno": "Vat. ebr. 32",
    "msIdentifier/altIdentifier/idno": "990001986900205171",
    "physDesc/objectDesc/supportDesc/extent/measure@quantity": "115",
    "physDesc/objectDesc/layoutDesc/layout@columns": "1",
    "physDesc/objectDesc/layoutDesc/layout@writtenLines": "46",
    "msContents/msItem[1]/locus@from": "1r", "msContents/msItem[1]/locus@to": "38r",
    "msContents/msItem[2]/locus@from": "38v", "msContents/msItem[2]/locus@to": "39r",
    "msContents/msItem[3]/locus@from": "39v", "msContents/msItem[3]/locus@to": "77v",
    "msContents/msItem[4]/locus@from": "78r", "msContents/msItem[4]/locus@to": "115v",
    "history/origin/origDate@notBefore": "1001", "history/origin/origDate@notAfter": "1100",
    "additional/listBibl/bibl[1]/date@when": "1972",
    "additional/listBibl/bibl[2]/date@when": "2008",
}


async def ask() -> dict:
    client, cache = OpenRouterClient(), Cache(HERE / ".editio_cache.sqlite")
    async with httpx.AsyncClient(timeout=600) as http:
        res = await asyncio.gather(*[_answer(client, http, m, PROMPT, cache, 0.0, max_tokens=32000,
                                             image_path=str(IMAGE), reasoning_effort=EFFORT) for m in MODELS])
    return {(BID, m): {"text": t, "cost": c, "cached": k, "error": e, "latency_s": round(l, 1), "effort": f}
            for m, (t, c, k, e, l, f) in zip(MODELS, res)}


def main() -> None:
    C.MODELS = MODELS
    answers = asyncio.run(ask())
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    for (_, m), a in answers.items():
        (OUT / "raw" / f"{BID}__{m.replace('/', '__')}.txt").write_text(a["text"] or f"ERROR: {a['error']}", encoding="utf-8")
    res = C.catalogue({"id": BID}, answers, SKELETON)
    conflicts = {}
    for k, v in KTIV.items():
        f = res["fields"].get(k)
        if f is None:
            continue
        if S.norm_value(f.get("value")) != S.norm_value(v):
            conflicts[k] = {"consensus": f.get("value"), "ktiv": v}
        f.update({"value": v, "source": "KTIV"})
    res["gt_xml"] = C.fill_skeleton(SKELETON, res["fields"])
    res["gt_valid"], msg = S.tei_valid(res["gt_xml"], "sourceDesc"); res["gt_schema_errors"] = msg or None
    meta = {"method": "KTIV facts authoritative; per-element majority of three models for the rest; invalid TEI has no vote (Ken ruling 2026-12-14, 'both')",
            "date": date.today().isoformat(), "effort": EFFORT, "prompt": PROMPT,
            "runs": {m: {k: v for k, v in a.items() if k != "text"} for (_, m), a in answers.items()},
            "ktiv_conflicts": conflicts}
    (OUT / "step1_catalogue.json").write_text(json.dumps({**meta, **res}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"voters {res['voters']}; GT valid {res['gt_valid']}; flags {len(res['flags'])}; KTIV conflicts {len(conflicts)}")
    print(f"cost ${sum(a['cost'] or 0 for a in answers.values()):.4f}")


if __name__ == "__main__":
    main()
