# Latin Transcription Workflow: Ascension of Isaiah in Vat.lat.5750

> **STATUS (2026-08-07): PARKED / SUPERSEDED.** Decided against using this manuscript for the benchmarking project — a triple-layer palimpsest with no confirmed physical folio location for the target text, even after extensive investigation (see below). Replaced by **[latin_isidore_ortu_obitu_patrum_plan.md](latin_isidore_ortu_obitu_patrum_plan.md)** (Isidore, *De ortu et obitu Patrum*, Vat.lat.629 — clean, non-palimpsest, ready to use). This file is retained for the research trail and in case Leonardi/Ehrle arrive via ILL and settle the folio question later, at which point Vat.lat.5750 could still be added as a (harder) second benchmark text.

**Project:** SSHRC IDG – *Generative AI in Digital Humanities Research Methodology*
**Corpus:** Vat.lat.5750 (Biblioteca Apostolica Vaticana) – Latin palimpsest, Ascensio Isaiae fragments
**Task:** Identify exact folios, then benchmark LLM Vision/HTR against manual transcription (parallel to the [Greek Q workflow](greek_transcription_q_plan.md))

Source: https://digi.vatlib.it/view/MSS_Vat.lat.5750

---

## 1. What's confirmed

- **Text scope:** The Latin version (siglum **L2**, also cited as L¹ in older literature) covers **Asc. Is. 2:14–3:13 and 7:1–19** — two short fragments, nothing else of the work survives in Latin.
- **First edition:** Angelo Mai, *Scriptorum veterum nova collectio* III.2 (Rome, 1828), pp. 238–239, working from a hurried, imperfect collation made before he left Milan (not directly from the manuscript in Rome). Mai's text is now considered defective.
- **Modern critical edition:** Claudio Leonardi, in Paolo Bettiolo et al. (eds.), *Ascensio Isaiae: Textus* (Corpus Christianorum Series Apocryphorum 7; Turnhout: Brepols, 1995), pp. 205–209.
- **Dedicated codicological study:** Claudio Leonardi, "Il testo dell'«Ascensio Isaiae» nel Vat. lat. 5750," *Cristianesimo nella Storia* 1 (1980), 59–74. **This is almost certainly where the exact folio numbers are recorded** — I could not access it (not open-access; not indexed with folio-level detail in any free source I could reach).
- **Underlying manuscript date:** the erased original is assigned to the 5th–6th century.

## 2. Why this isn't a simple "transcribe folios X–Y" answer

Vat.lat.5750 is a **complex, multi-layer palimpsest**, not a single erased text under one new one. Per the Vatican's own collation notes (bound into the front of the DigiVatLib scan — see the "Notice" and 4-page "Scriptio superior" diagram, canvases `note`/`note.fascicolazione.1-4`):

- The **visible/upper text** (~8th century, Bobbio) is Cardinal Mai's other famous find in this book: letters of **Fronto**, plus **Symmachus**, *Scholia Bobiensia in Ciceronem*, a Gothic/Arian commentary on John, a *Tractatus Arianorum*, and scraps of Persius/Juvenal — spread across 286 pages / 73 conservation folders.
- Each page of that upper text reuses parchment from an **older, separately erased manuscript**, color-coded in the Vatican's diagram by source.
- I visually checked the page-range the diagram labels **"Tractatus Arianorum"** (pp. 65–78, 191–210, 275–286 / folders 18–21, 50–54, 71–73) via the IR (`.[03.wl.0000]`) multispectral scans, on the hypothesis that this was the same theological-collection layer associated with the Latin Isaiah fragment (per Gryson's work on the related Bobbio Arian palimpsests, CPL 705, split between Vat.lat.5750 and Ambrosiana S.P. 9/1-2).
- **Important correction:** the Vatican's diagram is titled "**Scriptio superior**" — its labels (Fronto, Symmachus, Tractatus Arianorum, etc.) identify the *upper/newer* 8th-century text, not the erased scriptio inferior. When I inspected IR scans of the "Tractatus Arianorum" page range (folders 18–21, 50–54, 71–73) and read a clear, ruling-aligned block of conciliar/canon text (Eutyches, Cyril to Nestorius, numbered canons), that legible text is most likely the **upper** text itself (plausible content for a treatise on trinitarian/christological heresies), not the erased lower layer. The genuinely erased scriptio inferior — a fainter, skewed text visible crossing underneath in several of these images — is what I never actually attempted to read, and that's the layer Charles's "codex rescriptus of the Acts of Chalcedon" citation refers to.
- Net effect: **the image-based identification pass is inconclusive and shouldn't be trusted.** I likely mis-identified which script layer I was looking at, and reliably separating superior/inferior text on a skewed, centuries-erased layer from a downloaded JPEG isn't something to lean on. Folio identification for the Isaiah fragments remains fully open.

## 3. Useful technical info for whoever does the imaging pass

- IIIF manifest: `https://digi.vatlib.it/iiif/MSS_Vat.lat.5750/manifest.json` (869 canvases).
- Each of the 73 conservation folders has **3 images**: natural light (canvas label `N`), UV (`N.[02.wl.0000]`), IR (`N.[03.wl.0000]`) — IR generally reads the erased under-text best.
- Image URL pattern: `https://digi.vatlib.it/iiifimage/MSS_Vat.lat.5750/<filename>.jp2/full/2000,/0/default.jpg`
- Folders **18–21, 50–54, 71–73** were sampled (one IR image per folder) but the read is unreliable — see correction above. Do not treat these as ruled in or out.
- Not yet checked at all: the remaining ~60 folders.
- **Do not repeat the image-scanning approach without a way to reliably distinguish scriptio superior from scriptio inferior** (e.g. actual codicological training, or processed/enhanced multispectral data rather than a single JPEG per side) — casual visual inspection risks reading the wrong layer, as happened here.
- Recognizable Latin vocabulary to search for once scanning further folders: Ezechias (Hezekiah), Manasses, Beliar/Sammael, angelus, caelum/caelorum, propheta — apocalyptic/heavenly narrative language, very different register from the conciliar text found so far.

## 3b. Mai's original 1828 edition — the real picture (confirmed, not guessed)

Read directly from Mai's *Scriptorum Veterum Nova Collectio* III.2 (archive.org `bub_gb_d9A_AAAAcAAJ`), "De sequentibus fragmentis, editoris prologus" and the "Sermonum Arrianorum" section:

- **Vat.lat.5750 is a *triple*-layer palimpsest, not double.** Mai: "the second writing of both volumes [Vatican + Ambrosiana], about the 8th century, holds the First Council of Chalcedon speaking in Latin; but that older [writing] which lies hidden beneath the traces of the synod is of varied kind and subject." I.e.:
  1. **Visible/newest text** (~8th c., Bobbio): Fronto, Symmachus, Cicero scholia, etc. — what the Vatican's modern "Scriptio superior" diagram maps.
  2. **Middle erased layer** (~5th–6th c.): **Acts of the Council of Chalcedon, in Latin** — this is almost certainly what my IR image inspection (see §3) actually read (Eutyches, Cyril to Nestorius, conciliar canons). That reading was probably accurate; it's just the wrong layer for our purposes.
  3. **Oldest, deepest erased layer** (5th c.): the "**Sermonum Arrianorum fragmenta**" — a miscellaneous Arian-controversy dossier. **This is where the Ascensio Isaiae excerpts live.**
- Mai's edition gives internal page numbers for our fragments within his reconstruction of that dossier: **"Fragmentum XX" (= Asc. Is. 2:14–3:13) at his "P. 191"/"192"; "Fragmentum XXI" (= Asc. Is. 7:1–19) at his "P. 205."** A footnote lists the pages preserved at the Ambrosiana (**corrected 2026-08-07 against a direct copy of the printed text, see §3h — actually 17, 18, 19, 20, 23, 24, 25, 26, 29, 30, 31, 32, 115, 116**); everything else, including 191/192/205, is "*reliquae vaticanae*" — i.e. in the Vatican volume (Vat.lat.5750), not Milan.
- **Caveat, in Mai's own words:** he could not establish a certain order for this specific dossier — no quire numbers survived, part of the leaves were inaccessible to him in Milan, and he reconstructed only a "probable" sequence from textual continuity. So his "P. 191/192/205" are **his own reconstructed page numbers for a disordered collection, not a direct index into the physical manuscript's current foliation.** Mapping them to actual folios is exactly the work Leonardi did in 1980 (using Mercati's improved collation, per Charles's acknowledgment) and presumably refined further in CCSA 7 (1995).
- Practical implication for imaging: if we ever go back to the multispectral scans, we're now looking for **the deepest of three text layers** — expect it to be fainter/harder to read than what I sampled before, likely requiring more than a single natural/UV/IR JPEG per side to recover reliably.

## 3c. Confirmed citation (Haelewyck, *Clavis Apocryphorum Veteris Testamenti*, 1998, pp. 204–205)

Dr. Penner's Zotero library holds Haelewyck (Turnhout, 1998), which states directly, citing both Mai 1828 and Charles 1900:

> "Cap. II, 14 – III, 13; VII, 1–19: A. Mai... p. 238–239, e cod. (palimps.) Città del Vaticano, Bibl. Apost. Vatic., vatic. lat. 5750, **p. 191–192 et 205–206**, saec. V/VI"

This **confirms Mai's page numbers as the standing scholarly citation** (Haelewyck wrote after both Leonardi 1980 and CCSA 7 1995, cites both, and repeats these numbers unchanged):

- **Asc. Is. 2:14–3:13 → Vat. lat. 5750, pp. 191–192**
- **Asc. Is. 7:1–19 → Vat. lat. 5750, pp. 205–206**

**Remaining gap:** these are pages in the reconstructed pagination of the erased "Sermonum Arrianorum" collection (see §3b) — not necessarily the same numbering as DigiVatLib's current conservation-folder scheme. Mapping "p. 191–192" / "p. 205–206" to an actual folder/canvas number for imaging is the piece we still need from Leonardi 1980/1995.

## 3d. Checked the Vatican site itself (OPAC + DigiVatLib) — no folio index exists there

- DigiVatLib's IIIF manifest metadata has no physical/collation description beyond shelfmark.
- The Vatican OPAC record for Vat.lat.5750 (`opac.vatlib.it/mss/detail/Vat.lat.5750`) links exactly **one** cataloged "work" within the manuscript: **"Concilium Chalcedonense (451), Actiones I–XVI; interpretatio latina Rustici"** (Rusticus Diaconus's Latin translation of the Chalcedon council acts), dated **sec. VII–VIII (676–725)** — record ID 224254. No folio range is given even for this.
- This is a useful independent confirmation, though: that date/description matches almost exactly what Mai called the "*scriptura secunda*" of both volumes (§3b) — corroborating that the conciliar/Eutyches text I read in the IR scans on folders 18–21, 50–54, 71–73 (§3) really is this Chalcedon-acts layer. Per Mai, the Arian/Isaiah layer is erased **directly underneath the same physical leaves** as the Chalcedon acts.
- **Net effect:** the Vatican's own site does not expose folio-level location for either the Chalcedon-acts layer or the Isaiah layer beneath it — that mapping only exists in Leonardi's specialized codicological work.

## 3f. Correction: "Tractatus Arianorum" in the upper-text diagram is a false friend

Re-examined the "Scriptio superior" diagram (§3) more carefully. **Folders 18–21, 50–54, 71–73 should be dropped as a candidate** — the reasoning that led to them was flawed:

- In the diagram, "Tractatus Arianorum" (pp. 65–78) sits in a fascicle grouped with "Commentarius Gothicus in Johannem" (a Gothic/Arian-tradition commentary on John, pp. 57–62), "Persius cum commentariis," and "Iuvenalis cum commentariis" — all clearly *freshly-copied 8th-century Bobbio texts*, the same status as Fronto/Symmachus/Cicero-scholia elsewhere in the diagram. Nothing marks it as erased or older.
- This means "Tractatus Arianorum" here is **its own distinct 8th-century upper-text item** (an anti-Arian treatise the Bobbio scribe copied, thematically paired with the Gothic John commentary) — **not** the same thing as Mai's erased 5th-century "Sermonum Arrianorum" fragment collection that contains the Isaiah excerpts. The shared word "Arianorum" between the two is a modern-cataloging coincidence, not a real link across layers.
- The conciliar/Eutyches text read via IR on folders 18–21/50–54/71–73 (§3) is therefore most likely simply this labeled upper-text treatise's own content (discussing church-council history as part of its argument) — consistent with the diagram, not evidence of a deeper Chalcedon-acts layer specifically at that location.
- **Conclusion at the time: no reliable physical-folio candidate.** *(Superseded — see §3g.)*

## 3g. Correction of the correction: pp. 191–192 / 205–206 appear directly in the diagram — strong candidate identified

Dr. Penner spotted that the "Fasc. VII–VIII" section of the Vatican's own "Scriptio superior" diagram lists, labeled "Tractatus Arianorum": **pp. 191–192, 193–194, 195–196, 197–198, 199–200, 201–202, 203–204, 205–206, 207–208, 209–210** — i.e. it contains Mai's own cited page numbers (191–192, 205–206; §3b, §3c) verbatim.

This means §3f's "false friend / coincidence of naming" reasoning was wrong on one key point: **Mai was not using an independently reconstructed page numbering for the lost ancient collection — he was citing the physical page numbers of the rescript (upper-text) codex itself**, the same "pp." scheme the modern diagram uses. So this is not a naming coincidence; it's a direct physical location match.

- pp. 191–210 (Fasc. VII–VIII) span **conservation folders 50–53** (four nested bifolia), with folder 54 covering 207–210 immediately after.
- Quires of this nested-bifolium type pair symmetrically (outermost sheet = first + last leaf of the group). If that holds here, **folder 50 (outermost of the 50–53 group) likely carries both target pages on its two leaves: pp. 191–192 on one side, pp. 205–206 on the other** — i.e. both Ascension of Isaiah fragments on a single physical bifolium. This is a reasoned inference from the nesting pattern, not yet verified against the actual images leaf-by-leaf.
- This is consistent with what was read off folder 50's IR scan in §3 (before the layer mix-up was diagnosed): a clear doctrinal/treatise-register Latin text ("unicam rem nostram... catholicum... apostolica moderatio") — fitting for the labeled "Tractatus Arianorum" upper text itself, not a different conciliar-acts layer. **The Isaiah text should be the fainter, skewed layer underneath that same clear text on folder 50 (and 51–53 as backup) — not yet specifically examined.**

**Current best working hypothesis: conservation folder 50 (Fasc. VII–VIII, first bifolium) is the primary candidate for both Asc. Is. fragments.** Still wants confirmation — either by carefully re-imaging/reading the buried layer specifically, or by Leonardi/Ehrle when they arrive via ILL.

## 3e. Ehrle 1906 facsimile edition — likely the real source, not freely available online

The DigiVatLib "Notice" (§3) itself cites, for "the precise identification of the upper and lower texts of each page": **F. Ehrle, *Praefatio*, in *M. Cornelii Frontonis aliorumque reliquiae quae codice Vaticano 5750 rescripto continentur* (Codices e Vaticanis Selecti, Series Maior, 7), Milan: Hoepli, 1906, pp. 5–31** (scriptio superior specifically at pp. 6–7 — implying the rest of pp. 5–31 covers the lower text(s), i.e. exactly what we need).

Searched archive.org, HathiTrust, Google Books, and the Bavarian State Library (MDZ) — **no free digitized copy found**. It's still sold today as a facsimile reprint via Vatican Library Publishing, which may explain why the original photographic plates haven't been prioritized for open digitization despite being public domain since 1906. The Vatican's own "Vatican Palimpsests" online exhibit (spotlight.vatlib.it/palimpsests, by A. Németh) doesn't cover Vat.lat.5750 either — its curated case studies center on the more famous Vat.lat.5757 (Cicero's *De re publica*).

**Recommend adding to the StFX ILL request**, alongside the three Leonardi/Mai items already in transit — this may be the earliest and most authoritative source for the physical folio-level collation of all three text layers.

## 3h. Cross-check against a directly-supplied copy of Mai's printed text (2026-08-07)

Dr. Penner supplied a scan (Google Books, "Digitized by Google" watermark, pp. 208–239, filename `3997429120007196.pdf`) of exactly this section: "Sermonum Arrianorum Fragmenta Antiquissima," Fragmenta I–XXI, with Mai's own footnotes and refutation apparatus. This is the same primary text as the archive.org copy (`bub_gb_d9A_AAAAcAAJ`) used for §3b, just a different digitization — **not** the Leonardi 1980, Leonardi/CCSA 7 1995, or Ehrle 1906 items still out via ILL; it corresponds to the Mai 1828 item on that ILL list, for which the plan already noted "Already in hand... the ILL copy may still be worth having for a cleaner scan of pp. 238–239."

Checked directly against §3b's claims:

- **Confirmed exact:** Fragmentum XX opens at Mai's marginal "P. 191." (with "P. 192." partway through), on printed page 238; Fragmentum XXI opens at marginal "P. 205." on printed page 239. Matches §3b and the Haelewyck citation (§3c) precisely.
- **Confirmed exact:** the footnote on printed p. 208 (opening of Fragmentum I) reads "*Fragmenta haec partim ex ambrosiano codice rescripto, partim e vaticano item rescripto proferuntur ... Reliquae vaticanae*" — confirming the Ambrosian/Vatican split and the "reliquae vaticanae" wording quoted in §3b.
- **Correction found:** the actual Ambrosian page list in that footnote is "**17. 18. 19. 20. 23. 24. 25. 26. 29. 30. 31. 32. 115. 116.**" — not "15–20, 27, 29–32" as previously recorded in §3b (likely a transcription slip when that footnote was first paraphrased). Fixed in §3b above. This doesn't change the conclusion (pp. 191/192/205 are still *reliquae vaticanae*, i.e. in Vat.lat.5750 not the Ambrosiana), but the corrected list is worth having right if the Ambrosian pages ever become independently relevant (e.g. cross-checking against Ambrosianae codex facsimiles).
- Also confirmed: the editorial footnote at the head of Fragmentum XX ("*Quae sequuntur, fragmenta duo, nempe XVIIII. et XX, petita videntur ex apocryphis veteris testamenti libris*") — Mai himself flags these two as drawn from OT apocrypha, i.e. this is Mai's own contemporary recognition of the Ascension/Vision of Isaiah material, not a later scholarly identification.

**Not yet saved to the repo as a file** — the PDF was supplied inline in conversation, not as a file path on disk. If it's worth keeping alongside the archive.org copy (e.g. as a cleaner source for OCR/collation), let me know where to file it (a `transcription/sources/` folder doesn't exist yet).

## 4. Next step

**Status (2026-08-07): requested via StFX Interlibrary Loans**, all three of:
- Leonardi, "Il testo dell'«Ascensio Isaiae» nel Vat. lat. 5750," *Cristianesimo nella Storia* 1 (1980), 59–74. [the key source — should state the actual folios]
- Leonardi, "La tradizione latina dell'Ascensione Isaiah," in *Ascensio Isaiae: Textus*, CCSA 7 (Turnhout, 1995), 198–233 — Lat1 text at 193–209, Lat2 at 211–233.
- Mai, "Sermonem Arrianorum... Fragmenta antiquissima in rescriptis membranis reperta," *Scriptorum Veterum Nova Collectio* III.2 (Roma, 1828), 238–239. **In hand twice over** — the archive.org copy (`bub_gb_d9A_AAAAcAAJ`, public domain) used for §3b, plus a second Google Books digitization of pp. 208–239 supplied 2026-08-07 and cross-checked against §3b in §3h (one correction found and fixed). Not blocking; still worth having Leonardi/Ehrle for the folio-level codicology this text alone doesn't give.
- Ehrle, *Praefatio*, in *M. Cornelii Frontonis aliorumque reliquiae quae codice Vaticano 5750 rescripto continentur* (Codices e Vaticanis Selecti, Series Maior, 7), Milan: Hoepli, 1906, pp. 5–31 — recommended addition, see §3e.

**Also worth adding (2026-08-07, from the pivot to a different benchmark manuscript — see status note at top of file):** Dolbeau, "'De vita et obitu prophetarum'. Une traduction médiolatine des Vies grecques des Prophètes," *Revue Bénédictine* 100 (1990), 507–531 — a direct medieval Latin translation of the same Greek Vitae Prophetarum tradition as Codex Marchalianus (Vat.gr.2125). Not blocking the new plan (Isidore/Vat.lat.629 is already in hand), but would be worth evaluating as a closer Greek-parallel alternative once available. See [latin_isidore_ortu_obitu_patrum_plan.md](latin_isidore_ortu_obitu_patrum_plan.md) §1.

This manuscript itself is parked (see status note at top) — the Leonardi/Mai/Ehrle items remain useful for the codicological record even though Vat.lat.5750 is no longer the active benchmark target.
