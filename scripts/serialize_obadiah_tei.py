#!/usr/bin/env python3
"""Serialize full TEI XML edition for Obadiah in Codex Marchalianus using Gemini 3.8 Flash."""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.versatile_critical_edition_pipeline import call_model, SYSTEM_PROMPT

runs_dir = Path("/home/kmpenner/projects/Research/Obadiah/Codex Marchalianus/pipeline_output")
stitched_greek = (runs_dir / "complete_stitched_text.md").read_text(encoding="utf-8")
apparatus = (runs_dir / "collation_and_apparatus.md").read_text(encoding="utf-8")
translation = (runs_dir / "literal_translation.md").read_text(encoding="utf-8")

tei_prompt = f"""TEI XML CRITICAL EDITION COMPILATION TASK FOR OBADIAH IN CODEX MARCHALIANUS (Vat. gr. 2125).
Synthesize all materials into an authentic, well-formed, valid TEI P5 XML document:
- Root <TEI xmlns="http://www.tei-c.org/ns/1.0">
- <teiHeader> with <fileDesc>, <titleStmt>, <publicationStmt>, <sourceDesc> with full <msDesc> for Vat. gr. 2125 (pp. 95–97).
- <text><body> containing <div type="edition"> with continuous text from:
{stitched_greek}
- Preserve page milestones (<pb n="95"/>, <pb n="96"/>, <pb n="97"/>), verse milestones (<milestone unit="verse" n="..."/>), and line milestones (<lb n="..."/>).
- Critical apparatus entries using <app>, <lem>, <rdg wit="..."> from:
{apparatus[:4000]}
- Literal English translation in <div type="translation" xml:lang="en"> from:
{translation[:2000]}
Output ONLY the complete TEI XML document inside ```xml ... ```."""

print("Serializing complete TEI XML with Gemini 3.8 Flash...")
res = call_model("google/gemini-3.8-flash", [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": tei_prompt}
], max_tokens=16384)

xml_text = res["text"].strip()
if xml_text.startswith("```xml"):
    xml_text = xml_text[6:]
if xml_text.startswith("```"):
    xml_text = xml_text[3:]
if xml_text.endswith("```"):
    xml_text = xml_text[:-3]
xml_text = xml_text.strip()

out_xml = runs_dir / "obadiah_marchalianus_edition.xml"
out_xml.write_text(xml_text, encoding="utf-8")
print(f"Successfully generated {out_xml} ({len(xml_text):,} bytes)")
