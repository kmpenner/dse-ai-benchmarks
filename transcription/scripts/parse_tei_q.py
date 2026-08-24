"""
TEI XML Ingestion Script for Codex Marchalianus (Q)
Parses Demarquis's Epidoc TEI XML transcription (Codex Marchallianus.xml) into ground-truth benchmark entries.

Usage:
    python transcription/scripts/parse_tei_q.py
"""

import os
import json
import xml.etree.ElementTree as ET

NAMESPACES = {
    'tei': 'http://www.tei-c.org/ns/1.0',
    'xml': 'http://www.w3.org/XML/1998/namespace'
}

def clean_text(text):
    if not text:
        return ""
    return text.replace('\n', ' ').strip()

def parse_ab_element(ab_elem):
    ab_id = ab_elem.attrib.get('{http://www.w3.org/XML/1998/namespace}id', ab_elem.attrib.get('xml:id', ''))
    verse_ref = ab_elem.attrib.get('n', '')
    
    # Extract page ID from xml:id (e.g. Dan.3.24.P784.I1 -> P784)
    page_id = "P784"
    if ab_id:
        parts = ab_id.split('.')
        for p in parts:
            if p.startswith('P') and p[1:].isdigit():
                page_id = p
                break

    words_diplomatic = []
    words_normalized = []
    annotated_tokens = []

    for elem in ab_elem.iter():
        tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
        
        if tag == 'w':
            lemma = elem.attrib.get('lemma', '')
            msd = elem.attrib.get('msd', '')
            
            # Extract text within <w>
            text_inside = "".join(elem.itertext())
            text_inside_clean = clean_text(text_inside)

            # Diplomatic check: Nomina sacra
            nom_sac = elem.find('.//tei:abbr', NAMESPACES)
            if nom_sac is not None:
                abbr_text = "".join(nom_sac.itertext()).strip()
                words_diplomatic.append(abbr_text)
            elif text_inside_clean:
                words_diplomatic.append(text_inside_clean)

            if text_inside_clean:
                words_normalized.append(text_inside_clean)
                annotated_tokens.append({
                    "word": text_inside_clean,
                    "lemma": lemma,
                    "msd": msd
                })

    diplomatic_str = " ".join(words_diplomatic)
    normalized_str = " ".join(words_normalized)

    return {
        "verse_ref": verse_ref,
        "ab_id": ab_id,
        "page_id": page_id,
        "diplomatic_ground_truth": diplomatic_str,
        "normalized_ground_truth": normalized_str,
        "annotated_tokens": annotated_tokens
    }

def parse_codex_marchalianus_xml(xml_path):
    print(f"Parsing TEI XML: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()

    abs_list = root.findall('.//tei:ab', NAMESPACES)
    print(f"Found {len(abs_list)} <ab> verse elements in TEI XML.")

    pages = {}
    for ab in abs_list:
        parsed = parse_ab_element(ab)
        pid = parsed["page_id"]
        if pid not in pages:
            pages[pid] = {
                "page_id": f"Q_{pid}",
                "siglum": f"Codex Marchalianus (Vat. gr. 2125) - Folio/Page {pid}",
                "image_url": f"https://kmpenner.github.io/CodexMarchalianus/Q%20{pid[1:]}.png",
                "verses": [],
                "diplomatic_ground_truth": "",
                "normalized_ground_truth": "",
                "annotated_tokens": [],
                "scribal_anomalies": ["scriptio continua", "lunate sigma", "nomina sacra overline"],
                "transcribed_by": "Demarquis Moss",
                "verification_status": "READY_FOR_BENCHMARK"
            }
        
        pages[pid]["verses"].append(parsed["verse_ref"])
        pages[pid]["annotated_tokens"].extend(parsed["annotated_tokens"])
        
        if pages[pid]["diplomatic_ground_truth"]:
            pages[pid]["diplomatic_ground_truth"] += " " + parsed["diplomatic_ground_truth"]
            pages[pid]["normalized_ground_truth"] += " " + parsed["normalized_ground_truth"]
        else:
            pages[pid]["diplomatic_ground_truth"] = parsed["diplomatic_ground_truth"]
            pages[pid]["normalized_ground_truth"] = parsed["normalized_ground_truth"]

    return list(pages.values())

def main():
    script_dir = os.path.dirname(__file__)
    default_xml = os.path.join(script_dir, "..", "XML Transcription", "Codex Marchallianus.xml")
    default_out = os.path.join(script_dir, "..", "data", "greek_q_transcriptions.json")

    xml_path = os.path.normpath(default_xml)
    out_path = os.path.normpath(default_out)

    if not os.path.exists(xml_path):
        print(f"Error: XML file not found at {xml_path}")
        return

    benchmark_entries = parse_codex_marchalianus_xml(xml_path)
    
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_entries, f, indent=2, ensure_ascii=False)

    print(f"Successfully generated {len(benchmark_entries)} page entries in {out_path}")

if __name__ == "__main__":
    main()
