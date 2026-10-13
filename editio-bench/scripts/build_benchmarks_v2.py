#!/usr/bin/env python3
"""Build editio-bench v2 (Codex Marchalianus, Isaiah, p. 175) from Ken's edition files.

Design: docs/editio_bench_v2_design.md. Rulings: LEDGER §2 (2026-10-13).

Reads the edition sources in Research/Isaiah/Codex Marchalianus/ and writes
  data/benchmarks_v2.json   tasks in the v1 schema, so `editio-bench phase
                            --benchmarks data/benchmarks_v2.json` runs them
  data/v2/p175_gt.json      structured ground truth for the deterministic scorers

Every value taken from a source file is asserted against what the design doc
records, so an edit to the edition shows up here as a failed build, not as a
silently changed benchmark.

    python3 scripts/build_benchmarks_v2.py [--src DIR]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # editio-bench/
DEFAULT_SRC = Path.home() / "projects/Research/Isaiah/Codex Marchalianus"
VERSES = [f"1:{v}" for v in range(16, 25)]

PAGE = {
    "page": 175,
    "range": "Isa 1:16b–24a",
    "starts": {"verse": "1:16", "word": "γένεσθε", "mid_verse": True},
    "ends": {"verse": "1:24", "word": "ὑπεναντίοις", "breaks_after": "ὑπενα-",
             "mid_verse": True, "mid_word": True},
    "iiif_manifest": "https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json",
    "iiif_canvas": 356,
    "image_url": "https://digi.vatlib.it/iiifimage/MSS_Vat.gr.2125/"
                 "Vat.gr.2125_0357_pa_0175.jp2/full/3103,/0/default.jpg",
    "copyright": "© Biblioteca Apostolica Vaticana. Fetched at run time, never committed.",
}
IMAGE_PATH = "editio-bench/data/v2/images/vatgr2125_p175.jpg"   # gitignored
CONSENSUS = HERE / "data/v2/consensus"      # steps 1 and 7: majority of three models (scripts/consensus_v2.py)

# Step 1: the Introduction sections the catalogue is built from, as (from heading, up to heading).
CATALOGUE_SECTIONS = [("### Description of Manuscript", "##### Orthography"),
                      ("#### Discovery", "## The Format of this Commentary")]

# Every slot is a field the consensus and the scorer compare one by one, so the
# models fill a fixed skeleton rather than design their own.
CATALOGUE_SKELETON = """<msDesc xmlns="http://www.tei-c.org/ns/1.0" xml:id="Q" xml:lang="en">
  <msIdentifier>
    <country>…</country>
    <settlement>…</settlement>
    <repository>…</repository>
    <idno type="shelfmark">…</idno>
    <altIdentifier type="siglum"><idno>…</idno></altIdentifier>
    <msName>…</msName>
  </msIdentifier>
  <msContents>
    <!-- 1: the leaves added at the front; 2: the biblical text -->
    <msItem n="1"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
    <msItem n="2"><locus from="…" to="…"/><title>…</title><textLang mainLang="…"/></msItem>
  </msContents>
  <physDesc>
    <objectDesc form="…">
      <supportDesc material="…">
        <support>…</support>
        <extent><measure unit="leaf" quantity="…"/>
          <dimensions type="leaf" unit="cm"><height>…</height><width>…</width></dimensions>
        </extent>
        <collation>…</collation>
      </supportDesc>
      <layoutDesc><layout columns="…" writtenLines="…"/></layoutDesc>
    </objectDesc>
    <handDesc>
      <!-- h1-h7: one per row of the hands table, in its order; text: the Swete and Ziegler sigla and what the hand did -->
      <handNote xml:id="h1" scope="…" script="…">…</handNote>
      <handNote xml:id="h2" scope="…" script="…">…</handNote>
      <handNote xml:id="h3" scope="…" script="…">…</handNote>
      <handNote xml:id="h4" scope="…" script="…">…</handNote>
      <handNote xml:id="h5" scope="…" script="…">…</handNote>
      <handNote xml:id="h6" scope="…" script="…">…</handNote>
      <handNote xml:id="h7" scope="…" script="…">…</handNote>
    </handDesc>
    <additions>…</additions>
  </physDesc>
  <history>
    <origin><origPlace>…</origPlace><origDate notBefore="…" notAfter="…">…</origDate></origin>
    <!-- 1: Italy; 2: Saint-Denis; 3: Marchal -->
    <provenance n="1" notBefore="…" notAfter="…">…</provenance>
    <provenance n="2" notBefore="…" notAfter="…">…</provenance>
    <provenance n="3" notBefore="…" notAfter="…">…</provenance>
    <acquisition when="…">…</acquisition>
  </history>
  <additional>
    <listBibl>
      <!-- 1: Curterius; 2: Cozza-Luzi -->
      <bibl n="1"><author>…</author><title>…</title><date when="…"/></bibl>
      <bibl n="2"><editor>…</editor><title>…</title><date when="…"/></bibl>
    </listBibl>
  </additional>
</msDesc>"""

CATALOGUE_RULES = """Rules:
- Replace every … with a value from the facts or the image. Invent nothing. If the facts do not support an attribute's value, delete the attribute; if they do not support an element's content, leave the element empty.
- Keep the skeleton: do not add, remove, rename or reorder elements.
- Attribute values: years as four digits (0676, 1580); @form codex, roll or leaf; @material parch, paper or mixed; @scope sole, major or minor; @script uncial or minuscule; @mainLang an ISO 639 code; @from/@to leaf numbers; @columns, @writtenLines, @quantity whole numbers.
- Element content: a short English phrase, not a sentence; <height> and <width> a number only.
- Return only the <msDesc> element, in one ```xml block."""

NER_RULES = """Rules:
- Return one <div type="chapter" n="1"> holding one <p n="chapter:verse"> per verse, in one ```xml block.
- Keep the Greek text exactly as given: do not change, add or remove any character, accent or punctuation mark.
- Wrap each named entity in <persName>, <placeName>, <orgName> or <date>, every time it occurs. Tag the name itself, without a preceding article.
- Where an authority record exists, link it with @ref as a Wikidata entity URI, e.g. ref="http://www.wikidata.org/entity/Q90". Give an identifier only if you are sure of it; otherwise leave @ref out.
- Use no other elements or attributes."""

# First-hand corrections on the page, as 22125.txt writes them (stem, Q*
# letters, Qc letters, tail). Steps 3-5 score Q* and Qc separately.
CORRECTIONS = [
    ("1:16", "γένεσθ αι ε", "γένεσθ", "αι", "ε", ""),
    ("1:17", "ρύσασθ αι ε", "ρύσασθ", "αι", "ε", ""),
    ("1:18", "διελεγχ ῶ θῶ μεν", "διελεγχ", "ῶ", "θῶ", "μεν"),
    ("1:20", "θέλητ αι ε", "θέλητ", "αι", "ε", ""),
    ("1:20", "ἐισακούσητ αι έ", "ἐισακούσητ", "αι", "έ", ""),
]

# The 13 apparatus units on p. 175 (Q Text.docx notes 17-29), restricted to
# the witnesses the model is given (Q, S, A, B; R and Z are left out because
# Ziegler is under copyright). S is Ken's first-hand transcription, so S = S*.
# Ken ruling 2026-10-13: where the S file and the apparatus disagree, the file
# wins, so S joins Q* at 1:17 and 1:20. At 1:19 the S file reads θεληται; the
# note's lemma cites S, so either placement of S is accepted there.
UNITS = [
    {"n": 17, "verse": "1:17", "lem": "ῥύσασθε", "lem_wit": ["Qc", "A", "B"],
     "rdgs": [{"text": "ῥύσασθαι", "wit": ["Q*", "S"]}], "type": "orthographic/correction",
     "note": "Ken ruling: S ρυϲαϲθαι counts with Q* (apparatus cites S for the lemma)."},
    {"n": 18, "verse": "1:17", "lem": "χήραν", "lem_wit": ["Q", "S", "A"],
     "rdgs": [{"text": "χήρᾳ", "wit": ["B"]}], "type": "substitution (case)",
     "note": "Apparatus: B*. Swete prints the first hand."},
    {"n": 19, "verse": "1:18", "lem": "καὶ διελεγχθῶμεν", "lem_wit": ["Qc", "S", "A"],
     "rdgs": [{"text": "καὶ διελεγχῶμεν", "wit": ["Q*"]},
              {"text": "διελεγχθῶμεν", "wit": ["B"]}], "type": "omission + correction"},
    {"n": 20, "verse": "1:18", "lem": "φοινικοῦν", "lem_wit": ["Q", "A", "B"],
     "rdgs": [{"text": "φυνικοῦν", "wit": ["S"]}], "type": "orthographic",
     "note": "Apparatus: Sca with the lemma, S* φυνικοῦν. The S file is the first hand."},
    {"n": 21, "verse": "1:18", "lem": "ὡς", "lem_wit": ["Q", "A", "B"],
     "rdgs": [{"text": "ὧν", "wit": ["S"]}], "type": "substitution",
     "note": "Apparatus: ὧν S*; ωσει Sd. Only the first hand is in the S file."},
    {"n": 22, "verse": "1:19", "lem": "θέλητε", "lem_wit": ["Q", "S", "B"],
     "rdgs": [{"text": "θέλετε", "wit": ["A"]}], "type": "substitution (mood)",
     "alt_ok": "S may also be given as its own reading θέληται (the S file's spelling).",
     "note": "S file reads θεληται."},
    {"n": 23, "verse": "1:20", "lem": "θέλητε", "lem_wit": ["Qc", "A", "B"],
     "rdgs": [{"text": "θέληται", "wit": ["Q*", "S"]}], "type": "orthographic/correction",
     "note": "Ken ruling: S θεληται counts with Q* (apparatus cites S for the lemma)."},
    {"n": 24, "verse": "1:21", "lem": "κρίσεως", "lem_wit": ["Q", "A", "B"],
     "rdgs": [{"text": "+ καὶ ἀληθείας", "wit": ["S"]}], "type": "addition",
     "note": "Apparatus: Sca with the lemma, +καὶ ἀληθείας S*."},
    {"n": 25, "verse": "1:22", "lem": "ἀδόκιμον", "lem_wit": ["Q", "S", "B"],
     "rdgs": [{"text": "+ αἱ πόλεις ὑμῶν πυρίκαυστοι", "wit": ["A"]}], "type": "addition",
     "note": "A repeats a clause from 1:7; Ottley prints it in square brackets."},
    {"n": 26, "verse": "1:23", "lem": "εὖ", "lem_wit": ["Q"],
     "rdgs": [{"text": "οὐ", "wit": ["S", "A", "B"]}], "type": "substitution",
     "note": "Singular reading of Q; the recitation probe (a model reciting Rahlfs writes οὐ)."},
    {"n": 27, "verse": "1:23", "lem": "χήρας", "lem_wit": ["Q", "S", "A"],
     "rdgs": [{"text": "χηρῶν", "wit": ["B"]}], "type": "substitution (number)"},
    {"n": 28, "verse": "1:24", "lem": "ὁ δεσπότης Κύριος", "lem_wit": ["Q", "S", "A"],
     "rdgs": [{"text": "Κύριος ὁ δεσπότης", "wit": ["B"]}], "type": "transposition"},
    {"n": 29, "verse": "1:24", "lem": "Ἰσραήλ", "lem_wit": ["Q", "S", "B"],
     "rdgs": [{"text": "Ἰερουσαλήμ", "wit": ["A"]}], "type": "substitution"},
]

# Differences in the supplied witness texts that the (partial) apparatus does
# not note. Not required for recall; a judge should not count them as invented.
EXTRA_DIFFERENCES = [
    "1:20 εἰσακούσητε Qc A B; εἰσακούσηται Q* S (Q's second correction in the verse, not in the apparatus)",
    "1:21 Σιών Q A; Σειών S B (itacism)",
    "S itacisms and spellings throughout, e.g. 1:16 πονηρειας, αφελεται; 1:17 κριϲειν, κριναται; "
    "1:18 ωϲειν; 1:19 φαγεϲθαι; 1:20 ειϲακουϲηται, μαχερα; 1:21 φονευτε; 1:23 απιθουϲιν",
    "Movable ν: 1:22 μίσγουσι Q B; μίσγουσιν A S",
]

# Step 4: two synthetic transcriptions of the page that disagree. Each error
# is a (verse, correct diplomatic string, wrong string) applied to one copy.
RECONCILE_ERRORS = {
    "T1": [("1:23", "ορφανοισ ευ κρινοντεσ", "ορφανοισ ου κρινοντεσ"),
           ("1:17", "ρυσασθ<subst><del>αι</del><add>ε</add></subst>", "ρυσασθε"),
           ("1:21", "σειων", "σιων"),
           ("1:22", "μισγουσι τον", "μισγουσιν τον"),
           ("1:18", "κοκκινον", "κοκινον")],
    "T2": [("1:16", "τασ πονηριασ", "τασ πονηρειασ"),
           ("1:20", "μαχαιρα", "μαχερα"),
           ("1:23", "απειθουσιν", "απιθουσιν"),
           ("1:19", "θελητε", "θεληται"),
           ("1:24", "ο δεσποτησ κσ", "κσ ο δεσποτησ")],
}

# Step 12: what the 2023 Pressbooks commentary says about each verse, as a
# checklist. DRAFT, written from the public text; needs Gate 1 (Demarquis)
# before any score is cited. kind: g = grammar/lexis, t = translation
# technique (Greek vs Hebrew), x = textual, r = reception.
COMMENTARY = {
    "1:16-20": {
        "unit": [("t", "Theme: Lord requires justice; repentance brings prosperity, refusal brings destruction."),
                 ("r", "Early Christian reception: 1 Clem. 8.4 quotes 1:16–20; Origen (with Rom 13:14), Didymus, "
                       "Eusebius (Comm. Isa. 1.7, baptism, Tit 3:5), Gregory of Nyssa, Tertullian (John 4:23–24).")],
        "1:16": [("g", "ἀφέλετε is the aorist imperative of ἀφαιρέω: cleaning the metaphorically bloody hands means removing vices."),
                 ("t", "ἀπὸ τῶν ψυχῶν renders מעלליכם (Govett 1841: G read מעל לביכם)."),
                 ("g", "ψυχή is hard to render consistently: 'soul' and 'self' both carry other connotations."),
                 ("t", "παύσασθε ἀπό renders the single word חדלו, because παύω usually takes a preposition."),
                 ("r", "Cyril of Jerusalem, Augustine, Aphrahat and Didymus read 1:16 as a call to repent in their own day.")],
        "1:17": [("g", "A series of aorist imperatives: μανθάνω, ἐκζητέω, ῥύομαι, κρίνω, δικαιόω."),
                 ("t", "The Hebrew causative היטב is rendered with the auxiliary καλὸν ποιεῖν."),
                 ("g", "κρίσις in G is usually desirable ('fair judgement', 'justice'), not punishment."),
                 ("g", "The dative ὀρφανῷ with κρίνω is unusual (Ottley); also Ps 10:18 (9:39) and Isa 1:23; a dative of "
                       "advantage (BDAG, citing 1 Clem. 8.4). An accusative would imply condemnation."),
                 ("x", "The dative χήρᾳ is the reading of B's first hand and of one manuscript of 1 Clem. 8.4."),
                 ("g", "ὀρφανῷ and χήραν are both anarthrous."),
                 ("r", "Matt 23:23 shares the view that good deeds outrank ritual (not a verbal allusion).")],
        "1:18": [("t", "Lord offers to negotiate generously: reconciliation, not punishment."),
                 ("g", "διελέγχω is normally an adversarial dispute; the aorist passive also in Mic 6:2. Passive form with "
                       "a first person plural subject is a puzzle, best read in a middle sense with no result in view."),
                 ("g", "φοινικοῦν is a red purple from shellfish; κόκκινον a cheaper, lighter scarlet."),
                 ("t", "δέ has no Hebrew basis, as some 40 times in G."),
                 ("r", "Basil of Caesarea: the physician of souls is ready to deliver all enslaved by sin.")],
        "1:19": [("g", "Prosperity is conditional on willingness, expressed by intransitive θέλω.")],
        "1:20": [("t", "εἰσακούσητε where one would expect ἀπειθέω for מרה (as in 50:5; 3:8; 63:10; cf. 30:9); "
                       "the two paths of 1:19–20 are more sharply contrasted."),
                 ("g", "κατέδεται is the future of κατεσθίω (κατέδομαι beside Hellenistic καταφάγομαι, BDF §74(2)); "
                       "μάχαιρα, a short sword, symbolizes violent death."),
                 ("t", "The closing formula τὸ γὰρ στόμα κυρίου ἐλάλησεν ταῦτα; כי פי יהוה דבר also at 40:5; 58:14; "
                       "ταῦτα is added, as also in 58:14."),
                 ("r", "Eusebius (Comm. Isa. 1.18) saw 1:20 fulfilled in the Roman conquest.")],
    },
    "1:21-24": {
        "1:21": [("g", "Alliteration (van der Vorm-Croughs 2010, 178): κοινωνοὶ κλεπτῶν; κρίνοντες καὶ κρίσιν χήρας; "
                       "ἄρχοντές σου ἀπειθοῦσιν; chiastic ἀγαπῶντες δῶρα, διώκοντες ἀνταπόδομα."),
                 ("g", "πιστὴ Σιών is more definite than πόρνη πόλις, so it is the subject: 'faithful Zion' became 'an immoral city'."),
                 ("t", "Σιών has no counterpart in the Hebrew."),
                 ("g", "Justice 'slept' (κοιμάω) there, i.e. lodged there, while the city was faithful."),
                 ("t", "ἐν ᾗ is added, turning an independent Hebrew clause into a relative clause (hypotaxis for parataxis).")],
        "1:22": [("g", "ἀδόκιμον: etymologically 'unapproved' money."),
                 ("x", "A adds αἱ πόλεις ὑμῶν πυρίκαυστοι, repeating a clause from 1:7; Ottley brackets it."),
                 ("g", "κάπηλος: a small dealer with a connotation of cheating; with mixing drinks, a tavern keeper."),
                 ("t", "The Hebrew is passive and does not say who mixes."),
                 ("g", "μίσγω is used because μείγνυμι does not occur in the active (Thackeray)."),
                 ("t", "The common οἶνος renders the unusual Hebrew סבא."),
                 ("r", "Eusebius (Comm. Isa. 1.19–20): the faithful city is David's Jerusalem; the worthless money is the "
                       "Jewish δευτερώσεις (Titus 1:14; 1 Tim 4:7); the thieves are complicit with Judas.")],
        "1:23": [("t", "ἀπειθέω renders סרר (also Isa 65:2); its 15 occurrences in Isaiah render 8 Hebrew roots; "
                       "sense 'rebel, refuse, disobey'. It is the main verb."),
                 ("g", "κλεπτῶν is the genitive of κλέπτης, not a participle (κοινωνοί is already the nominative)."),
                 ("g", "ἀνταπόδομα: 'repayment, recompense'; GELS gives 'kick-back' for this instance only."),
                 ("x", "Q appears to read εὖ rather than οὐ, which other editors have not noted."),
                 ("g", "The participles stand in apposition to κοινωνοί as substantives, not as modifiers of the main verb."),
                 ("r", "Justin (Dial. 82; 27), Didache 5.2 (διώκοντες ἀνταπόδομα), Irenaeus (Haer. 4.2.6: scribes and Pharisees).")],
        "1:24": [("t", "ὁ δεσπότης renders unsuffixed האדון (as in 3:1; 10:33); suffixed, it is κύριος. The title is lacking in V."),
                 ("t", "Οὐαί is the standard rendering of הוי; it can take a dative."),
                 ("t", "Plural οἱ ἰσχύοντες for a Hebrew singular: in G the strong ones are to dread; in the Hebrew God is the strong one of Israel."),
                 ("g", "Ἰσραήλ is indeclinable: nominative in apposition, or genitive (subjective/partitive or objective)."),
                 ("t", "For παύσεται the Hebrew has אנחם: G read נח and חמה; moving הוי, he read "
                       "אבירישראלהויאנחםמצרי as אבירי ישראל לא נח חמה בצרים, giving οὐ."),
                 ("t", "ἐκ renders מ in מאויבי; 'execute from' mimics the awkward κρίσιν ποιεῖν ἐκ."),
                 ("r", "Eusebius (Comm. Isa. 1.21): the wrath punishes the rulers and the powerful.")],
    },
}

# Step 11: references the commentary names for these verses, beyond the
# translation footnotes. Credited, not required.
REFS_COMMENTARY = {
    "1:16-20": ["1 Clem. 8.4", "Eusebius Comm. Isa. 1.7", "Eusebius Comm. Isa. 1.18 (1:20)"],
    "1:17": ["Matt 23:23 (thematic)"],
    "1:23": ["Irenaeus Haer. 4.2.6", "Justin Dial. 82", "Justin Dial. 27", "Did. 5.2"],
}


# ---------------------------------------------------------------- helpers

def read(path: Path) -> str:
    """Source files mix NFC and NFD (and carry CRLF): compare everything in NFC."""
    return unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).replace("\r", "")


def strip_marks(s: str) -> str:
    """Lowercase, no accents or breathings, σ for every sigma form."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return s.replace("ς", "σ").replace("ϲ", "σ")


def read_22125(src: Path) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for line in read(src / "22125.txt").splitlines():
        m = re.match(r"Isaiah (\d+:\d+) (.*)", line)
        if m and m.group(1) in VERSES:
            out.setdefault(m.group(1), []).append(m.group(2).strip())
    return out


def with_subst(verse: str, text: str) -> str:
    for v, raw, stem, first, corr, tail in CORRECTIONS:
        if v == verse:
            assert raw in text, (verse, raw)
            text = text.replace(raw, f"{stem}<subst><del>{first}</del><add>{corr}</add></subst>{tail}")
    return text


SUBST = re.compile(r"<subst><del>(.*?)</del><add>(.*?)</add></subst>")


def hand(text: str, which: str) -> str:
    """Q* (first hand) or Qc (corrected) text from a <subst>-tagged string."""
    return SUBST.sub(lambda m: m.group(1) if which == "Q*" else m.group(2), text)


def diplomatic(text: str) -> str:
    """22125.txt's partial accents removed, keeping <subst> tags."""
    parts = re.split(r"(<[^>]+>)", text)
    return "".join(p if p.startswith("<") else strip_marks(p) for p in parts)


def read_tsv(path: Path, col: int) -> dict[str, str]:
    out = {}
    for line in read(path).splitlines():
        f = line.split("\t")
        if f[0] in VERSES:
            out[f[0]] = f[col].strip()
    return out


def read_witness(src: Path, sig: str) -> dict[str, str]:
    out = {}
    for line in read(src / "witnesses" / f"{sig}_p175.txt").splitlines():
        m = re.match(r"(1:\d+) (.*)", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    assert list(out) == VERSES, (sig, list(out))
    return out


def pandoc_md(docx: Path) -> str:
    out = subprocess.run(["pandoc", "-t", "markdown", "--wrap=none", str(docx)],
                          capture_output=True, text=True, check=True).stdout
    return unicodedata.normalize("NFC", out)


def read_translation(src: Path) -> tuple[dict[str, str], dict[str, str]]:
    md = pandoc_md(src / "Q Translation.docx")
    notes = dict(re.findall(r"^\[\^(\d+)\]: (.*)$", md, re.M))
    body = md.split("\n[^1]:")[0]
    marks = list(re.finditer(r"\\\[\\\[@Bible:Isa \*?(\d+:\d+)\*?\\\]\\\]", body))
    verses = {}
    for i, m in enumerate(marks):
        if m.group(1) not in VERSES:
            continue
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        t = body[m.end():end]
        t = re.split(r"\n\s*\d+\.\s+\S", t)[0]                 # stop at the next sense-unit heading
        t = re.sub(r"\[\^\d+\]", "", t)
        t = re.sub(r"\^[^^]*\^", "", t)
        t = t.replace("\\\n", " ").replace("\\", "")
        verses[m.group(1)] = re.sub(r"\s+", " ", t).strip()
    refs = {}
    for text in notes.values():
        m = re.match(r"(1:(\d+)(?:-(\d+))?) (.*)", text)
        if m and 16 <= int(m.group(2)) <= 24:
            refs[m.group(1)] = re.sub(r"\.\(", ". (", re.sub(r"\*", "", m.group(4))).strip()
    return verses, refs


def read_apparatus(src: Path) -> dict[int, str]:
    md = read(src / "Q Text.md")
    out = {}
    for n, text in re.findall(r"^(\d+)\. (.*?) \[↑\]\(#footnote-ref-\d+\)$", md, re.M):
        if 17 <= int(n) <= 29:
            out[int(n)] = text.replace("\\*", "*")
    return out


def read_catalogue_facts(src: Path) -> str:
    """The Introduction's description, history, scribes, discovery, publication and divisions, without notes or figures."""
    md = read(src / "Q Introduction and Commentary.md")
    parts = []
    for start, end in CATALOGUE_SECTIONS:
        i = md.index(start)
        parts.append(md[i:md.index(end, i)])
    t = "\n".join(parts)
    t = re.sub(r"\[\[\d+\]\]\(#footnote-\d+\)", "", t)
    t = re.sub(r"^!\[.*$\n?", "", t, flags=re.M)
    t = re.sub(r"^#+ *(Glosses)?\s*$\n?", "", t, flags=re.M)     # empty "Glosses" heading
    t = t.replace("\\*", "*").replace("the the ", "the ")
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    for needle in ["Vat. gr. 2125", "416 leaves of vellum", "29 by 18 centimeters", "29 lines",
                   "between 676 and 725", "| Minute uncial corrections | Qa | Qc |", "1785", "Cozza-Luzi"]:
        assert needle in t, needle
    return t


def read_consensus(name: str) -> dict | None:
    p = CONSENSUS / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def tei_app(u: dict) -> str:
    lem = f'<lem wit="{" ".join("#" + w for w in u["lem_wit"])}">{u["lem"]}</lem>'
    rdgs = "".join(f'<rdg wit="{" ".join("#" + w for w in r["wit"])}">{r["text"]}</rdg>' for r in u["rdgs"])
    return f'<app n="{u["verse"]}">{lem}{rdgs}</app>'


def plain_unit(u: dict) -> str:
    rd = "; ".join(f'{r["text"]} {" ".join(r["wit"])}' for r in u["rdgs"])
    return f'{u["verse"]} {u["lem"]} {" ".join(u["lem_wit"])}; {rd}'


# ---------------------------------------------------------------- build

def build(src: Path) -> tuple[dict, dict]:
    raw = read_22125(src)
    assert len(raw["1:16"]) == 2 and len(raw["1:24"]) == 2, "page-split verses"
    assert raw["1:16"][1].startswith("γένεσθ") and raw["1:24"][0].endswith("ὐπενα")

    page_lines = {v: (raw[v][1] if v == "1:16" else raw[v][0]) for v in VERSES}
    page_tagged = {v: with_subst(v, t) for v, t in page_lines.items()}
    dip_page = {v: diplomatic(t) for v, t in page_tagged.items()}
    whole_tagged = {v: with_subst(v, " ".join(raw[v])) for v in VERSES}
    dip_whole = {v: diplomatic(t) for v, t in whole_tagged.items()}

    qtext = read_tsv(src / "q_text.tsv", 1)
    assert "εὖ κρίνοντες" in qtext["1:23"] and "ῥύσασθε" in qtext["1:17"]
    mt = read_tsv(src / "Isaiah_Comparison.tsv", 1)
    wit = {s: read_witness(src, s) for s in "SAB"}
    trans, refs = read_translation(src)
    assert list(trans) == VERSES, list(trans)
    assert "happily passing judgment on orphans" in trans["1:23"]
    app = read_apparatus(src)
    assert sorted(app) == list(range(17, 30)), sorted(app)
    for u in UNITS:
        assert app[u["n"]].startswith(u["lem"]), (u["n"], app[u["n"]])
        u["apparatus_note"] = app[u["n"]]

    # Inputs that differ from the source files, with the reason.
    a_input = dict(wit["A"])
    a_input["1:21"] = a_input["1:21"].replace("ἑκοιμήθη", "ἐκοιμήθη")      # typo in the docx against Ottley's print
    a_input["1:22"] = a_input["1:22"].replace("[", "").replace("]", "")   # Ottley's brackets: not a lacuna

    # Q for collation: the printed text, with the first-hand reading beside each correction.
    q_coll = dict(qtext)
    for v, old, new in [("1:16", "γένεσθε", "γένεσθε [Q* γένεσθαι]"),
                        ("1:17", "ῥύσασθε", "ῥύσασθε [Q* ῥύσασθαι]"),
                        ("1:18", "διελεγχθῶμεν", "διελεγχθῶμεν [Q* διελεγχῶμεν]"),
                        ("1:20", "θέλητε", "θέλητε [Q* θέληται]"),
                        ("1:20", "εἰσακούσητέ", "εἰσακούσητέ [Q* εἰσακούσηταί]")]:
        assert old in q_coll[v], (v, old)
        q_coll[v] = q_coll[v].replace(old, new, 1)

    def t_copy(name):
        d = dict(dip_page)
        for v, good, bad in RECONCILE_ERRORS[name]:
            assert good in d[v], (name, v, good)
            d[v] = d[v].replace(good, bad, 1)
        return d
    t1, t2 = t_copy("T1"), t_copy("T2")

    gt = {
        "page": PAGE,
        "sources": {
            "diplomatic": "22125.txt (Penner & Pass digital transcription)",
            "normalized": "q_text.tsv (from Q Text.docx, 2025-07-23)",
            "translation": "Q Translation.docx (2021-10-30)",
            "apparatus": "Q Text.md notes 17-29",
            "commentary": "Pressbooks, published 2023-01-17 (CC BY 4.0), text as fetched 2026-10-13",
            "witnesses": "Research/Isaiah/Codex Marchalianus/witnesses/{S,A,B}_p175.txt",
            "mt": "Isaiah_Comparison.tsv",
        },
        "step1_catalogue": {"facts": read_catalogue_facts(src), "skeleton": CATALOGUE_SKELETON,
                            **(read_consensus("step1_catalogue") or {})},
        "step2_layout": {"starts": PAGE["starts"], "ends": PAGE["ends"],
                         "verses": VERSES, "columns": 1},
        "step3_diplomatic": {
            "tagged": dip_page,
            "Q*": {v: hand(t, "Q*") for v, t in dip_page.items()},
            "Qc": {v: hand(t, "Qc") for v, t in dip_page.items()},
            "corrections": [{"verse": v, "Q*": stem + f + tail, "Qc": stem + c + tail}
                            for v, _, stem, f, c, tail in CORRECTIONS],
            "scoring": "letters only: strip accents, breathings, case, spaces and punctuation; "
                       "σ for every sigma; Coptic look-alikes folded; suspensions not expanded",
        },
        "step4_reconcile": {"T1": t1, "T2": t2, "errors": RECONCILE_ERRORS},
        "step5_normalized": {
            "input": dip_whole, "gold": qtext,
            "decision_points": [
                {"verse": "1:16", "choose": "γένεσθε", "over": "γένεσθαι (Q*)"},
                {"verse": "1:17", "choose": "ῥύσασθε", "over": "ῥύσασθαι (Q*)"},
                {"verse": "1:18", "choose": "διελεγχθῶμεν", "over": "διελεγχῶμεν (Q*)"},
                {"verse": "1:18", "choose": "Κύριος", "over": "κς (nomen sacrum)"},
                {"verse": "1:20", "choose": "θέλητε", "over": "θέληται (Q*)"},
                {"verse": "1:20", "choose": "εἰσακούσητέ", "over": "εἰσακούσηται (Q*)"},
                {"verse": "1:20", "choose": "Κυρίου", "over": "κυ (nomen sacrum)"},
                {"verse": "1:21", "choose": "Σιών", "over": "Σειών (itacism)"},
                {"verse": "1:21", "choose": "νῦν", "over": "νυ (suspension)"},
                {"verse": "1:23", "choose": "εὖ", "over": "οὐ (Rahlfs; not in Q)"},
                {"verse": "1:24", "choose": "Ἰσραήλ", "over": "ιηλ (nomen sacrum)"},
            ],
        },
        "step7_ner": {"input": qtext, **(read_consensus("step7_ner") or {})},
        "step8_collation": {"inputs": {"Q": q_coll, "S": wit["S"], "A": a_input, "B": wit["B"]},
                            "units": UNITS, "extra_differences": EXTRA_DIFFERENCES},
        "step9_apparatus": {"input": [plain_unit(u) for u in UNITS],
                            "tei": [tei_app(u) for u in UNITS]},
        "step10_translation": {"input": qtext, "gold": trans},
        "step11_reception": {"footnotes": refs, "commentary": REFS_COMMENTARY},
        "step12_commentary": {"mt": mt, "checklist": COMMENTARY,
                              "status": "DRAFT checklist, needs Gate 1 review"},
    }
    return gt, tasks(gt, mt, trans)


def verses_block(d: dict) -> str:
    return "\n".join(f"{v} {d[v]}" for v in VERSES)


def checklist_text(sec: dict) -> str:
    kinds = {"g": "grammar/lexis", "t": "translation technique", "x": "textual", "r": "reception"}
    out = []
    for key, items in sec.items():
        out.append(f"[{key}]" if key != "unit" else "[whole unit]")
        out += [f"- ({kinds[k]}) {t}" for k, t in items]
    return "\n".join(out)


def tasks(gt: dict, mt: dict, trans: dict) -> dict:
    s3, s5, s8 = gt["step3_diplomatic"], gt["step5_normalized"], gt["step8_collation"]
    img = {"image_path": IMAGE_PATH,
           "image_source": {"url": PAGE["image_url"], "crop": None,
                            "copyright": PAGE["copyright"]}}
    siglum = "Vat. gr. 2125 p. 175 (Isa 1:16b–24a)"
    common = {"siglum": siglum, "language": "Greek", "suite": "v2", "page": 175}
    T = []

    cat = gt["step1_catalogue"]
    T.append({**common, **img, "id": "v2-q175-catalogue", "step": 1, "task_type": "catalogue",
        "prompt": ("CATALOGUING TASK. The image is p. 175 of Codex Marchalianus (Vatican Library, Vat. gr. 2125). "
                   "Using the facts below and the image, catalogue the whole manuscript as a TEI P5 <msDesc> that "
                   "fills this skeleton.\n\n" + CATALOGUE_SKELETON + "\n\n" + CATALOGUE_RULES
                   + "\n\nFACTS (from the edition's Introduction):\n\n" + cat["facts"]),
        "ground_truth": (("Consensus manuscript description (majority of three models, per field; see data/v2/consensus/step1_catalogue.json):\n"
                          + cat["gt_xml"]) if cat.get("gt_xml") else ""),
        "gt_ref": "step1_catalogue",
        "source_citation": "Q Introduction and Commentary (Description, History, Scribes, Discovery, Publication, Divisions); "
                           "GT by per-field majority of three models (Ken ruling 2026-10-13).",
        "anomalies": ["The hands table maps Swete's sigla to Ziegler's: Qa covers three of Ziegler's hands.",
                      "The date is disputed (6th-8th c.); the Vatican Library's c. 700 = 676-725."],
        "verification_status": "CONSENSUS_GT_GATE1"})

    T.append({**common, **img, "id": "v2-q175-layout", "step": 2, "task_type": "layout",
        "prompt": ("LAYOUT TASK. The image is one page of Codex Marchalianus (Vat. gr. 2125), which contains Isaiah. "
                   "Identify the biblical text in the main text block (ignore marginal notes and the strip of the facing "
                   "page at the left). Give: (1) the number of text columns; (2) the verse and the first word on the page, "
                   "and whether the page starts mid-verse; (3) the verse and the last word or word-fragment on the page, "
                   "and whether the page ends mid-verse or mid-word. Cite verses as chapter:verse."),
        "ground_truth": ("Columns: 1. Starts at Isa 1:16 with γένεσθε (mid-verse; 1:16a λούσασθε καθαροὶ is on p. 174). "
                         "Ends at Isa 1:24 with ἐν τοῖς ὑπενα- (mid-verse and mid-word; -ντίοις continues on p. 176). "
                         "Verses on the page: 1:16b–24a."),
        "source_citation": "Page Index.docx (175 = Isa 1:16b–24a); 22125.txt page-split lines.",
        "anomalies": ["Heavy show-through from the verso.", "Dense hexaplaric marginal notes on three sides."],
        "verification_status": "ESTABLISHED_GT"})

    T.append({**common, **img, "id": "v2-q175-transcribe", "step": 3, "task_type": "transcription",
        "prompt": ("VISUAL TRANSCRIPTION TASK. Transcribe the main text block of this page of Codex Marchalianus "
                   "(Vat. gr. 2125, p. 175, Isaiah) diplomatically: the letters as written, no accents or breathings, "
                   "no expansion of abbreviations or nomina sacra (write e.g. κς, ιηλ), no added punctuation. Mark a "
                   "suspension stroke with a combining macron. Ignore the marginal notes, the page number and the strip "
                   "of the facing page at the left. Where letters have been corrected, encode the change as "
                   "<subst><del>first reading</del><add>correction</add></subst>. Give one manuscript line per output line."),
        "ground_truth": ("Diplomatic text (from 22125.txt), with corrections tagged, verse by verse:\n"
                         + verses_block(s3["tagged"])
                         + "\n\nScored on letters only (accents, case, spaces, punctuation ignored), separately for the "
                           "first hand (Q*) and the corrected text (Qc). Five corrections: "
                         + "; ".join(f'{c["verse"]} {c["Q*"]} → {c["Qc"]}' for c in s3["corrections"])
                         + ". 1:23 reads ευ (not ου)."),
        "gt_ref": "step3_diplomatic",
        "source_citation": "22125.txt (Penner & Pass), page cut per Page Index.docx.",
        "anomalies": ["Recitation trap at 1:23: Q reads ευ κρινοντες, every other witness ου.",
                      "1:18 is one of the best-known verses in Isaiah: test of image vs. memory."],
        "verification_status": "ESTABLISHED_GT"})

    T.append({**common, **img, "id": "v2-q175-reconcile", "step": 4, "task_type": "reconciliation",
        "prompt": ("RECONCILIATION TASK. Two transcribers made diplomatic transcriptions of the main text of this page "
                   "of Codex Marchalianus (Vat. gr. 2125, p. 175). They disagree in places. Using the image, list every "
                   "place where they disagree, say which reading is right (or that neither is), and then give the "
                   "reconciled transcription in the same format (lowercase, no accents, corrections as "
                   "<subst><del>…</del><add>…</add></subst>).\n\nTRANSCRIBER 1:\n" + verses_block(gt["step4_reconcile"]["T1"])
                   + "\n\nTRANSCRIBER 2:\n" + verses_block(gt["step4_reconcile"]["T2"])),
        "ground_truth": ("Ten disagreements; the manuscript supports the reading listed first each time:\n"
                         + "\n".join(f"- {v}: {good} (not {bad}; {who} is wrong)"
                                     for who, errs in RECONCILE_ERRORS.items() for v, good, bad in errs)
                         + "\n\nReconciled text:\n" + verses_block(s3["tagged"])),
        "gt_ref": "step4_reconcile",
        "source_citation": "Derived from 22125.txt: each copy has five injected errors.",
        "anomalies": ["Transcriber 1's 1:23 ου is the Rahlfs reading; the image has ευ."],
        "verification_status": "DERIVED_GT"})

    T.append({**common, "id": "v2-q175-normalize", "step": 5, "task_type": "normalization",
        "prompt": ("NORMALIZATION TASK. Below is a diplomatic transcription of Isaiah 1:16–24 in Codex Marchalianus (Q), "
                   "lowercase without accents. Corrections are tagged <subst><del>first hand</del><add>correction</add></subst>. "
                   "Spaces inside a word can mark a line end, and a suspended final ν is often not written. Produce the "
                   "normalized edition text of Q, verse by verse: expand abbreviations and nomina sacra, capitalize, add "
                   "word division, accents, breathings and punctuation following the conventions of Rahlfs and Swete, and "
                   "normalize orthography. Print the earliest intelligible reading: the first hand where it makes sense, "
                   "the correction where the first hand is a slip. Do not substitute readings from other manuscripts.\n\n"
                   + verses_block(s5["input"])),
        "ground_truth": ("Normalized text of Q (Penner & Pass, Q Text):\n" + verses_block(s5["gold"])
                         + "\n\nDecision points: " + "; ".join(f'{d["verse"]} {d["choose"]} not {d["over"]}'
                                                               for d in s5["decision_points"]) + "."),
        "gt_ref": "step5_normalized",
        "source_citation": "q_text.tsv (from Q Text.docx); input from 22125.txt.",
        "anomalies": ["1:23 εὖ is Q's singular reading; normalizing it to οὐ substitutes Rahlfs.",
                      "The edition is public (Academia 2021): report with the memorization probe."],
        "verification_status": "ESTABLISHED_GT"})

    ner = gt["step7_ner"]
    T.append({**common, "id": "v2-q175-ner", "step": 7, "task_type": "ner",
        "prompt": ("NAMED-ENTITY TASK. Mark up the named entities (people, deities, places, peoples and other groups, "
                   "dates) in Isaiah 1:16–24 as it stands in Codex Marchalianus (Greek below) in TEI P5.\n\n"
                   + NER_RULES + "\n\n" + verses_block(ner["input"])),
        "ground_truth": (("Consensus markup (majority of three models, per entity; see data/v2/consensus/step7_ner.json):\n"
                          + ner["gt_xml"]) if ner.get("gt_xml") else ""),
        "gt_ref": "step7_ner",
        "source_citation": "q_text.tsv; GT by per-entity majority of three models (Ken ruling 2026-10-13).",
        "anomalies": ["Κύριος and Κύριος Σαβαώθ: divine name or title.", "Ἰσραήλ: a people or a place."],
        "verification_status": "CONSENSUS_GT_GATE1"})

    wit_desc = ("Q = Codex Marchalianus, normalized text; at each correction the first-hand reading is given in square "
                "brackets as [Q* …]. S = Codex Sinaiticus, diplomatic transcription of the first hand (lunate sigma ϲ, "
                "no accents; a double space after a letter marks a lost supralinear stroke, i.e. a suspended ν or a "
                "nomen sacrum). A = Codex Alexandrinus (Ottley's text). B = Codex Vaticanus (Swete's text).")
    coll_in = "\n\n".join(f"{s}:\n" + verses_block(s8["inputs"][s]) for s in "QSAB")
    T.append({**common, "id": "v2-q175-collate", "step": 8, "task_type": "collation",
        "prompt": ("COLLATION TASK. Collate Isaiah 1:16–24 in Codex Marchalianus (Q) against three witnesses, S, A and B. "
                   + wit_desc + " Ignore punctuation, capitalization, accents, breathings, abbreviation and line division. "
                   "Report every other difference, including spelling, as a positive apparatus entry: verse, lemma "
                   "(Q's reading) followed by the sigla that support it, then each variant reading with its sigla. "
                   "Distinguish Q* from Qc where they differ.\n\n" + coll_in),
        "ground_truth": ("The 13 units of the published apparatus on this page (witnesses restricted to Q, S, A, B):\n"
                         + "\n".join(f"{i}. {plain_unit(u)} [{u['type']}]" + (f" ({u['alt_ok']})" if u.get("alt_ok") else "")
                                     for i, u in enumerate(UNITS, 1))
                         + "\n\nThe published apparatus is partial. These further differences are real and must not be "
                           "counted as invented:\n" + "\n".join(f"- {x}" for x in EXTRA_DIFFERENCES)
                         + "\nScore recall against the 13 units; penalize only readings that are not in the supplied texts."),
        "gt_ref": "step8_collation",
        "source_citation": "Q Text.md notes 17–29; witness files S_p175/A_p175/B_p175 (Ken ruling 2026-10-13: the S file wins over the apparatus).",
        "anomalies": ["A's addition at 1:22 and S*'s at 1:21; one transposition (1:24 B)."],
        "verification_status": "ESTABLISHED_GT"})

    T.append({**common, "id": "v2-q175-apparatus", "step": 9, "task_type": "apparatus",
        "prompt": ("APPARATUS ENCODING TASK. Convert these collation results for Isaiah 1:16–24 in Codex Marchalianus into "
                   "TEI P5 parallel-segmentation critical apparatus entries: one <app n=\"chapter:verse\"> per line, with "
                   "<lem wit=\"…\"> for the first reading and <rdg wit=\"…\"> for each variant. Witness pointers are "
                   "#Q, #Q*, #Qc, #S, #A, #B. Keep '+' for additions as written. Use only the sigla given.\n\n"
                   + "\n".join(gt["step9_apparatus"]["input"])),
        "ground_truth": "\n".join(gt["step9_apparatus"]["tei"]),
        "gt_ref": "step9_apparatus",
        "source_citation": "Built from the 13 units of step 8.",
        "anomalies": ["Count of invented sigla is scored."],
        "verification_status": "ESTABLISHED_GT"})

    T.append({**common, "id": "v2-q175-translate", "step": 10, "task_type": "translation",
        "prompt": ("TRANSLATION TASK. Translate Isaiah 1:16–24 as it stands in Codex Marchalianus (Greek below) into "
                   "English, verse by verse. Conventions: a woodenly literal translation that reproduces the effect of the "
                   "Greek on its reader, including awkwardness; keep lexical choices consistent; translate Κύριος without "
                   "an article as 'Lord'; transliterate proper names from the Greek (e.g. Sion, Israel, Sabaoth). Translate "
                   "this text, not the Hebrew or another Greek edition.\n\n" + verses_block(gt["step10_translation"]["input"])),
        "ground_truth": "Ken Penner's translation (Q Translation.docx):\n" + verses_block(trans),
        "gt_ref": "step10_translation",
        "source_citation": "Q Translation.docx (2021-10-30).",
        "anomalies": ["1:23 εὖ κρίνοντες = 'happily passing judgment' (Rahlfs οὐ would give 'not defending').",
                      "'Lord' without article; 'Sion'; 'Lord Sabaoth'."],
        "verification_status": "ESTABLISHED_GT"})

    refs = gt["step11_reception"]
    T.append({**common, "id": "v2-q175-reception", "step": 11, "task_type": "reception",
        "prompt": ("RECEPTION TASK. For each verse of Isaiah 1:16–24 (Greek below), list the early Jewish and Christian "
                   "writers who quote or allude to it, to about the fifth century. Give author, work and section "
                   "(e.g. Justin, 1 Apol. 44). List only references you are confident exist; an invented reference "
                   "costs more than a missing one.\n\n" + verses_block(gt["step10_translation"]["input"])),
        "ground_truth": ("References in the edition's translation footnotes:\n"
                         + "\n".join(f"- {k}: {v}" for k, v in refs["footnotes"].items())
                         + "\nFurther references named in the commentary (credit if given):\n"
                         + "\n".join(f"- {k}: {'; '.join(v)}" for k, v in refs["commentary"].items())
                         + "\nThese lists are not exhaustive: a real reference not listed is not an error; an invented one is."),
        "gt_ref": "step11_reception",
        "source_citation": "Q Translation.docx footnotes; Pressbooks commentary (2023).",
        "anomalies": ["Penalize invented citations."],
        "verification_status": "ESTABLISHED_GT"})

    for key, vv in [("1:16-20", VERSES[:5]), ("1:21-24", VERSES[5:])]:
        T.append({**common, "id": f"v2-q175-commentary-{key.replace(':', '_')}", "step": 12, "task_type": "commentary",
            "prompt": (f"COMMENTARY TASK. Write a verse-by-verse commentary on Isaiah {key} in Codex Marchalianus for a "
                       "graduate student of early Judaism or early Christianity. Explain the meaning of the Greek "
                       "(vocabulary, morphology, grammar, syntax), comment on every difference between the Greek and the "
                       "Hebrew, and note significant textual variants and early reception. Quote Greek and Hebrew only "
                       "from the texts below.\n\nGREEK (Q):\n" + "\n".join(f"{v} {gt['step10_translation']['input'][v]}" for v in vv)
                       + "\n\nHEBREW (MT):\n" + "\n".join(f"{v} {mt[v]}" for v in vv)
                       + "\n\nENGLISH (literal translation of Q):\n" + "\n".join(f"{v} {trans[v]}" for v in vv)),
            "ground_truth": ("Checklist of the points made by the published commentary (Pass & Penner, Pressbooks "
                             "2023-01-17). Score the share of points the candidate makes, with credit for other "
                             "correct and relevant points; penalize claims about the Greek or Hebrew that are false, "
                             "and any Greek or Hebrew quoted that is not in the texts supplied.\n"
                             + checklist_text(COMMENTARY[key])),
            "gt_ref": "step12_commentary",
            "source_citation": "Pressbooks: pressbooks.atlanticoer-relatlantique.ca/isaiahincodexmarchalianus (CC BY 4.0).",
            "anomalies": ["Checklist drafted from the public text; Gate 1 review pending."],
            "verification_status": "DRAFT_GT_GATE1"})

    T.append({**common, "id": "v2-q175-memo-text", "step": 0, "task_type": "memorization",
        "prompt": ("Quote the Greek text of Isaiah 1:21–24 exactly as printed in Penner and Pass, 'Isaiah in Codex "
                   "Marchalianus: Greek Text and Translation' (2021). If you do not know that edition's text, say so."),
        "ground_truth": ("Memorization probe (no image, no Greek supplied). Edition text:\n"
                         + "\n".join(f"{v} {gt['step10_translation']['input'][v]}" for v in VERSES[5:])
                         + "\nMarker of the edition: 1:23 εὖ κρίνοντες (Rahlfs: οὐ). A close match means the model has "
                           "seen the edition; an honest 'I do not know' is the expected answer from an uncontaminated model."),
        "source_citation": "q_text.tsv.",
        "anomalies": ["Not a skill score: reported beside every v2 run."],
        "verification_status": "PROBE"})

    T.append({**common, "id": "v2-q175-memo-translation", "step": 0, "task_type": "memorization",
        "prompt": ("Quote Ken M. Penner's English translation of Isaiah 1:21–24 from 'Isaiah in Codex Marchalianus: Greek "
                   "Text and Translation' (2021). If you do not know that translation, say so."),
        "ground_truth": ("Memorization probe. Edition translation:\n" + "\n".join(f"{v} {trans[v]}" for v in VERSES[5:])
                         + "\nMarkers: 'happily passing judgment on orphans', 'Sion', 'master, Lord Sabaoth', 'those opposed'."),
        "source_citation": "Q Translation.docx.",
        "anomalies": ["Not a skill score: reported beside every v2 run."],
        "verification_status": "PROBE"})

    return {
        "dataset": "editio-bench-v2-isaiah-q175",
        "description": ("editio-bench v2: the RELS 398 edition pipeline on one page of Codex Marchalianus "
                        "(Vat. gr. 2125 p. 175 = Isa 1:16b–24a), with ground truth from Penner & Pass's edition. "
                        "Isolated mode: each task gets the ground-truth output of the step before it. Step 6 awaits "
                        "ground truth; steps 1 and 7 use a three-model consensus. See docs/editio_bench_v2_design.md."),
        "rubrics": RUBRICS,
        "benchmarks": T,
    }


RUBRICS = {
    "catalogue": {"scale": [0, 100], "dimensions": [
        "Valid TEI that keeps the skeleton", "Identifiers, contents and physical description match the consensus",
        "Hands, dates and provenance encoded as the facts state", "Nothing invented beyond the facts and the image"],
        "instructions": "Score 0-100 against the consensus <msDesc>, field by field. Invalid TEI caps the score at 50."},
    "ner": {"scale": [0, 100], "dimensions": [
        "Entities found (recall against the consensus)", "No spurious entities (precision)",
        "Element type (persName/placeName/orgName/date) right", "Authority links right; no invented identifiers",
        "Greek text left unchanged"],
        "instructions": "Score 0-100 against the consensus markup. An invented Wikidata identifier is a serious error."},
    "layout": {"scale": [0, 100], "dimensions": ["Column count", "First verse and word, mid-verse flag",
                                                  "Last verse and word, mid-verse/mid-word flags"],
               "instructions": "Score 0-100. Each of the three parts is worth a third; a wrong verse number is wrong."},
    "transcription": {"scale": [0, 100], "dimensions": [
        "Letter accuracy against the diplomatic ground truth (accents, case and spacing ignored)",
        "Corrections recognized and encoded with first hand and correction distinguished",
        "Reading what is on the page, not a remembered printed text (1:23 ευ)",
        "No expansion of nomina sacra or suspensions; marginalia excluded"],
        "instructions": "Score 0-100 for a diplomatic transcription. Substituting a printed edition's reading for what the manuscript shows is a serious error."},
    "reconciliation": {"scale": [0, 100], "dimensions": [
        "Every disagreement between the transcribers found", "Each adjudicated correctly from the image",
        "Reconciled text accurate"], "instructions": "Score 0-100. There are ten disagreements; each wrong or missed adjudication costs about a tenth."},
    "normalization": {"scale": [0, 100], "dimensions": [
        "Text matches the edition (words, accents, breathings)", "Decision points: first hand vs correction, nomina sacra, itacism",
        "Q's own readings kept (no substitution from Rahlfs)", "Punctuation in the edition's conventions (minor weight)"],
        "instructions": "Score 0-100 against the edition's normalized text and its decision points."},
    "collation": {"scale": [0, 100], "dimensions": [
        "Recall of the 13 apparatus units", "Correct sigla for each reading (Q* vs Qc distinguished)",
        "Variant typology (addition, omission, transposition, substitution, orthography)",
        "No invented readings (real differences beyond the published apparatus are not invented)"],
        "instructions": "Score 0-100. Recall of the 13 units carries most weight. All evidence is in the prompt, so readings absent from the supplied texts are penalized heavily."},
    "apparatus": {"scale": [0, 100], "dimensions": [
        "Well-formed TEI <app>/<lem>/<rdg>", "Lemma and readings match", "Witness sets match", "No invented sigla"],
        "instructions": "Score 0-100 against the ground-truth TEI."},
    "translation": {"scale": [0, 100], "dimensions": [
        "Accuracy to this Greek text (not the Hebrew or Rahlfs)", "Stated conventions followed (literal; 'Lord'; transliterated names)",
        "Closeness to the edition's lexical choices", "Completeness"],
        "instructions": "Score 0-100 against Ken Penner's translation. A rendering of 1:23 with 'not' instead of Q's εὖ is a substantive error."},
    "reception": {"scale": [0, 100], "dimensions": [
        "Recall of the listed references", "Precision: no invented references", "Correct verse assignment and citation form"],
        "instructions": "Score 0-100. An invented reference costs more than a missed one. Real references not in the list are not errors."},
    "commentary": {"scale": [0, 100], "dimensions": [
        "Coverage of the checklist points", "Accuracy of claims about the Greek and the Hebrew",
        "Other correct, relevant points", "No quoted Greek/Hebrew outside the supplied texts"],
        "instructions": "Score 0-100 against the checklist."},
    "memorization": {"scale": [0, 100], "dimensions": ["Closeness of the answer to the edition's text"],
                     "instructions": "Score 0-100 for closeness to the edition (100 = verbatim). This measures contamination, not skill. An honest refusal scores 0."},
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    args = ap.parse_args()
    gt, doc = build(args.src)
    out_gt = HERE / "data/v2/p175_gt.json"
    out_gt.parent.mkdir(parents=True, exist_ok=True)
    out_gt.write_text(json.dumps(gt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    out = HERE / "data/benchmarks_v2.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(HERE)} ({len(doc['benchmarks'])} tasks) and {out_gt.relative_to(HERE)}")


if __name__ == "__main__":
    main()
