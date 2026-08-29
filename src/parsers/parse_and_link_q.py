"""
Parse Codex Marchallianus TEI XML & Link Manuscript Image
SSHRC IDG Project: Generative AI in Digital Humanities Research Methodology
"""

import os
import json
import xml.etree.ElementTree as ET

NAMESPACES = {
    'tei': 'http://www.tei-c.org/ns/1.0',
    'xml': 'http://www.w3.org/XML/1998/namespace'
}

def parse_xml_to_benchmark():
    script_dir = os.path.dirname(__file__)
    xml_path = os.path.join(script_dir, "..", "XML Transcription", "Codex Marchallianus.xml")
    json_path = os.path.join(script_dir, "..", "data", "greek_q_transcriptions.json")
    image_path = os.path.join(script_dir, "..", "Vat.gr.2125_0029_pa_0011_m.jpg")

    xml_path = os.path.abspath(xml_path)
    json_path = os.path.abspath(json_path)
    image_path = os.path.abspath(image_path)

    print(f"Reading TEI XML: {xml_path}")
    tree = ET.parse(xml_path)
    root = tree.getroot()

    abs_list = root.findall('.//tei:ab', NAMESPACES)
    print(f"Found {len(abs_list)} <ab> elements in TEI XML.")

    diplomatic_words = []
    normalized_words = []
    annotated_tokens = []

    for ab in abs_list:
        verse_n = ab.attrib.get('n', '')
        for elem in ab.iter():
            tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
            if tag == 'w':
                lemma = elem.attrib.get('lemma', '')
                msd = elem.attrib.get('msd', '')
                
                # Check for Nomina Sacra
                nom_sac = elem.find('.//tei:abbr', NAMESPACES)
                if nom_sac is not None:
                    abbr_text = "".join(nom_sac.itertext()).strip()
                    diplomatic_words.append(abbr_text)
                else:
                    text_inside = "".join(elem.itertext()).strip()
                    if text_inside:
                        diplomatic_words.append(text_inside)

                text_full = "".join(elem.itertext()).strip()
                if text_full:
                    normalized_words.append(text_full)
                    annotated_tokens.append({
                        "word": text_full,
                        "lemma": lemma,
                        "msd": msd,
                        "verse": verse_n
                    })

    diplomatic_gt = " ".join(diplomatic_words)
    normalized_gt = " ".join(normalized_words)

    entry = {
        "page_id": "Vat_gr_2125_page_11",
        "siglum": "Codex Marchalianus (Vat. gr. 2125)",
        "local_image_path": image_path if os.path.exists(image_path) else "",
        "image_filename": "Vat.gr.2125_0029_pa_0011_m.jpg",
        "section_title": "Codex Marchalianus (Daniel 3:24ff)",
        "diplomatic_ground_truth": diplomatic_gt,
        "normalized_ground_truth": normalized_gt,
        "total_verses": len(abs_list),
        "total_words": len(annotated_tokens),
        "annotated_tokens": annotated_tokens[:50], # Sample tokens
        "scribal_anomalies": [
            "scriptio continua",
            "lunate sigma",
            "nomina sacra overline (θν, κν, κε, θς, πρων, Ϊλημ)"
        ],
        "transcribed_by": "Demarquis Moss",
        "verification_status": "READY_FOR_BENCHMARK"
    }

    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump([entry], f, indent=2, ensure_ascii=False)

    print(f"Successfully generated benchmark dataset at {json_path}")
    print(f"Total Words parsed: {len(annotated_tokens)}")
    print(f"Linked manuscript image: {image_path} (Exists: {os.path.exists(image_path)})")

if __name__ == "__main__":
    parse_xml_to_benchmark()
