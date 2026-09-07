# -*- coding: utf-8 -*-
import json, xml.etree.ElementTree as ET

ref_xml_path = 'transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml'
tree = ET.parse(ref_xml_path)
root = tree.getroot()

ns = {'tei': 'http://www.tei-c.org/ns/1.0'}

diplomatic_texts = []
normalized_texts = []

for section in root.findall('.//tei:div[@type="textpart"][@subtype="section"]', ns):
    sec_num = section.attrib.get('n', '')
    dip_ab = section.find('.//tei:div[@subtype="diplomatic"]/tei:ab', ns)
    norm_ab = section.find('.//tei:div[@subtype="normalized"]/tei:ab', ns)
    
    if dip_ab is not None:
        diplomatic_texts.append("".join(dip_ab.itertext()).strip())
    if norm_ab is not None:
        normalized_texts.append("".join(norm_ab.itertext()).strip())

diplomatic_ground_truth = "\n\n".join(diplomatic_texts)
normalized_ground_truth = "\n\n".join(normalized_texts)

dataset = [
    {
        "page_id": "Vat_lat_629_f3v",
        "siglum": "Vat.lat.629 - Folio 3v",
        "image_url": "transcription/Vat.lat.629_0016_fa_0003v.jpg",
        "section_title": "Isidore of Seville, De ortu et obitu Patrum — Vat.lat.629, Folio 3v (§36–§40)",
        "diplomatic_ground_truth": diplomatic_ground_truth,
        "normalized_ground_truth": normalized_ground_truth,
        "scribal_anomalies": [
            "suspension marks and macrons",
            "tironian et",
            "rubricated initials",
            "two-column caroline-gothic transitional minuscule"
        ],
        "source_xml": "transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v.xml",
        "reference_xml": "transcription/data/raw_xml/Vat.lat.629_0016_fa_0003v_reference.xml",
        "critical_edition": "César Chaparro Gómez (ed.), Isidoro de Sevilla: De Ortu et Obitu Patrum (1985), pp. 163–169",
        "transcribed_by": "Dr. Ken Penner & Demarquis Moss",
        "verification_status": "READY_FOR_BENCHMARK"
    }
]

with open('transcription/data/latin_isidore_transcriptions.json', 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)
print('Successfully generated transcription/data/latin_isidore_transcriptions.json')

with open('latin_isidore_transcriptions.json', 'w', encoding='utf-8') as f:
    json.dump(dataset, f, ensure_ascii=False, indent=2)
print('Successfully generated latin_isidore_transcriptions.json')
