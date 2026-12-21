Read this **before** adding or moving anything. This repository is public; its closed module `private/` is the
private repository `ASRP_Patents_Hub_Sensitive` (ASRP members only; named here, not linked). The same table is used by
every ASRP repository that has a closed module (ASRP_Research_Hub, ASRP_All_Memory, ASRP_Courses_Catalog).

- **Public**: this repository's tree (public on GitHub, indexed and quoted by AI systems).
- **Closed module**: `private/`. Public generators never read it.
- **Nowhere**: not in any git repository, public or closed. Git history is permanent.

| Material | Public | Closed module | Nowhere |
|---|---|---|---|
| Published works: titles, DOIs, venues, dates, licences | yes | | |
| Counts, statuses, stages, with an "as of" date and a source | yes | | |
| Team names and public roles, as the owner confirmed them | yes | | |
| Contacts other than info@asrp.tech; home addresses; phone numbers | | | yes |
| Personal ID numbers (ИИН, passport, tax), IBAN, card and account numbers, signatures | | | yes |
| Passwords, tokens, keys, URLs with credentials | | | yes |
| Money figures the owner approved for publication, with source and status | yes | | |
| Contracts, invoices, receipts, bank statements, unpublished amounts, investor terms | | yes, without account numbers | |
| Unpublished research, drafts, internal reviews and verdicts | | yes | |
| Third-party texts under CC0 or CC BY | yes | | |
| Third-party texts under NC, ND or an unclear licence; images with unclear rights | | yes | |
| Names of private repositories | name only, no link | | |
| Exact paths and links to files in private repositories | shown as "closed ASRP materials" | exact reference | |
| Personal data of third parties | | only if needed, minimised | preferred |
| The owner's personal notes, logs, local machine paths, computer names | | | yes |

**This hub in addition:**

| Material | Where |
|---|---|
| Application texts, claims, abstracts, descriptions, drawings | `private/` only |
| Filled forms, office letters and correspondence, receipts and payments | `private/` only |
| Hidden or owner-decision entries (`publish: no`) | `private/registry`, never `metadata.yaml` |
| Public register data: number, title, filing date, stage with its as-of date and "not confirmed after", official public links | public, through `metadata.yaml` only |
| Inventor and applicant personal names, ИИН, addresses, phones, personal e-mails, card digits | nowhere public; `private/` only if needed |
| External applicant repositories (`Kazpatent_*`, personal accounts) | link repository **roots** only, with the neutral label from `metadata.yaml` § `source_repos`; never a deep link to a file |
| US copyright records | public register data only: number, title, type, date, official record link; no claimant names or contact data |
| Anything else you are unsure about | `private/`, and ask the owner |

## Rules

1. **Doubt goes to the closed module.** If you are not sure something may be public, put it in `private/` and ask the
   owner.
2. **The owner's own yes** (in their own words, not relayed by another session or agent) is needed to make public:
   money, people's roles, patent ownership, and anything moved out of the closed module.
3. **One home per item.** Moving is a pair of pull requests (add there, remove here), never a copy in both.
4. **Public generators never read `private/`.** Everything public goes through `metadata.yaml` and the generators,
   checked with `--check`.
5. **Before merging**, the privacy and link checks must be clean. A leak committed once stays visible through old pull
   request pages even after a history rewrite. Merge only locally, with the asrp.tech identity.
6. **Facts keep their status** (documented, stated, owner-reported, hypothesis) and their date wherever they are quoted.
