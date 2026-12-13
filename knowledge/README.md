# Knowledge corner — patents-hub

Machine-readable knowledge of this repository under the ASRP knowledge standard 1.2 (content hub; `rules/knowledge-standard.md` §13 in asrp.memory). It covers the hub's own texts (passport, README, archived README, kazpatent README, the 2026-07-14 cabinet status snapshot and its machine-readable export) and the text files of five Kazpatent **applications** under `patents/kazpatent/documents/` (abstracts, claims, descriptions, figures). The documents stay the canon; this folder records what each says about number, office, date and status, what its claims text covers, what it rests on and how it links to other documents and to ASRP research.

Every patent item here is an application, not a granted patent; no document of the hub shows a grant. Applicants are natural persons and are not named in this corner.

## Contents

| | |
|---|---|
| Document records (`documents/`) | 25 |
| Findings (`findings/`) | 300 — core 130, raw 170 |
| Record status | proven 199 · stated 96 · open 5 |
| Basis | own-text 199 · study-text 100 · own-data 1 |
| Sources (`sources.yaml`) | 111 (from 112 before merging duplicates) — resolved 5 · probable 57 · unresolved 49 |
| Runs (`runs/`) | extract 3 · semantic 3 |
| Hub claims (`claims.yaml`) | 25 — stated 24 · open 1; map in `hub.md` |
| Texts of record (`texts/`) | plain-text extractions of the 19 application files (`texts/README.md`, `texts/README-b03.md`) |

`manifest.yaml` holds the counts, the map of merged source ids (`source_aliases`) and what was not extracted (`patents/atlant`: two binary 3D model files, no text).
Check: `python3 tools/check_knowledge.py <this repo>` from asrp.memory (0 errors at assembly).

## How it was made

1. **Writers** (agents, three batches: hub texts; applications 2025/1095.1, 1096.1, 1097.1; applications 2026/000010, 2026/0347.1) read each text and recorded findings with verbatim quotes and line locators, the sources each finding rests on, and one document record (thesis, source base, links). Application files were first extracted to plain text (`texts/`), so locators point to those lines.
2. **Independent verifiers** (another agent run, never the writer) checked every finding against its quote with a default-reject rule. Failed findings became `open` and `raw`; the strongest passed findings of a document were promoted to `core`.
3. **Assembly** (deterministic script `run/assemble.py`, here a hub copy `run/c2/asrp.patents-hub/assemble.py` with one change: the not-extracted list is kept by hand, because the documents mix repository files and text folders): merged parts and one duplicate source, applied mechanical fixes (closed lists, evidence-level caps, `proven`→`stated` for retellings), wrote runs and the manifest. The first verifier run id was renamed (`run-patents-hub-b01-verify` → `run-patents-hub-v01-check`) because it contained the writer's run id, which the checker reads as writer = verifier; the run itself was separate.
4. **Privacy sweep**: no e-mail, phone, identity number, price or contract term in the corner; one research link id carrying a private surname was retargeted to the equivalent claim without it; surnames in the text copies are placeholders.
5. **Hub claims** (`claims.yaml`, `hub.md`): cross-document statements with their member findings, checked against the members by a second pass of the same run (not independent); the one that failed is `open`.

## What `proven` means here

Two axes. `record_status` says whether the **record** is right; `evidence_level` (E0–E4) says how strong the **claim** is. For `basis: own-text` (the document speaking in its own voice) `proven` means only: the document really says this, as confirmed by a verifier who is not the writer. For an application text that is a statement about the drafting, not about the invention: a stated technical result stays E0. A retelling (`study-text`, e.g. the hub's reading of the office cabinet) is never `proven`.

## Known limits

- Status rests on one pull of the office cabinet (2026-07-14); stage dates are sync dates; official correspondence is not in the hub.
- No source was opened or appraised (checker warning K15); `links_research` and research members of claims resolve only with `check_knowledge.py --corners` (warnings K14, K19).
- Figure PDFs were read by their text layer only (captions); diagrams were not read visually.
- `stated` means the record is checked but rests on a retelling; `open` means the verifier rejected the record — it stays raw and no document rests on it.
