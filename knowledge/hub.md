# Hub map — patents-hub
# Карта хаба — patents-hub

What the 25 text documents of the patents hub say as a whole, what that rests on, and how it meets ASRP research. The
claims live in `claims.yaml` (25 claims). Every number below is computed from the files of this corner (`documents/`,
`findings/`, `sources.yaml`, `claims.yaml`) on 2026-12-13; none is estimated. Claims were written by one run
(`agent:opus:run-patents-hub-claims`) and checked against their member findings, and where a claim says so against the
extracted text, by a second pass of the same run (`agent:opus:run-patents-hub-claims-check`). That check is **not**
independent: 24 claims passed and stay `stated`; 1 failed and is `open`, marked **[open]** below, with the narrower
wording that holds in its `verification.notes`.

**Read this first.** Every patent item in this hub is an **application** in the procedure of the Kazakh patent office
(Kazpatent), not a granted patent. No document of the hub shows a grant. Applicants are natural persons; they are not
named anywhere in this corner. "Proven" on a finding of an application text means only "the file says this"; it says
nothing about whether the described device works.

Что здесь: 25 текстовых документов хаба патентов — что они говорят вместе, на чём это держится и как связано с
исследованиями ASRP. Каждый патентный объект — **заявка** в процедуре Казпатента, а не выданный патент; заявители —
физические лица и в этом уголке не названы. `proven` у записи о тексте заявки значит только «файл это говорит».

## 1. The hub at a glance
## 1. Хаб в целом

| | |
|---|---|
| Documents with a record | 25, all `genre: reference`, `topic: patents` — 6 hub texts (passport, README, archived README, kazpatent README, cabinet snapshot, machine-readable export) and 19 application files of 5 applications |
| Application files | 2025/1095.1 (FBHFS, hyperbolic fields): abstract, claims, description, figure · 2025/1096.1 (GFS, forecasting): 4 files · 2025/1097.1 (biophotonic EEG device): 4 files · 2026/000010 (art-reaction system): abstract, claims, description (no figure file) · 2026/0347.1 (collective neuro-synchronisation): 4 files |
| Not extracted | `patents/atlant` (submodule: two binary STL 3D model files, no text) — `manifest.yaml` |
| Findings | 300 — core 130, raw 170 · proven 199, stated 96, open 5 · own-text 199, study-text 100, own-data 1 |
| Evidence levels | E0 225 · E1 75 · nothing higher |
| Core types | observation 38, definition 37, hypothesis 16, opinion 10, causal 8, method 7, review-statement 6, epistemic-stance 4, internal-inconsistency 3, mechanism 1 |
| Sources | 111 — attribution explicit 64, named 36, implicit 11 · resolution resolved 5, probable 57, unresolved 49 |
| Hub claims | 25 (24 stated · 1 open) · kinds: tension 5, gap 4, basis 3, premise 2, status, epistemic-stance, scope, structure, link, chain, chain-stronger-than-study, reconciliation, governance, practice, recurring-idea 1 each |

The texts of record for the application files are the plain-text extractions in `knowledge/texts/<slug>/content.txt`
(docx paragraphs in order; PDF text per page). In the 2026 copies a personal surname in one title and author names in
one bibliography are replaced by placeholders (`texts/README-b03.md`).

## 2. Themes and claims
## 2. Темы и утверждения

### 2.1 Status: what the hub shows solidly / Статус: что хаб показывает надёжно
- `c-five-applications-none-granted` — five applications, filed 7-12 November 2025; three in substantive ("full") examination, one at registration, one in formal examination; no grant stage anywhere. The best-sourced statement of the hub: an organisation-run export of the authenticated office cabinet (2026-07-14). Research hub agrees (`research-hub:c-ecosystem-patents-applications-not-granted`).
- `c-stage-dates-are-sync-dates` — both status records limit their own data: stage dates are the sync moment; only the filing date is authoritative.
- `c-status-words-differ-within-one-pull` — export says "full examination" / "awaiting a response", the snapshot "substantive examination" / "formal examination in progress"; stages agree, words differ.
- `c-filings-numbered-2026-filed-2025` — two 2026-series numbers carry November 2025 filing dates; the hub does not explain the numbering (one of them is the only PCT-type record).
- `c-personal-data-left-out-by-design` — the status files say applicant names, identity numbers, contacts, receipts and a priority-restoration letter were left out.

### 2.2 How the hub talks about its items / Как хаб говорит о своих объектах
- `c-hub-prose-says-patents` — READMEs and passport say "patents", "patent portfolio", "key patents of ASRP", a "Patent" column; the records show applications only.
- `c-renumbering-rests-on-title-match` — of an older seven-item table, 3 numbers match the cabinet, 2 are read as renumbered (art 2025/0592.1 + PCT 412362 → 2026/000010; drift KZ 413554 → 2026/0347.1) on title and file-name matching, 2 are not in this cabinet (Inspira-X, Body Food System).
- `c-one-filing-several-names` — 2026/000010 has two titles in one snapshot; 2026/0347.1 is "ПНИРдрифт", "МСМКНиОКП" and "system and method"; GFS is "Forecasting" here and "Foresight" in a US copyright record.
- `c-documentation-under-personal-account` — official correspondence and legal documents sit in seven repositories under one individual's personal account; the hub calls it a single point of failure and leaves the decision to the owner.
- `c-application-files-carry-no-identity` — none of the 19 application files prints a number, date, office or status; the tie to an application is the folder name plus the snapshot.

### 2.3 What the claims texts cover / Что охватывают формулы
- `c-claims-text-scope-per-application` — one claim paragraph per application; the elements of each are listed in the claim (five-module field system; dream/animal/biosignal/open-data forecasting system; eye-biophoton device with a 450-650 nm filter; art-evaluation system with EEG, GSR, heart-rate and polysomnography sensors and NFT transfer; collective neuro-synchronisation system with a GFS server subsystem, stimulation and an autonomous module).
- `c-claims-files-mix-claim-and-description` — every claims file continues with a "Техническое решение" section; no numbered dependent claims in the extracted texts.
- `c-hfs-claim-lists-five-description-seven` — the metrology module that "confirms" the field is in the description, not in the claim.
- `c-gfs-reappears-inside-0347` — 2026/0347.1 contains a "GFS" server subsystem: one application builds on another by name.

### 2.4 What the applications rest on / На чём держатся заявки
- `c-effects-stated-without-data` — technical results (cell effects, forecast accuracy, objective art value, collective coherence) are stated without data; the one experimental statement (EEG alpha, r 0.85-0.9 at 500 lux) has no protocol. Stating a result is normal drafting; it is not evidence.
- `c-hfs-field-defined-only-indirectly` — the hyperbolic field is "not any known energy", seen only indirectly at 10^-12 g and attosecond scales; no measurement reported.
- `c-hyperbolic-fields-thread` — hyperbolic fields carry 3 of 5 applications (subject of 1095.1, basis or hypothesis of the GFS prognostic module, a sensor kind in the 000010 abstract); 1097.1 and 0347.1 do not use them.
- `c-gfs-hypothesis-hardened-in-claim` — the GFS abstract and description say "hypothesis" and "assumption" (careful); the claim paragraph says "based on" and "theory" (firm).
- `c-gfs-reward-and-matching-described-not-shown` — the "Kapusta" reward and a named dream-marker algorithm are described with no procedure, parameter or test.
- `c-eeg-premise-and-its-literature` — the EEG device rests on eye biophoton emission following brain rhythms; two real papers are named for the spectral range; the nine references are not tied to statements.
- `c-k10-feasibility-from-fmri-studies` — 2026/000010 argues feasibility from two fMRI reconstruction studies while its claimed sensors are EEG, GSR, heart rate and polysomnography.
- `c-dream-sync-retold-in-two-applications` — group dream synchronisation enters GFS (coherence index) and 0347.1 (retells a 2024 ASRP paper as "demonstrating" coordination in sleep, with its own caveat). Enters as `explains`, never as support.
- `c-novelty-asserted-not-searched` — novelty is asserted with no search report; the prior-art sections are real reviews, and 2026/000010 names a concrete closest analogue (US 2023/0191073 A1).
- `c-feasibility-argued-from-parts` — **[open]** "no application describes a built prototype or a test" fails: the EEG claims file states an experiment (unshown). Holds narrower: feasibility is argued from available components; HFS names no measurement; the EEG experiment has no device build, protocol or data.
- `c-bibliographies-loosely-tied` — references not tied to sentences, lists longer than citations, DOIs missing from lists, a drafting note "(ваша публикация)" left in, years differing between files; many entries are still real, identifiable works.

## 3. What it rests on
## 3. На чём это держится

What the 300 findings rest on (evidence sources other than `self`, grouped by the source's `attribution`):

| Basis of the finding | Findings |
|---|---|
| the document's own words only (`self`) | 200 |
| explicit sources only (link, DOI, title printed) | 52 |
| named sources only (work or author named, no reference) | 29 |
| implicit sources only ("it is known", unnamed experiments) | 17 |
| mixed attributions | 2 |

Sources (`sources.yaml`, 111 records, 112 before merging one duplicate): kinds other 33, article 29, web 12,
unspecified 10, report 6, media-article 5, book 5, dataset 3, video 2, and 1 each of preprint, tradition, chapter,
patent-application, interview, asrp-study. Only 5 are `resolved`; 57 are `probable` (identified from the printed
reference, not opened); 49 `unresolved`. No source was opened in this run, so no source is appraised (checker warning
K15 is expected for a content hub).

**Two different kinds of documents.** The six hub texts rest on the office cabinet as harvested by the organisation's
tool (retold: `study-text`, E1) and on their own reasoning about repository governance (`own-text`). The nineteen
application files rest mostly on their own voice: definitions of the claimed system, stated technical results and
novelty statements (`own-text`, E0). Where they lean on others, it is on named or linked scientific literature in their
prior-art sections and bibliographies (ultra-weak photon emission, fMRI decoding, hyperscanning, sleep and creativity),
on named commercial platforms and components, and in one place on an ASRP paper (the 2024 dream-synchronisation study,
`asrp_ref: banchenko-dream-research`).

**What everything hangs on.** For status: one pull of the office cabinet on 2026-07-14, through one organisation tool,
in two renderings that agree on stages. For content: the applicants' own description of their inventions. No document
of the hub reports a measurement of a claimed effect.

## 4. Bridges to research
## 4. Мосты к исследованиям

78 `links_research` from the 25 documents: same_topic 43 · qualifies 20 · supports 10 · hypothesis_source 4 · explains 1;
strength thematic 68 · direct 10. Most-linked targets: `research-hub:c-ecosystem-patents-applications-not-granted` 16,
`research-hub:c-patent-application-is-not-validation` 12, `research-hub:c-biosensor-input-to-gfs-not-implemented` 5,
`research-hub:c-hfield-shifts-kinetics-across-substrates` 4, and 3 each for `global-forecasting-system:p-mechanisms-speculative`,
`research-hub:c-dreams-forecast-events-unproven`, `research-hub:c-kapusta-rating-substrate-not-implemented`,
`research-hub:c-gfs-patent-applicants-individuals-not-llp`, `axionetic-art:t-main`, `hyperbolic-emitter-programs:p-emitter-intent`,
`research-hub:c-patent-exam-stage-substantive-examination`, `inspira-x:f-p2-product-patent-complementary-application`.
In `claims.yaml`, 7 claims carry 13 research member slots (research-hub, inspira-x, hyperbolic-emitter-programs, asrp-drift,
gms); they resolve only with `check_knowledge.py --corners` (warnings K14/K19 here).

Where the hub helps research: the cabinet records confirm `research-hub:c-patent-exam-stage-substantive-examination` for
2025/1095.1 and give the same stage for 1096.1 and 1097.1. Where it corrects research: the drift study still records
KZ 413554 and the art filing appears elsewhere under other numbers, while this hub reads both as renumbered
(`c-renumbering-rests-on-title-match`) — a reading by title, not an office record.

## 5. Tensions
## 5. Напряжения

- Wording vs records: "patents" in the prose, applications in the records (`c-hub-prose-says-patents`).
- Within GFS: hypothesis in the abstract and description, "based on … theory" in the claim (`c-gfs-hypothesis-hardened-in-claim`).
- Within FBHFS: five modules claimed, seven described; the module said to confirm the field is not claimed (`c-hfs-claim-lists-five-description-seven`).
- Within one pull: two status wordings (`c-status-words-differ-within-one-pull`); within one filing: several names (`c-one-filing-several-names`).
- Cited fMRI evidence vs claimed EEG sensors in 2026/000010 (`c-k10-feasibility-from-fmri-studies`).

## 6. Gaps
## 6. Пробелы

- No grant, and no office correspondence, in the hub; real stage dates are outside it (`c-stage-dates-are-sync-dates`).
- The renumberings and the two items absent from the cabinet are not settled by an office document; the snapshot's own
  record of the absent items is `open` (it drops the reading "not yet in this cabinet").
- No measurement of any claimed effect; the one experimental statement is unshown (`c-effects-stated-without-data`).
- `patents/atlant` has no text; the hub README calls it "about 28 MB" while the checked-out files are two STL models of
  about 28 MB and 41 MB; what the Atlant items are (number, office, status) is not stated anywhere in the hub.
- Figures: the PDF text layers carry captions only; the diagrams were not read visually.
- The 2026/000010 description lists three figures; no figure file stands in its folder.

## 7. Not expressible
## 7. Не выражается в формате

The `claims.schema.json` registry entry allows only `id, claim_en/ru, members, notes_en/ru, verification, as_of, origin,
same_as`. Per-claim `kind`, `strength`, `basis`, `counter`, `record_status` and `evidence_level` are written as a fixed-order
line in `notes_en/ru`. The member `relation` list has no `same_topic`; thematic research members use `same`, `supports` or
`qualifies` with a note. A claim's check by the same run as its writer cannot be marked as such except in the
`verified_by` id and the header of `claims.yaml`. No run record was added for the claims pass (it would change the
manifest's run count); provenance is the `origin`. The standard was not extended.

## 8. For the owner
## 8. Для владельца

These are notes, not memory facts (patents, legal, people):
- Every item is an application. Any outside wording "ASRP patent(s)" or "the company's patent" is not supported by this hub.
- The two renumberings (art, drift) and the two items absent from this cabinet (Inspira-X 2025/0914.1 with "No. 399693",
  Body Food System) need an office document or a check of the other account before research corners change numbers.
- The application documentation (correspondence, legal documents) sits under one individual's personal account: transfer
  or mirroring is the owner's decision, as the hub itself says.
- The 2026/000010 title carries a personal surname (replaced in this corner's copies); `sources.yaml` keeps the research
  corner slug `banchenko-dream-research` as `asrp_ref` (a corpus id, not a statement about applicants).
- Research-hub claim `c-gfs-patent-applicants-individuals-not-llp` is linked 3 times; who holds which application is a
  legal question for the owner, not for this corner.
