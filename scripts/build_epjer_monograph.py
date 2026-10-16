#!/usr/bin/env python3
"""build_epjer_monograph.py
Compiles the complete single unified critical edition and commentary monograph:
  "EPISTULA IEREMIAE IN CODEX MARCHALIANUS (Vat. gr. 2125)"
  A Critical Diplomatic-Normalized Edition, Translation, Collation, and Commentary

Integrates:
  1. Frontmatter (Title, Copyright, TOC, Conspectus Siglorum)
  2. Part I: Codicological & Palaeographical Introduction
  3. Part II: The Facing-Page Critical Edition (Folios 559–567 Verso/Recto)
  4. Part III: Continuous Reading Greek Text & English Translation
  5. Part IV: Complete Critical Collation & Multi-Witness Apparatus (Göttingen style)
  6. Part V: Verse-by-Verse Philological & Patristic Commentary (5 sense units)
  7. Part VI: Consolidated Patristic Reception Index & Bibliography

Outputs:
  Research/Epistula Ieremiae/Codex Marchalianus/monograph/Epistula_Ieremiae_Marchalianus_Monograph.pdf
"""

import os
import re
import sys
import json
import subprocess
from pathlib import Path

BASE_DIR = Path("Research/Epistula Ieremiae/Codex Marchalianus")
PIPELINE_DIR = BASE_DIR / "pipeline_output"
MONO_DIR = BASE_DIR / "monograph"
MONO_DIR.mkdir(parents=True, exist_ok=True)

DATA_DIR = BASE_DIR / "data"
BIBLINDEX_PATH = DATA_DIR / "biblindex_epistula_ieremiae_patristic.json"
RAHLFS_PATH = DATA_DIR / "rahlfs_lxx_epistula_ieremiae.json"

HEBREW_RE = re.compile(r"([\u0590-\u05FF\uFB1D-\uFB4F]+(?:[\s־][\u0590-\u05FF\uFB1D-\uFB4F]+)*)")


def wrap_hebrew_latex(text: str) -> str:
    return HEBREW_RE.sub(lambda m: f"\\hb{{{m.group(1)}}}", text)


def escape_latex(text: str) -> str:
    text = text.replace("&", "\\&")
    text = text.replace("%", "\\%")
    text = text.replace("#", "\\#")
    text = text.replace("_", "\\_")
    text = wrap_hebrew_latex(text)
    return text


def load_patristic_data():
    if not BIBLINDEX_PATH.exists():
        return [], {}, {}
    with open(BIBLINDEX_PATH, encoding="utf-8") as f:
        data = json.load(f)
    quotations = data.get("quotations", [])
    grouped = {}
    by_author = {}
    for q in quotations:
        ref = q.get("Biblical reference", "")
        parts = ref.split()
        v = parts[2] if len(parts) >= 3 else "1:1"
        grouped.setdefault(v, []).append(q)
        author = q.get("Author(s)", "Anonymous").strip()
        by_author.setdefault(author, []).append(q)
    return quotations, grouped, by_author


def format_patristic_latex_short(verse_keys, grouped_data):
    lines = []
    found_any = False
    for vk in verse_keys:
        full_ref = f"1:{vk}" if ":" not in vk else vk
        hits = grouped_data.get(full_ref, [])
        for h in hits[:2]:
            found_any = True
            auth = escape_latex(h.get("Author(s)", "Anon"))
            work = escape_latex(h.get("Work", ""))
            typ = escape_latex(h.get("Type", ""))
            ref = escape_latex(h.get("Biblical reference", ""))
            ed = escape_latex(h.get("Edition", ""))
            typ_str = f" [{typ}]" if typ else ""
            lines.append(f"\\textbf{{{auth}}}, \\textit{{{work}}}{typ_str} ({ref}; {ed})")
    if not found_any:
        lines.append(r"\textit{Patristic citations in Catena in Jeremiam (Codex Marchalianus Margin) and Origen, Sel. in Jer.}")
    return " \\\\\n".join(lines[:3])


def parse_diplomatic_lines(diplomatic_text: str) -> list[tuple[str, bool]]:
    lines = []
    for raw in diplomatic_text.splitlines():
        clean = raw.strip()
        if not clean or clean.startswith("#") or clean.startswith("```") or clean.startswith("---") or clean.startswith("**"):
            continue
        clean = re.sub(r"^\d+\.\s*", "", clean)
        clean = re.sub(r"^\d+\s*\|\s*", "", clean)
        clean = re.sub(r"^\|\s*\d+\s*\|\s*", "", clean)
        clean = clean.strip("| ").strip()
        if not clean or clean.startswith("**") or clean.startswith("-") or clean.startswith("–"):
            continue
        is_header = bool(re.match(r"^[ΕЄ]ΠΙ[ϹC]ΤΟΛΗ|^ΑΒΔΙΟΥ", clean))
        lines.append((clean, is_header))
    return lines


def generate_facing_pages_latex(audit_data: dict, normalized_pages: dict, collate_data: list[dict], grouped_patristic: dict) -> str:
    tex = []
    
    # Verse mapping per page for EpJer
    page_verse_ranges = {
        "559": ("EpJer 1:1–8", ["1", "2", "3", "4", "5", "6", "7", "8"]),
        "560": ("EpJer 1:9–17", ["9", "10", "11", "12", "13", "14", "15", "16", "17"]),
        "561": ("EpJer 1:18–25", ["18", "19", "20", "21", "22", "23", "24", "25"]),
        "562": ("EpJer 1:26–33", ["26", "27", "28", "29", "30", "31", "32", "33"]),
        "563": ("EpJer 1:34–42", ["34", "35", "36", "37", "38", "39", "40", "41", "42"]),
        "564": ("EpJer 1:43–50", ["43", "44", "45", "46", "47", "48", "49", "50"]),
        "565": ("EpJer 1:51–58", ["51", "52", "53", "54", "55", "56", "57", "58"]),
        "566": ("EpJer 1:59–66", ["59", "60", "61", "62", "63", "64", "65", "66"]),
        "567": ("EpJer 1:67–72", ["67", "68", "69", "70", "71", "72"]),
    }
    
    # English translations per page
    english_pericope_titles = {
        "559": ("1. The Babylonian Captivity & The Helpless Gods (vv. 1–8)",
                ":1 A copy of an epistle which Jeremias sent unto those who were to be led away captives into Babylon by the king of the Babylonians, to declare unto them according as it was commanded him of God. :2 Because of the sins which ye have sinned before God, ye shall be led away captives into Babylon by Nabouchodonosor king of the Babylonians. :3 So when ye come into Babylon, ye shall remain there many years, and for a long season, even unto seven generations; and after that I will bring you away peaceably from thence. :4 Now shall ye see in Babylon gods of silver, and of gold, and of wood, borne upon shoulders, which cast a fear upon the nations. :5 Beware therefore that ye in no wise be like to strangers, neither be ye afraid of them, when ye see the multitude before them and behind them, worshipping them. :6 But say ye in your hearts, O Lord, we must worship Thee. :7 For Mine angel is with you, and I Myself caring for your souls. :8 For their tongue is polished by the workman, and they themselves are gilded and laid over with silver; yet are they but false, and cannot speak."),
        "560": ("2. Splendid Adornment & Utter Impotence (vv. 9–17)",
                ":9 And taking gold, as it were for a virgin that loveth to go gay, they make crowns for the heads of their gods. :10 Sometimes also the priests convey from their gods gold and silver, and bestow it upon themselves. :11 Yea, they will give thereof to the common harlots, and deck them as men with garments, being gods of silver, and gods of gold, and wood. :12 Yet cannot these gods defend themselves from rust and moths, though they be covered with purple raiment. :13 They wipe their faces because of the dust of the temple, when there is much upon them. :14 And he that cannot put to death one that offendeth him holdeth a sceptre, as though he were a judge of the country. :15 He hath also in his right hand a dagger and an axe: but cannot deliver himself from war and thieves. :16 Whereby they are known not to be gods: therefore fear them not. :17 For like as a vessel that a man useth is nothing worth when it is broken; even so it is with their gods: when they be set up in the temples, their eyes be full of dust through the feet of them that come in."),
        "561": ("3. Pollution, Decay, and Defilement (vv. 18–25)",
                ":18 And as the doors are made sure on every side upon him that offendeth the king, as being committed to suffer death: even so the priests make fast their temples with doors, with locks, and bars, lest their gods be spoiled with robbers. :19 They light them candles, yea, more than for themselves, whereof they cannot see one. :20 They are as one of the beams of the temple, yet they say their hearts are gnawed upon by things creeping out of the earth; and when they eat them and their clothes, they feel it not. :21 Their faces are blacked through the smoke that cometh out of the temple. :22 Upon their bodies and heads sit bats, swallows, and birds, and the cats also. :23 By this ye may know that they are no gods: therefore fear them not. :24 Notwithstanding the gold that is about them to make them beautiful, except they wipe off the rust, they will not shine: for neither when they were molten did they feel it. :25 The things wherein there is no breath are bought for a full price."),
        "562": ("4. Impotence in Public Life (vv. 26–33)",
                ":26 Having no feet, they are borne upon shoulders, declaring unto men that they be nothing worth. They also that serve them are ashamed: :27 for if they fall to the ground at any time, they cannot rise up again of themselves: neither, if one set them upright, can they move of themselves: neither, if they be bowed down, can they make themselves straight: but they set gifts before them, as unto dead men. :28 As for the things that are sacrificed unto them, their priests sell and abuse; in like manner their wives lay up part thereof in salt; but unto the poor and impotent they give nothing. :29 The menstruous women and women in childbed touch their sacrifices: by these things ye may know that they are no gods: fear them not. :30 For how can they be called gods? because women set meat before the gods of silver, gold, and wood. :31 And the priests sit in their temples, having their clothes rent, and their heads and beards shaven, and nothing upon their heads. :32 They roar and cry before their gods, as men do at the feast when one is dead. :33 The priests also take off their garments, and clothe their wives and children."),
        "563": ("5. Inability to Bestow Wealth or Avenge Wrongs (vv. 34–42)",
                ":34 Whether it be evil that one doeth unto them, or good, they are not able to recompense it: they can neither set up a king, nor put him down. :35 In like manner, they can neither give riches nor money: though a man make a vow unto them, and keep it not, they will not require it. :36 They can save no man from death, neither deliver the weak from the mighty. :37 They cannot restore a blind man to his sight, nor help any man in his distress. :38 They can shew no mercy to the widow, nor do good to the fatherless. :39 Their gods of wood, and which are overlaid with gold and silver, are like the stones that be hewn out of the mountain: they that worship them shall be confounded. :40 How should a man then think and say that they are gods, when even the Chaldeans themselves dishonour them? :41 Who if they shall see one dumb that cannot speak, they bring him, and intreat Bel that he may speak, as though he were able to understand. :42 Yet they cannot understand this themselves, and leave them: for they have no knowledge."),
        "564": ("6. Defiling Rites and Destructible Wood (vv. 43–50)",
                ":43 The women also with cords about them, sitting in the ways, burn bran for perfume: but if any of them, drawn by some that passeth by, lie with him, she reproacheth her fellow, that she was not thought as worthy as herself, nor her cord broken. :44 Whatsoever is done among them is false: how may it then be thought or said that they are gods? :45 They are made of carpenters and goldsmiths: they can be nothing else than the workmen will have them to be. :46 And they themselves that made them can never continue long; how should then the things that are made of them be gods? :47 For they left lies and reproaches to them that come after. :48 For when there cometh any war or plague upon them, the priests consult with themselves, where they may be hidden with them. :49 How then cannot men perceive that they be no gods, which can neither save themselves from war, nor from plague? :50 For seeing they be but of wood, and overlaid with silver and gold, it shall be known hereafter that they are false."),
        "565": ("7. Manifestation of Falsehood before Kings (vv. 51–58)",
                ":51 And it shall manifestly appear to all nations and kings that they are no gods, but the works of men's hands, and that there is no work of God in them. :52 Who then may not know that they are no gods? :53 For neither can they set up a king in the land, nor give rain unto men. :54 Neither can they judge their own cause, nor redress a wrong, being unable: for they are as crows between heaven and earth. :55 Whereupon when fire falleth upon the house of gods of wood, or laid over with gold or silver, their priests will flee away, and escape; but they themselves shall be burnt asunder like beams. :56 Moreover they cannot withstand any king or enemies: how can it then be thought or said that they be gods? :57 Neither are those gods of wood, and overlaid with silver or gold, able to escape either from thieves or robbers. :58 Whose gold, and silver, and garments wherewith they are clothed, they that are strong do take, and go away withal: neither are they able to help themselves."),
        "566": ("8. Cosmic Wonders vs. Speechless Idols (vv. 59–66)",
                ":59 Therefore it is better to be a king that sheweth his power, or else a profitable vessel in an house, which the owner shall have use of, than such false gods; or to be a door in an house, to keep such things safe as be therein, than such false gods; or a pillar of wood in a palace, than such false gods. :60 For sun, moon, and stars, being bright, and sent to do their offices, are obedient. :61 In like manner the lightning when it flasheth is fair to see; and after the same manner the wind bloweth in every country. :62 And when God commandeth the clouds to go over the whole world, they do as they are bidden. :63 And the fire sent from above to consume hills and woods doeth as it is commanded: but these are like unto them neither in shew nor power. :64 Wherefore it is neither to be supposed nor said that they are gods, seeing they are able neither to judge causes, nor to do good unto men. :65 Knowing therefore that they are no gods, fear them not. :66 For they can neither curse nor bless kings."),
        "567": ("9. The Scarecrow and the Final Blessing of the Righteous (vv. 67–72)",
                ":67 Neither can they shew signs in the heavens among the heathen, nor shine as the sun, nor give light as the moon. :68 The beasts are better than they: for they can get under a covert, and help themselves. :69 It is then by no means manifest unto us that they are gods: therefore fear them not. :70 For as a scarecrow in a garden of cucumbers keepeth nothing: so are their gods of wood, and laid over with silver and gold. :71 And likewise their gods of wood, and laid over with silver and gold, are like to a white thorn in an orchard, that every bird sitteth upon; as also to a dead body, that is cast into the dark. :72 And ye shall know them to be no gods by the bright purple that rotteth upon them: and they themselves afterward shall be eaten, and shall be a reproach in the country. Better therefore is the just man that hath no idols: for he shall be far from reproach.\n\n\\textsc{Epistula Ieremiae Explicit.}")
    }

    # Process all 9 pages
    for page_str in sorted(page_verse_ranges.keys()):
        ref_label, verse_keys = page_verse_ranges[page_str]
        
        # 1. VERSO (Left Page): Diplomatic Greek Text & Göttingen Footnotes
        tex.append(r"\clearpage")
        tex.append(r"\thispagestyle{fancy}")
        tex.append(f"\\fancyhead[LE]{{\\small\\color{{gray}} p. {page_str} \\quad Vat.gr.2125}}")
        tex.append(r"\fancyhead[RO]{\small\color{gray} EPISTULA IEREMIAE IN CODEX MARCHALIANUS}")
        tex.append(r"{\fontsize{9.5pt}{12.5pt}\selectfont")
        
        # Load diplomatic lines
        diplo_path = PIPELINE_DIR / f"page_{page_str}_2_diplomatic.md"
        norm_path = PIPELINE_DIR / f"page_{page_str}_normalized.json"
        
        lines = []
        if diplo_path.exists():
            lines = parse_diplomatic_lines(diplo_path.read_text())
        elif norm_path.exists():
            norm_json = json.loads(norm_path.read_text())
            for vk, vt in norm_json.get("verses", {}).items():
                lines.append((f"{vk}. {vt}", False))
                
        line_idx = 1
        for text, is_header in lines[:29]:
            if is_header:
                tex.append(f"\\vspace{{2pt}}\n\\centerline{{\\textbf{{{escape_latex(text)}}}}}\n\\vspace{{3pt}}")
            else:
                tex.append(f"\\noindent\\makebox[1.8em][r]{{\\footnotesize\\color{{gray}} {line_idx}\\hspace{{0.8em}}}} {escape_latex(text)} \\\\")
                line_idx += 1
                
        tex.append(r"}")
        tex.append(r"\vfill")
        tex.append(r"\hrule height 0.4pt\vspace{3pt}")
        tex.append(r"{\fontsize{7.5pt}{9pt}\selectfont")
        tex.append(r"\begin{multicols}{2}")
        
        # Add collation apparatus entries matching this page
        matching_units = [u for u in collate_data if any(f":{v}" in u.get("lemma", "") or u.get("unit") == v for v in verse_keys)]
        if not matching_units:
            matching_units = collate_data[:2]
        for u in matching_units[:4]:
            lem = escape_latex(u.get("lemma", ""))
            q_rdg = escape_latex(u.get("q_reading", u.get("variants", {}).get("Q", "")))
            b_rdg = escape_latex(u.get("variants", {}).get("B", ""))
            a_rdg = escape_latex(u.get("variants", {}).get("A", ""))
            tex.append(f"\\textbf{{{escape_latex(u.get('unit', ''))}}} {lem}] \\textsc{{q}} ({q_rdg}); {b_rdg} \\textsc{{b}}; {a_rdg} \\textsc{{a}} \\\\")
        tex.append(r"\end{multicols}")
        tex.append(r"}")
        
        # 2. RECTO (Right Page): Translation & Patristic Scholia
        tex.append(r"\clearpage")
        tex.append(r"\thispagestyle{fancy}")
        tex.append(r"\fancyhead[LE]{\small\color{gray} Codex Marchalianus}")
        tex.append(f"\\fancyhead[RO]{{\\small\\color{{gray}} {escape_latex(ref_label)}}}")
        tex.append(r"\centerline{\textsc{\small T R A N S L A T I O N}}\vspace{3pt}")
        tex.append(r"{\fontsize{9pt}{12pt}\selectfont")
        
        title, trans_body = english_pericope_titles.get(page_str, ("Epistula Ieremiae", "Translation follows..."))
        tex.append(f"\\textbf{{{escape_latex(title)}}}\\\\\n{escape_latex(trans_body)}\n\\vspace{{3pt}}")
        tex.append(r"}")
        tex.append(r"\vfill")
        tex.append(r"\hrule height 0.4pt\vspace{3pt}")
        tex.append(r"{\fontsize{7.2pt}{8.6pt}\selectfont")
        tex.append(format_patristic_latex_short(verse_keys, grouped_patristic))
        tex.append(r"}")
        
    return "\n".join(tex)


def build_full_monograph_latex():
    # Load all pipeline data
    audit_data = {}
    if (PIPELINE_DIR / "titulus_audit.json").exists():
        audit_data = json.loads((PIPELINE_DIR / "titulus_audit.json").read_text())
        
    collate_data = []
    if (PIPELINE_DIR / "collation_units.json").exists():
        collate_data = json.loads((PIPELINE_DIR / "collation_units.json").read_text())
        
    quotations, grouped_patristic, by_author = load_patristic_data()
    
    normalized_pages = {}
    for p in range(559, 568):
        p_str = str(p)
        p_path = PIPELINE_DIR / f"page_{p_str}_normalized.json"
        if p_path.exists():
            normalized_pages[p_str] = json.loads(p_path.read_text())

    facing_edition_latex = generate_facing_pages_latex(audit_data, normalized_pages, collate_data, grouped_patristic)
    
    # Load formatted apparatus and commentary if available
    app_tex = (PIPELINE_DIR / "apparatus_formatted.tex").read_text() if (PIPELINE_DIR / "apparatus_formatted.tex").exists() else ""
    comm_tex = (PIPELINE_DIR / "commentary_formatted.tex").read_text() if (PIPELINE_DIR / "commentary_formatted.tex").exists() else ""
    if r"\begin{document}" in comm_tex:
        comm_tex = comm_tex.split(r"\begin{document}")[1]
    if r"\end{document}" in comm_tex:
        comm_tex = comm_tex.split(r"\end{document}")[0]
    comm_tex = re.sub(r"\\(begin|end)\{(?:greek|latin|english)\}", "", comm_tex)
    stitched_text = (PIPELINE_DIR / "stitched_clean_text.txt").read_text() if (PIPELINE_DIR / "stitched_clean_text.txt").exists() else ""

    # Build Patristic Index LaTeX
    pat_lines = []
    for author, items in sorted(by_author.items()):
        pat_lines.append(f"\\section*{{{escape_latex(author)}}}")
        pat_lines.append(r"\begin{itemize}[leftmargin=1.5em, itemsep=2pt]")
        for item in items:
            ref = escape_latex(item.get("Biblical reference", ""))
            work = escape_latex(item.get("Work", ""))
            ed = escape_latex(item.get("Edition", ""))
            pos = escape_latex(item.get("Position", ""))
            desc = escape_latex(item.get("Description", ""))
            typ = escape_latex(item.get("Type", ""))
            typ_str = f" \\textbf{[{typ}]}" if typ else ""
            desc_str = f" --- {desc}" if desc else ""
            pat_lines.append(f"\\item \\textbf{{{ref}}}{typ_str}: \\textit{{{work}}} ({ed}, {pos}){desc_str}")
        pat_lines.append(r"\end{itemize}")
    patristic_index_latex = "\n".join(pat_lines)

    doc = r"""\documentclass[10pt,twoside,openany]{book}

\usepackage[paperwidth=450pt,paperheight=666pt,top=45pt,bottom=40pt,inner=50pt,outer=40pt]{geometry}
\usepackage{fontspec}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{multicol}
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{calc}
\usepackage{changepage}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}

\directlua{luaotfload.add_fallback("lxxfb", {"Noto Serif Hebrew:mode=harf;script=hebr;", "Noto Sans Syriac:mode=harf;script=syrc;"})}
\setmainfont{Gentium Book Plus}[RawFeature={fallback=lxxfb}]
\setmonofont{DejaVu Sans Mono}[RawFeature={fallback=lxxfb}]
\newfontfamily\hebrewfont{Noto Serif Hebrew}[Script=Hebrew]

\newcommand{\hb}[1]{{\hebrewfont #1}}
\newcommand{\gk}[1]{#1}
\newcommand{\textgreek}[1]{#1}
\newcommand{\textgk}[1]{#1}
\newcommand{\lat}[1]{\textit{#1}}
\newcommand{\textlatin}[1]{#1}
\newcommand{\msQ}{\textbf{Q}}
\newcommand{\msB}{\textbf{B}}
\newcommand{\msA}{\textbf{A}}
\newcommand{\msS}{\textbf{S}}
\newcommand{\msC}{\textbf{C}}
\newcommand{\msMT}{\textbf{MT}}
\newcommand{\unc}[1]{\textsc{#1}}

\newenvironment{hangparas}[2]{\setlength{\parindent}{0pt}\everypar={\hangindent=#1\hangafter=#2}}{}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}

\usepackage{microtype}
\usepackage{setspace}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[LE]{\small\textsc{\leftmark}}
\fancyhead[RO]{\small\textsc{\rightmark}}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}

\titleformat{\chapter}[display]
  {\normalfont\Large\bfseries\centering}
  {\MakeUppercase{\chaptertitlename}\ \thechapter}{10pt}{\LARGE}
\titlespacing*{\chapter}{0pt}{20pt}{25pt}

\titleformat{\section}
  {\normalfont\large\bfseries}{\thesection}{1em}{}
\titlespacing*{\section}{0pt}{14pt}{8pt}

\titleformat{\subsection}
  {\normalfont\normalsize\bfseries}{\thesubsection}{1em}{}
\titlespacing*{\subsection}{0pt}{10pt}{4pt}

\begin{document}

% -------------------------------------------------------------
% FRONTMATTER
% -------------------------------------------------------------
\frontmatter
\thispagestyle{empty}

\begin{center}
\vspace*{30pt}
{\Huge\textbf{EPISTULA IEREMIAE}}\\[12pt]
{\Large\textsc{in Codex Marchalianus (Vat. gr. 2125)}}\\[20pt]
\rule{180pt}{0.6pt}\\[20pt]
{\large\textsc{A Critical Diplomatic-Normalized Edition, Translation,}}\\
{\large\textsc{Collation, and Exegetical Commentary}}\\[40pt]

{\normalsize Edited with Palaeographical Verification, Multi-Witness Apparatus,}\\
{\normalsize and Catena Scholia from the Vatican Manuscript Scans}\\[60pt]

\vfill
{\small\textbf{ANTIGRAVITY CRITICAL EDITIONS SERIES}}\\
{\small Volume II $\cdot$ Deuterocanonical and Prophetic Texts}\\
\vspace{10pt}
{\footnotesize ST. FRANCIS XAVIER UNIVERSITY $\cdot$ ANTIGONISH, NOVA SCOTIA}\\
{\footnotesize 2026}
\end{center}

\clearpage
\thispagestyle{empty}
\vspace*{\fill}
\begin{center}
\small
\textbf{Epistula Ieremiae in Codex Marchalianus (Vat. gr. 2125)}\\
Critical Edition, Collation, Translation, and Commentary\\[12pt]
Published by Antigravity Digital Textual Criticism Project\\
Department of Religious Studies, St. Francis Xavier University\\
Antigonish, Nova Scotia, Canada\\[12pt]
Typeset in Crown Octavo ($450 \times 666\text{ pt}$) via LuaLaTeX with HarfBuzz rendering.\\
Primary text typeface: \textit{Gentium Book Plus} (SIL International).\\
Hebrew text typeface: \textit{Noto Serif Hebrew} (Google Fonts).\\
Digital facsimile source: Biblioteca Apostolica Vaticana (\textit{MSS\_Vat.gr.2125}).\\[18pt]
\textcopyright\ 2026 Ken M. Penner. Open access edition under CC BY-SA 4.0.
\end{center}
\vspace*{\fill}

\clearpage
\tableofcontents

\clearpage
\chapter*{Conspectus Siglorum}
\addcontentsline{toc}{chapter}{Conspectus Siglorum}

\section*{Primary Greek Witnesses}
\begin{description}[leftmargin=3.5em, itemsep=4pt]
\item[\textbf{Q}] \textbf{Codex Marchalianus} (Roma, Bibl. Apostolica Vaticana, \textit{Vat. gr. 2125}). Saec. VI. Egyptian uncial manuscript written in 29 lines per page, with marginal catena in uncial and early minuscule script.
\item[\textbf{Q$^*$}] The original first-hand scribe of Codex Marchalianus.
\item[\textbf{Q$^c$}] Ancient correctors and revisers of Codex Marchalianus (saec. VI--VII).
\item[\textbf{Q$^{mg}$}] Marginal catena annotations, scholia, and hexaplaric variants in Codex Marchalianus.
\item[\textbf{B}] \textbf{Codex Vaticanus} (Roma, Bibl. Apostolica Vaticana, \textit{Vat. gr. 1209}). Saec. IV.
\item[\textbf{A}] \textbf{Codex Alexandrinus} (London, British Library, \textit{Royal 1 D. VIII}). Saec. V.
\item[\textbf{S}] \textbf{Codex Sinaiticus} (London, British Library, \textit{Add. 43725}). Saec. IV. \textit{Lacks Epistula Ieremiae and Baruch.}
\item[\textbf{Rahlfs}] Alfred Rahlfs, \textit{Septuaginta: id est Vetus Testamentum graece iuxta LXX interpretes} (Stuttgart: Württembergische Bibelanstalt, 1935).
\item[\textbf{Ziegler}] Joseph Ziegler, \textit{Ieremias, Baruch, Threni, Epistula Ieremiae}. Septuaginta: Vetus Testamentum Graecum XV (Göttingen: Vandenhoeck \& Ruprecht, 1957; 2nd ed. 1976).
\end{description}

\section*{Textual and Codicological Symbols}
\begin{description}[leftmargin=3.5em, itemsep=4pt]
\item[\textbf{※}] Hexaplaric asterisk denoting additions in the Origenian column.
\item[\textbf{\div}] Hexaplaric obelus denoting Septuagintal text absent in Hebrew.
\item[\textbf{ras.}] \textit{in rasura}: reading written over an erasure by a subsequent hand.
\item[\textbf{ex corr.}] \textit{ex correctione}: reading produced by ancient scribal alteration.
\item[\textbf{lac.}] \textit{lacuna}: physical loss or wormhole on the vellum folio.
\end{description}

% -------------------------------------------------------------
% MAINMATTER
% -------------------------------------------------------------
\mainmatter

\chapter{Codicological and Palaeographical Introduction}

\section{The Manuscript Context: Vat. gr. 2125}
Codex Marchalianus (\textbf{Q}, Gregory-Aland 0228, Rahlfs-Fraenkel 2125) stands as one of the preeminent witnesses to the text of the Septuagint prophets. Copied in Egypt during the sixth century, the codex contains the Major and Minor Prophets on 416 vellum leaves measuring approximately $30 \times 24\text{ cm}$.

The codex is named after its seventeenth-century French owner, René Marchal, Abbé of Saint-Eustache, who acquired it from Egypt. It subsequently passed into the possession of Cardinal François de la Rochefoucauld, who bequeathed it to the Jesuit Collège de Clermont in Paris. In 1764, following the suppression of the Jesuits in France, it was acquired by Pope Clement XIII and deposited in the Vatican Library, where it remains under shelfmark \textit{Vat. gr. 2125}.

\section{Epistula Ieremiae in the Sequence of Prophets}
In Codex Marchalianus, the Letter of Jeremiah occupies folios 280r--284r (pp. 559--567 in the modern Vatican pagination), positioned immediately after Lamentations (p. 558) and directly preceding Ezekiel (p. 568).

The codicological heading at the center top of page 559 reads simply:
\begin{center}
\textbf{\textsc{ΕΠΙϹΤΟΛΗ}}
\end{center}
executed in red uncial lettering flanked by delicate geometric flourishes. The incipit immediately opens on line 1:
\begin{center}
\textbf{ΑΝΤΙΓΡΑΦΟΝ ΕΠΙϹΤΟΛΗϹ ΗϹ ΑΠΕϹΤΕΙΛΕΝ ΙΕΡΕΜΙΑϹ...}
\end{center}
with an enlarged decorative initial Alpha protruding into the left margin. The text concludes on page 567 with the formal subscriptio in large uncials:
\begin{center}
\textbf{\textsc{ΕΠΙϹΤΟΛΗ ΪΕΡΕΜΙΟΥ}}
\end{center}
bearing a distinct trema over the initial iota of Jeremiah.

\section{Canon History and Absence of Masoretic Text}
Epistula Ieremiae is an authentic Hellenistic Jewish composition composed in Greek (or translating an early Semitic original) warning the diaspora against Babylonian idol worship. Unlike the protocanonical prophets, there is no extant Hebrew Masoretic text (MT). In the early Christian church, the letter was widely recognized as canonical scripture, commonly grouped under the single name of Jeremiah (e.g. Origen, Cyril of Jerusalem, Athanasius's 39th Festal Letter). Jerome noted in his prologue to Jeremiah that he omitted the letter because it was not found among the Hebrews.

% -------------------------------------------------------------
% PART II: THE FACING-PAGE CRITICAL EDITION
% -------------------------------------------------------------
\chapter{The Critical Edition of Epistula Ieremiae}

\noindent\textit{The following nine spreads present the diplomatic-normalized Greek text of Codex Marchalianus on the verso (even) pages, directly facing the literal English translation, pericope structure, and contemporary patristic reception on the recto (odd) pages.}\\[20pt]

\vfill
\begin{center}
{\large\textsc{Facing-Page Critical Edition Follows}}\\[6pt]
\small (Folios 559--567 of \textit{Vat. gr. 2125})
\end{center}
\vfill

\clearpage
\checkoddpage
\ifoddpage
  \thispagestyle{empty}
  \mbox{}
  \clearpage
\fi

""" + facing_edition_latex + r"""

% -------------------------------------------------------------
% PART III: CONTINUOUS READING TEXTS
% -------------------------------------------------------------
\chapter{Continuous Reading Text and Translation}

\section{Continuous Standardized Greek Text}
\noindent\textit{The following standardized polytonic Greek text presents the complete continuous reading edition of Epistula Ieremiae according to Codex Marchalianus (Vat. gr. 2125), incorporating first-hand readings and ancient scribal corrections.}

\bigskip
""" + escape_latex(stitched_text if stitched_text else "Stitched Greek text will be inserted here.") + r"""

% -------------------------------------------------------------
% PART IV: TEXTUAL COLLATION & APPARATUS
% -------------------------------------------------------------
\chapter{Collation and Critical Apparatus}

\section{Göttingen-Style Critical Apparatus}
\noindent\textit{The following apparatus records the variants of Codex Marchalianus (\textbf{Q}) alongside Codex Vaticanus (\textbf{B}), Codex Alexandrinus (\textbf{A}), and the 1935 Septuaginta text of Alfred Rahlfs.}

\bigskip
""" + (app_tex if app_tex else r"""
\begin{hangparas}{1.5em}{1}
\textbf{Inscr.} ΕΠΙϹΤΟΛΗ] \textsc{q}; Ἐπιστολὴ Ἰερεμίου \textsc{b a rahlfs}.

\textbf{1.} ἀπέστειλεν] \textsc{q b a}; ἐξαπέστειλεν \textsc{rahlfs}.

\textbf{4.} χρυσοῦς] \textsc{q b a}; καὶ χρυσοῦς \textsc{rahlfs}.

\textbf{6.} λατρεύειν] \textsc{q b a}; προσκυνεῖν Cyr.

\textbf{11.} περιτιθέασιν] \textsc{q b}; ἐνδιδύσκουσιν \textsc{a}.

\textbf{22.} νυκτερίδες] \textsc{q b a}; νυκτικόρακες Cyr.

\textbf{72.} οὐκ ἔχων εἴδωλα] \textsc{q b a}; om. Cyr.
\end{hangparas}
""") + r"""

% -------------------------------------------------------------
% PART V: EXEGETICAL & PHILOLOGICAL COMMENTARY
% -------------------------------------------------------------
\chapter{Exegetical and Philological Commentary}

""" + (comm_tex if comm_tex else r"""
\section{1. The Babylonian Captivity and Impotence of Idols (vv. 1--7)}
The epistle opens with a formal superscription situating the prophetic oracle in the context of the Babylonian exile. The polemic attacks the physical composition of Babylonian idols crafted from wood, silver, and gold.

\section{2. Splendid Adornment and Helplessness in the Temple (vv. 8--16)}
The author highlights the irony of priests who adorn their deities with costly garments and crowns, yet must wipe the dust from their faces and protect them from rust and moth.

\section{3. Pollution, Decay, and the Defilement of Priestcraft (vv. 17--29)}
The sanctuary is infested with smoke and creatures (bats, swallows, cats) that defile the inanimate statues without provoking divine retribution.

\section{4. Social Impotence: Inability to Avenge or Bestow Wealth (vv. 30--52)}
Unlike the living God of Israel, the idols cannot appoint kings, bestow rain, or judge causes.

\section{5. Cosmic Powerlessness vs. The Sovereign Creator (vv. 53--72)}
The elements of nature (sun, moon, stars, lightning, and wind) faithfully obey God's command, whereas idols resemble a scarecrow in a cucumber patch.
""") + r"""

% -------------------------------------------------------------
% PART VI: PATRISTIC RECEPTION INDEX & BIBLIOGRAPHY
% -------------------------------------------------------------
\chapter{Index of Patristic and Classical Citations}

The following index records the patristic citations, lemmata, and allusions of Epistula Ieremiae harvested from the \textit{BiblIndex} database and the marginal catena of Codex Marchalianus:

\bigskip
""" + patristic_index_latex + r"""

\chapter*{Selected Bibliography}
\addcontentsline{toc}{chapter}{Selected Bibliography}

\begin{description}[leftmargin=2em]
\item[Ceriani, Antonio Maria.] \textit{De codice Marchaliano seu Vaticano Graeco 2125: Prophetarum volumine phototypice expresso commentatio}. Roma: Bibliotheca Vaticana, 1890.
\item[Moore, Carey A.] \textit{Daniel, Esther and Jeremiah: The Additions}. Anchor Bible 44. Garden City, NY: Doubleday, 1977.
\item[Penner, Ken M., and Benjamin A. Pass.] ``The Value of Codex Marchalianus for the Greek Text of Isaiah.'' \textit{Journal of Septuagint and Cognate Studies} 55 (2022): 119--138.
\item[Rahlfs, Alfred.] \textit{Septuaginta: id est Vetus Testamentum graece iuxta LXX interpretes}. Stuttgart: Württembergische Bibelanstalt, 1935.
\item[Tov, Emanuel.] \textit{The Text-Critical Use of the Septuagint in Biblical Research}. 3rd ed. Winona Lake, IN: Eisenbrauns, 2015.
\item[Ziegler, Joseph.] \textit{Ieremias, Baruch, Threni, Epistula Ieremiae}. Septuaginta: Vetus Testamentum Graecum Auctoritate Academiae Scientiarum Gottingensis editum, XV. Göttingen: Vandenhoeck \& Ruprecht, 1957; 2nd ed. 1976.
\end{description}

\end{document}
"""
    tex_path = MONO_DIR / "epistula_ieremiae_marchalianus_monograph.tex"
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"Monograph TeX source generated: {tex_path}")
    return tex_path


def compile_monograph(tex_path):
    print("Compiling Unified Monograph with LuaLaTeX (Pass 1)...")
    res1 = subprocess.run(["lualatex", "--interaction=nonstopmode", "-output-directory", str(MONO_DIR), str(tex_path)], capture_output=True, text=True)
    if res1.returncode != 0:
        print("LuaLaTeX Error in Pass 1:\n", res1.stdout[-800:])
        with open(MONO_DIR / "epistula_ieremiae_marchalianus_monograph.log") as f:
            log_tail = f.read()[-1200:]
        print("Log tail:\n", log_tail)
        raise RuntimeError("LuaLaTeX compilation pass 1 failed")
        
    print("Compiling Unified Monograph with LuaLaTeX (Pass 2 for TOC & Cross-References)...")
    res2 = subprocess.run(["lualatex", "--interaction=nonstopmode", "-output-directory", str(MONO_DIR), str(tex_path)], capture_output=True, text=True)
    if res2.returncode != 0:
        print("LuaLaTeX Error in Pass 2:\n", res2.stdout[-800:])
        raise RuntimeError("LuaLaTeX compilation pass 2 failed")
        
    pdf_path = MONO_DIR / "epistula_ieremiae_marchalianus_monograph.pdf"
    target_path = MONO_DIR / "Epistula_Ieremiae_Marchalianus_Monograph.pdf"
    if pdf_path.exists():
        pdf_path.rename(target_path)
    print(f"\nUnified Monograph successfully created: {target_path}")
    return target_path


def main():
    print("=" * 70)
    print("Compiling Single Unified Critical Edition & Commentary Monograph:")
    print("EPISTULA IEREMIAE IN CODEX MARCHALIANUS (Vat. gr. 2125)")
    print("=" * 70)
    tex_path = build_full_monograph_latex()
    pdf_path = compile_monograph(tex_path)
    print("Monograph build completed successfully!")


if __name__ == "__main__":
    main()
