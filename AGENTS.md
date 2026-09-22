## Imported Claude Cowork project instructions

## Dead Sea Scrolls (DJD) Transcription Sigla Conventions

When transcribing, parsing, or encoding Dead Sea Scrolls texts (following DJD conventions such as DJD I, pp. 46–48 and DJD 31, p. xviii):

| Siglum / Character | French (DJD) | Meaning | TEI / EpiDoc Encoding |
| :--- | :--- | :--- | :--- |
| **Circle above (`א֯` / U+05AF / `°`)** | *Lecture très vraisemblable* | **Very probable reading** | `<unclear cert="high">א</unclear>` |
| **Dot above (`א̇` / U+0307 / `•`)** | *Lecture incertaine* | **Uncertain reading** | `<unclear cert="low">א</unclear>` (or `<unclear>א</unclear>`) |
| **Dotted circle / dot (`◌` / U+25CC / `·` / `ooo`)** | *Traces de lettres* | **Traces of letters** (unidentifiable ink remnants) | `<gap reason="illegible" quantity="1" unit="character"/>` or `<unclear>◌</unclear>` |
| **Square brackets (`[ ]`)** | *Lacune* | **Lacuna** (lost on parchment) | `<supplied reason="lost">...</supplied>` (or `<gap reason="lost"/>`) |
| **Curly braces (`{ }` / `{{ }}`)** | *Lettre superflue* | **Superfluous letter** (scribal erasure/deletion) | `<del>...</del>` |
| **Angle brackets / carets (`< >` / `^ ^`)** | *Correction du scribe* | **Scribal correction / supralinear addition** | `<add place="above">...</add>` |
| **Double white brackets (`〚 〛`)** | *Vacat* | **Scribal blank space** | `<space type="vacat"/>` |
| **Parentheses `( )` in translation** | *Mots ajoutés* | Words added for clarity | |
| **Parentheses `(...)` in transcription** | *Lettres manquantes* | Estimated number of missing letters | |

## Work Ledger (`LEDGER.md`) & Governance (TRACER Protocol)

- This repository maintains a living **[`LEDGER.md`](file:///home/kmpenner/projects/Research/SSHRC/IDG/LEDGER.md)** defining source authority, settled baselines, active constraints, and open rulings.
- **Read First**: Always read `LEDGER.md` before drafting conference text, running scripts, or modifying data.
- **Respect Settled Baselines**: Ground truth decisions, allograph foldings, and evaluation frameworks recorded in `## 2. Settled Decisions` must not be reopened without explicit user instruction.
- **Open Questions**: Do not unilaterally resolve items marked `[OPEN - BLOCKED ON USER RULING]`.
- **Numbers of Record**: All citations, metrics, and tables must be cross-verified against `resac2026/PROVENANCE.md`.
- **Session Commits**: Record verified research decisions, score updates, or milestone changes into `LEDGER.md` when committing.
