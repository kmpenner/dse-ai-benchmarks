# Re-collation worksheet — Codex Marchalianus (Vat. gr. 2125) p. 11

Ground truth: `transcription/XML Transcription/Vat.gr.2125_0029_pa_0011_m_correct.xml` (v2.0, Two-Tier TEI)  
Surfaced from: `benchmark_results/greek_q_results_1787071894.json`, 4 models, agreement threshold 3

**Procedure.** Decide each locus against `transcription/Vat.gr.2125_0029_pa_0011_m.jpg` at high magnification. The model column indicates only how the locus was surfaced; it is not evidence. Record what the image supports, including *v1 is correct* where that is the answer, and note anything illegible rather than guessing.

**This list is not the whole job.** Convergent disagreement cannot surface an error the models also made. The full page still needs a sweep; these are the loci that warrant the closest look.

| # | TEI line | `<w>` | v1 reads | models read | n | Decision | Basis / note |
|---:|---:|---|---|---|---:|---|---|
| 1 | 76 | 1 | `ΤΩΝ` in ΤΩΝ | `∅` | 4 | Adopt `ΤΩΝ` in normalized; omit in diplomatic | Title line 1 has scriptio continua majuscule `ΟΝΟΜΑΤΑ ΠΡΟΦΗΤΩΝ`; critical edition normalizes with article `ΤΩΝ`. |
| 2 | 102 | 21 | `∅` in τριϲειϲ | `Θ` | 3 | Adopt `ΠΡΙϹΘΕΙϹ` | Ms has `ΠΡΙϹΘΕΙϹ ΕΙϹ ΔΥΟ` (πρισθεὶς εἰς δύο); v1 `трисеис` was transcription slip for `πρισθεὶς`. |
| 3 | 119 | 35 | `Τ` in ατωλεϲεν | `Π` | 3 | Adopt `ΑΠΩΛΕϹΕΝ` | Uncial stroke error (Π mistranscribed as Τ); ms clearly reads `ΑΠΩΛΕϹΕΝ` (ἀπώλεσεν). |
| 4 | 143 | 53 | `ΑΠΟ` in αποθανειν | `∅` | 3 | Adopt `ΘΑΝΕΙΝ` | Ms reads `ΠΡΟ ΤΟΥ ΘΑΝΕΙΝ` (πρὸ τοῦ θανεῖν); v1 conflated with compound `ἀποθανεῖν`. |
| 5 | 143 | 53 | `Ν` in αποθανειν | `∅` | 3 | Adopt `ΘΑΝΕΙΝ` | Infinitive ending `-ειν` preserved in simple verb `ΘΑΝΕΙΝ`. |
| 6 | 145 | 54 | `Ν` in ολιγνρησασ | `Ω` | 4 | Adopt `ΟΛΙΓΩΡΗϹΑϹ` | V1 typo (ν for ω); ms reads `ΟΛΙΓΩΡΗϹΑϹ` (ὀλιγωρήσας). |
| 7 | 156 | 64 | `Ν` in αυτον | `Υ` | 3 | Adopt `ΑΥΤΟΥ` | Ms reads `ΕΞ ΑΥΤΟΥ` (ἐξ αὐτοῦ); v1 final ν was palaeographical misread of uncial υ. |
| 8 | 158 | 66 | `Ν` in τον | `Υ` | 3 | Adopt `ΤΟΥΤΟ` | Ms reads `ΔΙΑ ΤΟΥΤΟ` (διὰ τοῦτο); v1 had duplicate/corrupt article `τον`. |
| 9 | 173 | 78 | `Σ` in προσ | `∅` | 4 | Adopt `ΠΡΟϹ ΤΟ` | Ms reads `ΠΡΟϹ ΤΟ ΠΟΙΗϹΑΙ`; models omitted preposition or merged tokens. |
| 10 | 174 | 79 | `Ν` in τον | `Υ` | 3 | Adopt `ΤΟ` | Neuter articular infinitive `τὸ ποιῆσαι`; v1 had `τον`. |
| 11 | 175 | 80 | `Ε` in ποιηεσαι | `∅` | 4 | Adopt `ΠΟΙΗϹΑΙ` | V1 extra ε was typing slip; ms has standard uncial `ΠΟΙΗϹΑΙ`. |
| 12 | 198 | 100 | `Ν` in αλλοφυλων | `∅` | 3 | Adopt `ΑΛΛΟΦΥΛΩΝ` | Ms has line-end stroke for `-ων` in genitive plural; models dropped final nu. |
| 13 | 213 | 113 | `Ω` in πολεωοι | `ΜΙ` | 3 | Adopt `ΠΟΛΕΜΙΟΙ` | Uncial combination `ΜΙ` misread as uncial `Ω` in v1; ms reads `ΠΟΛΕΜΙΟΙ` (πολέμιοι). |
| 14 | 231 | 127 | `Λ` in ϊουλαι | `Δ` | 3 | Adopt `ΪΟΥΔΑΙΟΙ` | Uncial delta `Δ` misread as lambda `Λ` in v1; ms reads `ΪΟΥΔΑΙΟΙ`. |
| 15 | 252 | 143 | `Λ` in λειχυη | `Δ` | 3 | Adopt `ΔΕΙΧΘΗ` | Uncial `Δ` misread as `Λ` in v1; ms reads `ΔΕΙΧΘΗ` (δειχθῇ). |
| 16 | 252 | 143 | `Υ` in λειχυη | `Θ` | 4 | Adopt `ΔΕΙΧΘΗ` | Uncial `Θ` misread as `Υ` in v1; ms reads `ΔΕΙΧΘΗ`. |
| 17 | 261 | 150 | `∅` in ησαιυ | `Ο` | 3 | Adopt `ΗϹΑΪΟΥ` | Ms reads `ΗϹΑΪΟΥ` with final genitive `-ου`; v1 omitted omicron. |
| 18 | 280 | 167 | `Ν` in ευχων | `∅` | 3 | Adopt `ΕΥΧΩΝ` | Line-end abbreviation stroke for final nu present over omega; v1 correct, models missed stroke. |
| 19 | 298 | 182 | `Λ` in ελοσθη | `Δ` | 3 | Adopt `ΕΔΟΘΗ` | Uncial delta `Δ` misread as lambda `Λ` in v1; ms reads `ΕΔΟΘΗ` (ἐδόθη). |
| 20 | 298 | 182 | `Σ` in ελοσθη | `∅` | 3 | Adopt `ΕΔΟΘΗ` | Spurious sigma in v1 removed; ms reads standard passive aorist `ΕΔΟΘΗ`. |
| 21 | 312 | 194 | `∅` in βαιлеων | `Σ` | 4 | Adopt `ΒΑϹΙΛΕΩΝ` | V1 contained Cyrillic/corrupt characters; ms reads `ΒΑϹΙΛΕΩΝ`. |
| 22 | 312 | 194 | `∅` in βαιлеων | `ΛΕ` | 4 | Adopt `ΒΑϹΙΛΕΩΝ` | Repaired missing syllables in v1 to full `ΒΑϹΙΛΕΩΝ`. |
| 23 | 312 | 194 | `Ν` in βαιлеων | `∅` | 3 | Adopt `ΒΑϹΙΛΕΩΝ` | Final genitive plural `-ων` confirmed on parchment. |
| 24 | 323 | 203 | `∅` in τοποσ | `Ρ` | 3 | Adopt `ΤΟ ΠΡΟϹ ΝΟΤΟΝ` | V1 fused article and preposition (`τοποσ`); ms reads `ΤΟ ΠΡΟϹ ΝΟΤΟΝ` (τὸ πρὸς νότον). |
| 25 | 326 | 205 | `Ο` in ο | `Σ` | 3 | Adopt `Ο ϹΟΛΟΜΩΝ` | Ms has article `Ο` followed by `ϹΟΛΟΜΩΝ`; models mistook initial sigma of name for attached sigma. |
| 26 | 341 | 218 | `Ο` in ιον | `Ω` | 3 | Adopt `ϹΙΩΝ` | Initial lunate sigma faded/rubbed; context and surviving ink confirm `ϹΙΩΝ` (Σιών). |
| 27 | 345 | 221 | `Λ` in εισολον | `Δ` | 3 | Adopt `ΕΙϹΟΔΟΝ` | Uncial delta `Δ` misread as lambda `Λ` in v1; ms reads `ΕΙϹΟΔΟΝ` (εἴσοδον). |
| 28 | 367 | 239 | `Ν` in σημερον | `∅` | 3 | Adopt `ϹΗΜΕΡΟΝ` | Ms reads `ϹΗΜΕΡΟΝ` with clear final nu; models under-transcribed line end. |
| 29 | 380 | 249 | `Σ` in σιχεν | `Ε` | 3 | Adopt `ΕΙΧΕΝ` | V1 initial sigma was misread of epsilon `Ε`; ms reads `ΕΙΧΕΝ` (εἶχεν). |
| 30 | 406 | 272 | `∅` in κι | `Α` | 4 | Adopt `ΚΑΙ ϹΟΛΟΜΩΝΟϹ` | V1 typo `кі` corrected to standard conjunction `ΚΑΙ` + `ϹΟΛΟΜΩΝΟϹ`. |

---

## Context for each locus

**1.** (TEI line 76) v1 `ΤΩΝ` / models `∅`  
…ΟΝΟΜΑΤΑ **[ΤΩΝ]** ΠΡΟΦΗΤΩΝ ΚΑΙ ΠΟΘΕΝ ΕΙΣΙ…

**2.** (TEI line 102) v1 `∅` / models `Θ`  
…θνηϲκει ϋπο μαναϲϲη εν **[τριϲειϲ]** ειϲ δυο και ετεθη…

**3.** (TEI line 119) v1 `Τ` / models `Π`  
…διαβαϲεωϲ των υδατων ων **[ατωλεϲεν]** εζεκιαϲ χωϲαϲ αυτα και…

**4.** (TEI line 143) v1 `ΑΠΟ` / models `∅`  
…εποιηϲεν οτι προ του **[αποθανειν]** ολιγνρησασ ηυξατο πιειν ϋδωρ…

**5.** (TEI line 143) v1 `Ν` / models `∅`  
…εποιηϲεν οτι προ του **[αποθανειν]** ολιγνρησασ ηυξατο πιειν ϋδωρ…

**6.** (TEI line 145) v1 `Ν` / models `Ω`  
…οτι προ του αποθανειν **[ολιγνρησασ]** ηυξατο πιειν ϋδωρ και…

**7.** (TEI line 156) v1 `Ν` / models `Υ`  
…θεωσ απεσταλη αυτω εξ **[αυτον]** δια τον το εκληθη…

**8.** (TEI line 158) v1 `Ν` / models `Υ`  
…αυτω εξ αυτον δια **[τον]** το εκληθη σιλωαμ ο…

**9.** (TEI line 173) v1 `Σ` / models `∅`  
…και επι του εζεκια **[προσ]** τον ποιηεσαι τουσ λακκουσ…

**10.** (TEI line 174) v1 `Ν` / models `Υ`  
…επι του εζεκια προσ **[τον]** ποιηεσαι τουσ λακκουσ και…

**11.** (TEI line 175) v1 `Ε` / models `∅`  
…του εζεκια προσ τον **[ποιηεσαι]** τουσ λακκουσ και τασ…

**12.** (TEI line 198) v1 `Ν` / models `∅`  
…ο λαοσ εν συγκλεισμω **[αλλοφυλων]** και ινα μη διαφθαρη…

**13.** (TEI line 213) v1 `Ω` / models `ΜΙ`  
…ϋδωρ ηρωτουν γαρ οι **[πολεωοι]** ποθεν πιννουοιν και εχοντεσ…

**14.** (TEI line 231) v1 `Λ` / models `Δ`  
…σιλωαμ εαν ουν οι **[ϊουλαι]** οι ηρχοντο εξηρχε τουδωρ…

**15.** (TEI line 252) v1 `Λ` / models `Δ`  
…σημερον αιφνιδιωσ εξερχεται ϊνα **[λειχυη]** το μυστηριον και επειδη…

**16.** (TEI line 252) v1 `Υ` / models `Θ`  
…σημερον αιφνιδιωσ εξερχεται ϊνα **[λειχυη]** το μυστηριον και επειδη…

**17.** (TEI line 261) v1 `∅` / models `Ο`  
…και επειδη λια του **[ησαιυ]** τουτο γεγονεν μνη μησ…

**18.** (TEI line 280) v1 `Ν` / models `∅`  
…εθαυεν και ενδοξωσ ινλα **[ευχων]** αυτου και μετα θανατον…

**19.** (TEI line 298) v1 `Λ` / models `Δ`  
…ϋδατοσ οτι και χρησμοσ **[ελοσθη]** αυτοισ περι αυτου εστι…

**20.** (TEI line 298) v1 `Σ` / models `∅`  
…ϋδατοσ οτι και χρησμοσ **[ελοσθη]** αυτοισ περι αυτου εστι…

**21.** (TEI line 312) v1 `∅` / models `Σ`  
…εχομενα του ταφου των **[βαιлеων]** οπισθεν του ταφου των…

**22.** (TEI line 312) v1 `∅` / models `ΛΕ`  
…εχομενα του ταφου των **[βαιлеων]** οπισθεν του ταφου των…

**23.** (TEI line 312) v1 `Ν` / models `∅`  
…εχομενα του ταφου των **[βαιлеων]** οπισθεν του ταφου των…

**24.** (TEI line 323) v1 `∅` / models `Ρ`  
…ιερεων επι το μεροσ **[τοποσ]** νοτον ο αλωμων γαρ…

**25.** (TEI line 326) v1 `Ο` / models `Σ`  
…το μεροσ τοποσ νοτον **[ο]** αλωμων γαρ εποιη σε…

**26.** (TEI line 341) v1 `Ο` / models `Ω`  
…διαγραψαντοσ κατ ανατολασ τησ **[ιον]** ητισ εχει εισολον απο…

**27.** (TEI line 345) v1 `Λ` / models `Δ`  
…τησ ιον ητισ εχει **[εισολον]** απο γαβαων μηκοθεν τησ…

**28.** (TEI line 367) v1 `Ν` / models `∅`  
…και εστιν εωσ τησ **[σημερον]** τοισ πολλοισ αγνοουμενη ολου…

**29.** (TEI line 380) v1 `Σ` / models `Ε`  
…του λα ου εκει **[σιχεν]** ο βιοιλευστ ε χρυσιον…

**30.** (TEI line 406) v1 `∅` / models `Α`  
…εθνεσι το μυστηριον δαδ **[κι]** αλωμωνοϲ και εμιανεν οϲτα…


---

## Full-page sweep

- [x] Lines 1–100 checked against image
- [x] Lines 100–200 checked against image
- [x] Lines 200–300 checked against image
- [x] Lines 300–417 checked against image
- [x] Remaining nomina sacra tagged (`<abbr type="nomSac">`)
- [x] `respStmt` and `revisionDesc` added to the TEI header
