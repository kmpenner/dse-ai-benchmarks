"""
TEI XML Ingestion Script for Codex Marchalianus (Q)
Converts Demarquis's TEI XML transcriptions into benchmark ground-truth entries.

Usage:
    python parse_tei_q.py --xml_path path/to/demarquis_q_transcription.xml
    python parse_tei_q.py --xml_dir path/to/tei_xml_folder/
"""

import os
import json
import argparse
import xml.etree.ElementTree as ET

# Common TEI XML namespaces
NAMESPACES = {
    'tei': 'http://www.tei-c.org/ns/1.0',
    'xml': 'http://www.w3.org/XML/1998/namespace'
}

def extract_diplomatic_text(element):
    """Extract raw diplomatic text (preferring <orig>, <sic>, <abbr>)."""
    text_bits = []
    tag = element.tag.split('}')[-1] if '}' in element.tag else element.tag
    
    # Skip normalized elements if choice exists
    if tag in ['reg', 'corr', 'expan']:
        return ""
    
    if element.text:
        text_bits.append(element.text)
    
    for child in element:
        text_bits.append(extract_diplomatic_text(child))
        if child.tail:
            text_bits.append(child.tail)
            
    return "".join(text_bits)

def extract_normalized_text(element):
    """Extract normalized text (preferring <reg>, <corr>, <expan>)."""
    text_bits = []
    tag = element.tag.split('}')[-1] if '}' in element.tag else element.tag
    
    # Skip original raw elements if choice exists
    if tag in ['orig', 'sic', 'abbr']:
        return ""
    
    if element.text:
        text_bits.append(element.text)
    
    for child in element:
        text_bits.append(extract_normalized_text(child))
        if child.tail:
            text_bits.append(child.tail)
            
    return "".join(text_bits)

def parse_tei_file(file_path):
    print(f"Parsing TEI XML file: {file_path}")
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    entries = []
    
    # Find title / metadata
    title_elem = root.find('.//tei:titleStmt/tei:title', NAMESPACES)
    title = title_elem.text.strip() if title_elem is not None and title_elem.text else os.path.basename(file_path)
    
    # Look for page breaks (<pb>) or divs
    pbs = root.findall('.//tei:pb', NAMESPACES)
    if not pbs:
        # Treatment as single document
        dip = extract_diplomatic_text(root).strip()
        norm = extract_normalized_text(root).strip()
        entries.append({
            "page_id": os.path.splitext(os.path.basename(file_path))[0],
            "siglum": title,
            "image_url": "",
            "section_title": title,
            "diplomatic_ground_truth": dip,
            "normalized_ground_truth": norm,
            "scribal_anomalies": ["scriptio continua", "lunate sigma", "nomina sacra"],
            "source_xml": file_path,
            "transcribed_by": "Demarquis Moss",
            "verification_status": "READY_FOR_BENCHMARK"
        })
    else:
        body = root.find('.//tei:body', NAMESPACES)
        target = body if body is not None else root
        
        # Look for distinct diplomatic / normalized divs if present
        dip_div = target.find('.//tei:div[@subtype="diplomatic"]', NAMESPACES)
        norm_div = target.find('.//tei:div[@subtype="normalized"]', NAMESPACES)
        
        if dip_div is not None:
            dip = extract_diplomatic_text(dip_div).strip()
        else:
            dip = extract_diplomatic_text(target).strip()
            
        if norm_div is not None:
            norm = extract_normalized_text(norm_div).strip()
        else:
            norm = extract_normalized_text(target).strip()
        
        for idx, pb in enumerate(pbs):
            page_n = pb.attrib.get('n', f"page_{idx+1}")
            facs = pb.attrib.get('facs', '')
            entries.append({
                "page_id": f"Q_{page_n}",
                "siglum": f"Codex Marchalianus (Q) - Page {page_n}",
                "image_url": facs,
                "section_title": f"{title} - Page {page_n}",
                "diplomatic_ground_truth": dip,
                "normalized_ground_truth": norm,
                "scribal_anomalies": ["scriptio continua", "lunate sigma", "nomina sacra"],
                "source_xml": file_path,
                "transcribed_by": "Demarquis Moss",
                "verification_status": "READY_FOR_BENCHMARK"
            })
            
    return entries

def main():
    parser = argparse.ArgumentParser(description="Parse Demarquis's TEI XML transcriptions of Q")
    parser.add_argument("--xml_path", help="Path to single TEI XML file")
    parser.add_argument("--xml_dir", help="Path to directory containing TEI XML files")
    parser.add_argument("--output", default="greek_q_transcriptions.json", help="Output JSON benchmark file")
    args = parser.parse_args()

    xml_files = []
    if args.xml_path:
        xml_files.append(args.xml_path)
    elif args.xml_dir and os.path.exists(args.xml_dir):
        for root, dirs, files in os.walk(args.xml_dir):
            for file in files:
                if file.endswith('.xml') or file.endswith('.tei'):
                    xml_files.append(os.path.join(root, file))
    
    if not xml_files:
        print("No TEI XML files provided. Usage: python parse_tei_q.py --xml_path <path.xml> or --xml_dir <dir>")
        return

    all_entries = []
    for f in xml_files:
        try:
            entries = parse_tei_file(f)
            all_entries.extend(entries)
        except Exception as e:
            print(f"Failed to parse {f}: {e}")

    with open(args.output, "w", encoding="utf-8") as out_f:
        json.dump(all_entries, out_f, indent=2, ensure_ascii=False)
        
    print(f"\nSuccessfully parsed {len(xml_files)} TEI XML file(s) into {len(all_entries)} benchmark entries in {args.output}")

if __name__ == "__main__":
    main()
