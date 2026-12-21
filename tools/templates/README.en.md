**English | [Русский](README.ru.md)**

# ASRP Patents Hub

{{GEN}}

**ASRP Patents Hub is the registry of patent applications filed by ASRP researchers as individuals with the Kazakhstan patent office (Kazpatent), one of them a PCT application filed through it.** It lists {{NAPP}} applications in {{NFAM}} families and {{NCP}} related US copyright registrations, with one card per application. No assignment of the applications to the company is documented (as of 2026-06-06), and this hub holds no application texts.

{{HERO}}

<!-- asrp.memory:passport -->
{{PASSPORT}}

## Read this first

{{FRAMING}}

**Application ≠ patent.** Nothing here may be described as "patented" or "proven".

## Start here

<!-- the &nbsp; header keeps the icon column 44 px wide on phones: GitHub gives <img> max-width:100%, so an empty header lets the column collapse -->

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Section |
|:-:|---|
| <img src="docs/assets/visuals/icons/filing.svg" width="44" height="44" alt=""> | **[Patent applications](docs/applications/README.md)**<br>One card per application: number, title, filing date, office, dated stage, number history, official record |
| <img src="docs/assets/visuals/icons/copyright.svg" width="44" height="44" alt=""> | **[US copyright registrations](docs/copyrights/README.md)**<br>Related registrations of works (not patents), linked to the official register |
| <img src="docs/assets/visuals/icons/knowledge.svg" width="44" height="44" alt=""> | **[Knowledge corner](docs/knowledge/README.md)**<br>Claims about the public registry facts, with evidence levels E0–E1 |
| <img src="docs/assets/visuals/icons/structure.svg" width="44" height="44" alt=""> | **[Site map](docs/README.md)**<br>Every page of the hub; machine-readable registry |
| <img src="docs/assets/visuals/icons/overview.svg" width="44" height="44" alt=""> | **[For agents and maintainers](docs/agents/READING.md)**<br>How to read the registry and how to change it; agents start at <code>AGENTS.md</code> |

{{COUNTS}}

## Applications

<a id="applications"></a>

{{MAP}}

{{TABLE}}

Every stage is given with the date of its source and is **not confirmed after that date**. Details, number history and links to ASRP studies are on each card.

## Status

<a id="status"></a>

{{CHECKS}}

{{STATUS}}

## Timeline

<a id="timeline"></a>

Dates of filing, formal examination, withdrawal, office reply deadline and last stage source for each filing, from office documents and the Kazpatent cabinet. Nothing after a filing's last dated source is confirmed; nothing is projected.

{{TIMELINE}}

## How it connects

<a id="how-it-connects"></a>

{{LINKMAP}}

{{LINKTABLE}}

Every link is navigation, not evidence: a linked study does not validate an application, and a copyright registration covers a work, not an invention. Study titles and statuses are as ASRP_Research_Hub shows them on the date in the table header and are not confirmed after that date; a private study (its repository is not yet published) is named after its public ASRP_Research_Hub page and marked "private".

## What this repository is

{{DESCRIPTION}}

```text
ASRP_Patents_Hub/
├── README.md     this page (+ README.ru.md), from tools/templates/
├── metadata.yaml source of truth: applications, copyrights
├── docs/         generated pages: applications, copyrights, …
├── knowledge/    knowledge corner 1.2: public registry facts
├── private/      closed module, access restricted
└── tools/        generators: build_*.py, check_links.py
```

Every page under `docs/`, both READMEs, `llms.txt` and `knowledge/` are generated from `metadata.yaml`; never edit them by hand. Application texts, claims, abstracts, descriptions, figures and office correspondence are not in this repository.{{SOURCE_NOTE}}

`private/`: the public repository holds only a pointer (git submodule) to a closed module; its contents are not part of the public registry.

## ASRP ecosystem

Machine-readable links to the ASRP ecosystem: [`.asrp/project.yaml`](.asrp/project.yaml). Public ASRP repositories:

{{ECOSYSTEM}}

## License

Text: CC BY 4.0 ([`LICENSE`](LICENSE)) · code in `tools/`: MIT ([`LICENSE-CODE`](LICENSE-CODE)) · application texts and third-party material are not covered: [`NOTICE`](NOTICE). How to cite: [`CITATION.cff`](CITATION.cff). Changes: [`CHANGELOG.md`](CHANGELOG.md).

## Contact information

<a id="contact-information"></a>

| Field | Value |
|---|---|
| **Organization** | Advanced Scientific Research Projects LLC (ASRP LLC), Florida, USA |
| **In Kazakhstan** | ТОО «Перспективные Научно-Исследовательские Разработки» (ТОО ПНИР) (contact only; not an applicant) |
| **Website** | [asrp.tech](https://asrp.tech) |
| **E-mail** | info@asrp.tech |

## Disclaimer

<a id="disclaimer"></a>

This repository is a **registry of patent applications**, not a patent register and not legal advice: it lists filings and their documented stages and does not assess them. **An application is not a patent**; no grant is documented for any filing listed here. None of the described systems is a certified or registered medical device, and **nothing here is medical advice**. The applications were filed by ASRP researchers as individuals; **no assignment to the company is documented** (as of 2026-06-06). Every stage is given as of the date of its source and is not confirmed after that date. {{CHECK_LINE}}. {{KZ_LINE}}.

---

**Support:** if this work is valuable to you — [asrp.tech/en/patrons](https://asrp.tech/en/patrons)
