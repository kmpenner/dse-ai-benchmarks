---
name: biblindex
description: Use when Ken wants patristic or early/medieval Christian (and Philo) quotations, allusions or lemmata of a biblical passage from BiblIndex (biblindex.org), e.g. "who cites Isa 8:1", "BiblIndex hits for LXX Ps 21", "patristic reception of this verse", or a quotation list filtered by author, work, genre, language or date. Works without API access by driving Ken's real Chrome.
---

# BiblIndex (no API)

BiblIndex (Sources Chrétiennes / CNRS) indexes biblical references in Christian literature, 1st–13th c. Ken has **no API key**, and the site sits behind a **Cloudflare managed challenge**:

- `curl`, `requests` and WebFetch get only "Just a moment...". Don't try them.
- The app's built-in browser pane loops on the checkbox and never clears.
- **Use Claude in Chrome** (`mcp__claude-in-chrome__*`, Ken's real Chrome). Never click the Cloudflare box yourself: it's a CAPTCHA. If the tab shows "Performing security verification", ask Ken to tick it in that tab, then continue. Clearance lasts a while, so later searches in the session don't need it again.

## Workflow

1. Load the Chrome tools in one ToolSearch (`tabs_context_mcp, tabs_create_mcp, navigate, javascript_tool, get_page_text, computer, tabs_close_mcp`). Open a tab at `https://www.biblindex.org/en/quotations/search` and confirm the title is "Search for biblical quotations • BiblIndex". If a cookie banner appears, click **Decline**.
2. Paste [scripts/biblindex_fetch.js](scripts/biblindex_fetch.js) into `javascript_tool`, ending with the call you need:
   ```js
   await biblindexRef({book: 29, sc: 8, sv: 1, ec: 8, ev: 1})            // Isa 8:1, all Bibles
   await biblindexRef([{book: 29, sc: 7, sv: 14}, {book: 47, sc: 1, sv: 23}], {bible: 3})
   ```
   It fetches every result page in the background (same-origin fetch, 50 rows/page) and returns `{total, count, columns}`. Check that `count == total`.
3. Read the rows with `biblindexSlice(0, 40)`, `biblindexSlice(40, 40)`, …, then write them to a CSV/JSON in the project (e.g. `data/biblindex/<book>_<ch>_<v>.csv`). The JS can't write to disk, and output that contains URLs gets blocked by the tool.
4. Close the tab when done.

Result columns: `Biblical reference` (prefixed with the Bible siglum, e.g. `[LXX] Is 8:1-2`), `Author(s)`, `Work`, `Edition` (e.g. `PG87`, `CCSG14`), `Position` (col./p., line), `Type` (`lemma` etc.), `Content`, `Description`, `Quoted author`, `Source`. Exact duplicate rows do occur (separate index entries at the same locus). Keep them, but say so when counting.

## URL parameters (GET `/en/quotations/search`)

Page 1 needs `action=submit`. Later pages drop it and add `page=N`; `quotations_filters[pageNumber]` does nothing. A direct `navigate` to a hand-built URL sometimes bounces to the home page, while in-page `fetch` with the same params works. So use the script.

| Param `quotations_filters[...]` | Meaning |
|---|---|
| `bible` | Reference Bible (omit = all) |
| `sequences][i][book` / `bookGroup` | Passage *i* (repeatable) |
| `sequences][i][startChapter`/`startVerse`/`endChapter`/`endVerse` | Range |
| `biblicalText` | Character-string search in the Bible text |
| `genre`, `theme` | Numeric ids (read the `<select>` options on the search page) |
| `language][]` | `grc`, `la`, `syc`, `cop`, `xcl` (Armenian), `ar`, `arc`, `am` (Ethiopic) |
| `dateFrom][date`, `dateTo][date` (+ `][bc]=1`) | Date range |
| `keywords`, `clavis` | Free keywords; CPG/CPL clavis number |
| `author`, `work`, `edition` | Hidden ids, set by the autocomplete widgets. To filter by author, fill the form in the UI, submit, and pass the resulting `location.search` to `biblindexFetch(location.search)` |

**Bible ids:** 1 BHS · 3 Septuagint · 4 NT Graece · 2 Vulgate · 13 Peshitta · 14 NT Syriac · 16 Latin Pseudepigrapha · 29 Greek Pseudepigrapha · 15 Brenton · 9 Giguet · 6 Douay-Rheims · 10 Sacy · 5 NRSV+Apoc · 7 TOB · 8 BJ · 30/31 Pseudepigrapha (en/fr).

**Book groups:** 3 Pentateuch · 9 Prophetic · 18 Other writings · 21 Deuterocanonical · 51 Gospels · 55 Acts · 52 Pauline · 54 Johannine Ep.+Rev · 2 New Testament.

**Book ids** (BiblIndex numbering; deuterocanonicals are interleaved, so don't assume Protestant order):
1 Gen · 2 Exod · 3 Lev · 4 Num · 5 Deut · 6 Josh · 7 Judg · 8 Ruth · 9 1 Sam · 10 2 Sam · 11 1 Kgs · 12 2 Kgs · 13 1 Chr · 14 2 Chr · 15 Ezra · 16 Neh · 17 Tob · 18 Jdt · 19 Esth · 20 1 Macc · 21 2 Macc · 22 Job · 23 Ps · 24 Prov · 25 Eccl · 26 Song · 27 Wis · 28 Sir · 29 Isa · 30 Jer · 31 Lam · 32 Bar · 33 Ezek · 34 Dan · 35 Hos · 36 Joel · 37 Amos · 38 Obad · 39 Jonah · 40 Mic · 41 Nah · 42 Hab · 43 Zeph · 44 Hag · 45 Zech · 46 Mal · 47 Matt · 48 Mark · 49 Luke · 50 John · 51 Acts · 52 Rom · 53 1 Cor · 54 2 Cor · 55 Gal · 56 Eph · 57 Phil · 58 Col · 59 1 Thess · 60 2 Thess · 61 1 Tim · 62 2 Tim · 63 Titus · 64 Phlm · 65 Heb · 66 Jas · 67 1 Pet · 68 2 Pet · 69 1 John · 70 2 John · 71 3 John · 72 Jude · 73 Rev · 74 Add Esth · 75 3 Ezra (1 Esd) · 76 3 Macc · 77 4 Ezra · 78 4 Macc · 81 Ep Jer · 83 Pr Man · 104 Azariah · 106 Susanna (Th) · 108 Bel (Th) · 122 Ps 151.

Verse numbering follows the chosen reference Bible (the chapter/verse dropdowns change with it), so LXX Psalm numbers apply with `bible: 3`.

## Other pages (read with `get_page_text`)

- Bible text / synopsis: `/en/bible-parser`, `/en/bible-correspondence`
- Authors, works, editions: `/en/authors`, `/en/work-editions`, `/en/corpus`
- Co-occurrences: `/en/co-occurrences`

## Citing

BiblIndex asks users to credit it in publications ("BiblIndex, Sources Chrétiennes – CNRS, www.biblindex.org, accessed <date>"). Record the access date, the reference Bible and the filters with any saved results.
