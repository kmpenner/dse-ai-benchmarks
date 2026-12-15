"""Build ground truth steps 1-3 for the Hebrew page Vat. ebr. 32 f. 52v (Sifre Numbers).

Inputs (data/v2/s32/sources/): BiblIA ALTO (CC BY-NC-SA 4.0), KTIV record (via MiDRASH viewer data),
Sefaria Wikisource text (CC BY-SA) for trap-finding. Output: data/v2/s32/s32_gt.json (NC-SA, inherits BiblIA).
Plan: docs/editio_bench_hebrew_sifre_plan.md.
"""
import json, re, html, difflib, pathlib, urllib.request

D = pathlib.Path(__file__).resolve().parent.parent / 'data/v2/s32'
SRC = D / 'sources'

# Corrections to BiblIA made against the image (2026-12-14). line -> (biblia, corrected, note)
CORRECTIONS = {46: ("כת' אחד", "כת' אחר", "image: final letter is resh; 'another verse' (כתוב אחר)"),
               2: ("בית המקדש", "בית המיקדש", "image: yod written after mem (checked 2026-12-14)"),
               29: ("עמ' ענו", "עמ' ענן", "image: final nun, 'the cloud' (checked 2026-12-14)")}
# All 46 lines were read against crops of the BAV image on 2026-12-14; these three are the only BiblIA errors found.
# Not corrected (convention): BiblIA writes the divine name as ייי however the scribe abbreviates it (here י'י' or ה').

def lines():
    x = (SRC / 'biblia_Vat.ebr.32_0110_fa_0052v.alto.xml').read_text()
    out = []
    for n, ln in enumerate(re.findall(r'<TextLine([^>]*)>(.*?)</TextLine>', x, re.S), 1):
        t = html.unescape(''.join(re.findall(r'CONTENT="([^"]*)"', ln[1])))
        if n in CORRECTIONS:
            a, b, _ = CORRECTIONS[n]; assert a in t, (n, t); t = t.replace(a, b)
        bl = re.search(r'BASELINE="([^"]*)"', ln[0]).group(1)
        out.append({'n': n, 'text': t, 'baseline': bl})
    return out

def tei(t):
    """BiblIA/MiDRASH marks -> diplomatic TEI layer. (x) inline addition, [] gap, ˙ section dot."""
    t = re.sub(r'\[\]\(([^)]*)\)', r'<subst><del><gap reason="illegible"/></del><add place="inline">\1</add></subst>', t)
    t = re.sub(r'\(([^)]*)\)', r'<add place="inline">\1</add>', t)
    t = t.replace('[]', '<gap reason="illegible"/>')
    return t

# Candidate recitation traps: the manuscript differs from the printed (Wikisource/Venice-derived) text, so a model
# that recites the familiar text instead of reading the page will err. Found by diff 2026-12-14; each must be
# confirmed in Horovitz's apparatus and on the image before it is weighted in the rubric.
TRAPS = [
    {'line': 40, 'ms': "ר' ישמעל או'", 'printed': 'ר׳ שמעון אומר', 'kind': 'attribution', 'note': 'second opinion on the dots over Num 10:35 attributed to R. Ishmael, not R. Simeon',
     'confirmed': True, 'evidence': 'image (ישמעל, no aleph); Horovitz p. 80 l. 8 prints ר\' שמעון אומר, apparatus: מ״ר רבי ישמעאל'},
    {'line': 2, 'ms': 'בית המיקדש', 'printed': 'בית הבחירה', 'kind': 'wording', 'confirmed': True, 'evidence': 'image; Horovitz p. 77 l. 11 בית הבחירה'},
    {'line': 2, 'ms': 'לבני יונדב', 'printed': 'ליונדב', 'kind': 'wording', 'confirmed': True, 'evidence': 'image; Horovitz p. 77 l. 11 ליונדב'},
    {'line': 3, 'ms': "ויהי בשמנים שנה ואר' מאות", 'printed': 'ויהי בשמונים שנה וארבע מאות שנה לצאת בני ישראל', 'kind': 'shortened quotation (1 Kgs 6:1)',
     'confirmed': True, 'evidence': 'image; Horovitz p. 77 ll. 12-13 quotes the verse in full'},
    {'line': 38, 'ms': 'נקוד עליו מפני שאינו מקומו', 'printed': 'נקוד עליו מלמעלה ומלמטה מפני שלא היה זה מקומו', 'kind': 'omission/wording',
     'confirmed': True, 'evidence': 'image; Horovitz p. 80 ll. 6-7, apparatus: ר מפני שאינו מקומו'},
    {'line': 39, 'ms': 'שמונים וחמש אותיות', 'printed': 'פ״ה אותיות', 'kind': 'number written out', 'confirmed': False,
     'note': 'not a variant: Horovitz prints שמונים וחמש too; פ״ה is the Wikisource form only'},
    {'line': 42, 'ms': 'הגיע לו לצידון הלך לבורי הלך לו לאנטוכיא', 'printed': '(shorter list of stations)', 'kind': 'plus in the manuscript', 'confirmed': False,
     'note': 'not a variant against Horovitz, who prints Sidon and <לבירי> (from this MS); the shorter list is Wikisource only'},
    {'line': 46, 'ms': "כת' אחר", 'printed': '(next page)', 'kind': 'BiblIA itself reads אחד here: an HTR/annotator trap'},
]

PISQA = [(81, 1, 6), (82, 6, 22), (83, 22, 37), (84, 37, 46)]  # Horovitz numbering = Sefaria; line ranges (start/end lines shared at boundaries)

def plain(s):
    return re.sub(r'\s+', ' ', re.sub(r'[֑-ׇ]|<[^>]+>|\([^)]*\)', '', s)).strip()

def traps(L):
    out = []
    ms = ' '.join(l['text'] for l in L)
    for p, *_ in PISQA:
        f = SRC / f'sefaria_sifrei_bamidbar_{p}.json'
        if not f.exists():
            req = urllib.request.Request(f'https://www.sefaria.org/api/v3/texts/Sifrei_Bamidbar.{p}?version=hebrew', headers={'User-Agent': 'editio-bench (research)'})
            f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        v = json.loads(f.read_text())['versions'][0]; t = v['text']; t = t if isinstance(t, list) else [t]
        printed = plain(' '.join(t)).split()
        out.append({'pisqa': p, 'printed_source': v['versionTitle'] + ' (' + v.get('license', '') + ')', 'printed_words': len(printed)})
    return out

# Correct answers from the Vatican Library catalogue: B. Richler (ed.), M. Beit-Arié with N. Pasternak,
# Hebrew Manuscripts in the Vatican Library: Catalogue (Studi e Testi 438, 2008), entry Vat. ebr. 32, pp. 21-22
# (read 2026-12-14 from the archive.org OCR text 'vaticanhebmss_djvu.txt'). KTIV cites this catalogue; where KTIV
# is less exact (it names Judah ben Moses as scribe of Leviticus Rabbah) the catalogue is followed.
CATALOGUE_2008 = {
    'msContents/msItem[1]/title': 'Midrash Leviticus Rabbah',
    'msContents/msItem[2]/title': 'Polemical responsa to the minim (Christians) by Meshullam ben Kalonymus',
    'physDesc/objectDesc/supportDesc/condition': 'One page missing at the beginning; f. 1r partly obliterated; two leaves missing after f. 6 and two after f. 22',
    'physDesc/objectDesc/layoutDesc/layout@writtenLines': None,
    'physDesc/handDesc/handNote[1]': 'Scribe 2 of six: ff. 14r-38r and 39v-72v (including f. 52v); early Italian square script',
    'physDesc/handDesc/handNote[2]': 'Scribe 3, Judah ben Moses: ff. 38v-39r, written on blank pages, with a colophon saying he copied them for Ulsherago ben Levi',
    'physDesc/additions': 'Grace after Meals (piyyut by Ulsherago ben Levi, per its acrostic) added by scribe 2 on f. 38r, followed by an addition in another hand and a responsum of Paltoi Gaon in yet another; Hebrew title "Sifrei" on f. 39r, originally blank',
    'history/origin/origPlace': 'Southern Italy',
    'history/origin/origDate': 'early-mid 11th century',
    'history/provenance': 'Copied in part for Ulsherago ben Levi (colophon of scribe 3)',
    'additional/listBibl/bibl[1]/title': 'Facsimile edition, introduction by D. Rosenthal (Jerusalem 1972)',
    'additional/listBibl/bibl[2]/editor': 'Benjamin Richler',
}
CATALOGUE_2008_EXTRA = {
    'hands': [{'scribe': 1, 'ff': '1r-14r'}, {'scribe': 2, 'ff': '14r-38r, 39v-72v'}, {'scribe': 3, 'name': 'Judah b. Moses', 'ff': '38v-39r'},
              {'scribe': 4, 'ff': '73r-77v, 82r-83v'}, {'scribe': 5, 'ff': '78r-81v'}, {'scribe': 6, 'ff': '84r-115v'}],
    'dimensions_mm': {'leaf': '325x227', 'written_area': '253-275x178-195'}, 'quires': 'quaternions', 'material': 'parchment',
    'script': 'early Italian square scripts', 'f52v_hand': 'scribe 2',
    'assessment': 'one of the earliest and most accurate extant manuscripts of Sifrei',
}

def corrected(c):
    import copy, sys
    sys.path[:0] = [str(D.parent.parent.parent / 'scripts'), str(D.parent.parent.parent)]
    import consensus_v2 as C, consensus_s32 as X, score_v2 as S
    f = copy.deepcopy(c['fields']); changes = {}
    for k, v in CATALOGUE_2008.items():
        old = f.get(k, {}).get('value')
        if S.norm_value(old) != S.norm_value(v):
            changes[k] = {'was': old, 'now': v}
        f.setdefault(k, {})['value'] = v
    xml = C.fill_skeleton(X.SKELETON, f)
    ok, msg = S.tei_valid(xml, 'sourceDesc')
    return {'gt_xml': xml, 'valid': ok, 'schema_errors': msg or None, 'changes_from_consensus': changes,
            'source': 'Richler & Beit-Arié 2008 (Studi e Testi 438), Vat. ebr. 32', 'extra_facts': CATALOGUE_2008_EXTRA}

def consensus():
    f = D / 'consensus/step1_catalogue.json'
    if not f.exists():
        return None
    c = json.loads(f.read_text())
    return {'file': 'consensus/step1_catalogue.json', 'gt_xml': c['gt_xml'], 'gt_valid': c['gt_valid'], 'voters': c['voters'],
            'gate1_flags': c['flags'], 'ktiv_conflicts': c['ktiv_conflicts'], 'corrected': corrected(c),
            'gate1_notes': ['h1: KTIV names Judah ben Moses as scribe of Leviticus Rabbah (ff. 1r-38r) and as copyist of ff. 38v-39r; that he wrote the Sifre is not stated',
                            'writtenLines=46 is f. 52v only, not a whole-manuscript figure',
                            'bibl 1: Rosenthal wrote the facsimile introduction; he is not its editor, so editor/title are left empty']}

def main():
    L = lines()
    k = json.loads((SRC / 'ktiv_Vat.ebr.32.json').read_text())
    gt = {
        'page': {'shelfmark': 'Vat. ebr. 32', 'folio': '52v', 'text': 'Sifre Numbers', 'range': '§81 (mid) – §84 (beginning); Num 10:32–35',
                 'starts': {'pisqa': 81, 'words': "לו כשהיו יש' מחלקין", 'mid_pisqa': True},
                 'ends': {'pisqa': 84, 'words': "ויאמר מש' קומה ייי כת' אחר", 'mid_pisqa': True, 'continues_on': '53r'},
                 'iiif_manifest': 'https://digi.vatlib.it/iiif/MSS_Vat.ebr.32/manifest.json', 'iiif_canvas': 109,
                 'image_url': 'https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.32/Vat.ebr.32_0110_fa_0052v.jp2/full/full/0/default.jpg',
                 'copyright': '© Biblioteca Apostolica Vaticana. Fetched at run time, never committed.'},
        'licence': 'CC BY-NC-SA 4.0 (derived from BiblIA, Zenodo 5167263). Keep apart from CC BY data.',
        'sources': {'diplomatic': 'BiblIA 1.0 (Stökl Ben Ezra et al. 2021), Vat.ebr.32_0110_fa_0052v.xml, corrected against the image',
                    'catalogue': 'KTIV records via mssearch.midrash.eu data/metadata/Vat.ebr.32.json (fetched 2026-12-14)',
                    'printed_text': 'Sefaria Sifrei Bamidbar, Wikisource version (CC BY-SA), for trap-finding only'},
        'step1_catalogue': {
            'status': 'Ruling (Ken, 2026-12-14): both. These KTIV facts are authoritative; a three-model per-element consensus (2026-10-13 method) fills the msDesc elements KTIV does not settle, and KTIV wins on conflict. Consensus run pending approval.',
            'core_facts': {
                'repository': 'Biblioteca Apostolica Vaticana', 'shelfmark': 'Vat. ebr. 32', 'language': 'Hebrew (rabbinic)',
                'date': '11th century', 'script': 'Italian square (MiDRASH script class איטלקית; BiblIA: Italian)',
                'extent': '115 leaves', 'contents': ["Leviticus Rabbah, ff. 1r–38r (scribe Judah ben Moses)",
                    "Responsa of Paltoi Gaon and of Meshullam ben Kalonymus, ff. 38v–39r", "Sifre Numbers, ff. 39v–77v", "Sifre Deuteronomy, ff. 78r–115v"],
                'title_in_ms': '"ספרי", written on f. 39r, originally blank',
                'first_page': 'f. 1r very faded, not photographed by the IMHM',
                'annotations': 'marginal notes and corrections',
                'previous_owner': 'Olshargo (Alsharago) ben Levi',
                'facsimile': 'Makor, Jerusalem 1972, introduction by D. Rosenthal',
                'editions_using_it': ['Horovitz, Siphre ad Numeros (Leipzig 1917): variant readings', 'Finkelstein, Sifre Deuteronomy (Berlin 1939): base text',
                                      'Kahana, Sifre Numbers (Jerusalem 2011, 2015): base text'],
                'catalogues': ['Assemani 1756', 'Cassuto 1956', 'Richler & Beit-Arié 2008 (Studi e Testi 438)'],
                'page_layout': 'one column, 46 lines on f. 52v'},
            'ktiv_urls': [r.get('url') for r in k.get('ktiv_records', [])],
            'consensus': consensus()},
        'step2_layout': {'columns': 1, 'lines': len(L), 'blocks': ['Main'], 'margins': 'none written on this page',
                         'pisqa_breaks': [{'line': 6, 'mark': "סל' פס'", 'ends': 81}, {'line': 22, 'mark': "סל' פס'", 'ends': 82}, {'line': 37, 'mark': "סל' פס'", 'ends': 83}],
                         'pisqaot': [p for p, *_ in PISQA], 'verses': ['Num 10:32', 'Num 10:33', 'Num 10:34', 'Num 10:35'],
                         'coordinates_note': 'BiblIA baselines fit the current BAV image at the top but drift ~5% lower by the foot of the page; refit before any zone scoring'},
        'step3_diplomatic': {
            'conventions': "MiDRASH/BiblIA: ' abbreviation; ˙ section dot; ייי divine name; [] illegible; (x) inline addition. TEI form in 'tei'.",
            'lines': [{'n': l['n'], 'text': l['text'], 'tei': tei(l['text']), 'baseline': l['baseline']} for l in L],
            'corrections_to_biblia': [{'line': n, 'biblia': a, 'gt': b, 'note': c} for n, (a, b, c) in CORRECTIONS.items()],
            'scribal_corrections': [{'line': 5, 'reading': 'או[](ת)ו', 'tei': tei('או[](ת)ו')}, {'line': 43, 'reading': 'מתרע[](מ)ין', 'tei': tei('מתרע[](מ)ין')}],
            'verification': 'BiblIA text checked against the image only at lines 1, 5–8, 45–46 so far (2026-12-14). Full line-by-line check pending (Hebrew Gate 1).'},
        'printed_comparison': traps(L),
        'trap_candidates': TRAPS,
    }
    (D / 's32_gt.json').write_text(json.dumps(gt, ensure_ascii=False, indent=1))
    print('lines', len(L), 'written', D / 's32_gt.json')

if __name__ == '__main__':
    main()
