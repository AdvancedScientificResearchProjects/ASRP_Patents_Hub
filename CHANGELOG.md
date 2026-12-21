**English | [Русский](CHANGELOG.ru.md)**

[ASRP Patents Hub](README.md) › **Changelog**

# Changelog

All notable changes to this repository. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed
- Repository renamed to `ASRP_Patents_Hub` (formerly asrp.patents-hub, 2026-12-21): URLs, passport id, JSON-LD
  `@id`s, CITATION.cff, `.asrp/project.yaml`, llms.txt, LICENSE/NOTICE and agent guides use the new name.
- Body Food System shown as what it is: US copyright record TXu002116250 of a text work (re-checked in the official
  register 2026-12-21), not a patent application; no patent application is documented. Its external repository is
  linked by root url through `source_repos`, with that caveat. llms.txt lists the copyright records.
- KZ 2025/0592.1 and PCT/KZ2026/000010 worded strictly as the documents show them: two separate filings, each with
  its own number and filing date; titles compared factually. The open-question line about an internal record was
  removed from both cards and from the knowledge corner.

### Added
- `private/`: closed module (private submodule `ASRP_Patents_Hub_Sensitive`, relative url, `update = none`), access
  restricted. Generators, link check and tests ignore it.

## [2026-12-19]

### Changed
- Rebuilt as a registry hub on the ASRP_Research_Hub pattern: `metadata.yaml` (schema `asrp.patents_hub/1`) is the
  source of every page; README pair, application cards, copyright page, site map and agent guides are generated.
- Wording: applications, not patents; every stage with its source date; applications filed by ASRP researchers as
  individuals, no assignment to the company documented (as of 2026-06-06).

### Removed
- Application documents, the cabinet data export and snapshot, the archive and a module link: closed material,
  kept outside this repository.

### Added
- One card per public application with number history and an honest official-record line.
- Public knowledge corner (ASRP knowledge standard 1.2): public registry facts only, evidence level at most E1.
- `docs/data/registry.jsonld`, `llms.txt`, `CITATION.cff`, licences (CC BY 4.0 text, MIT code, `NOTICE`),
  `AGENTS.md`, `.asrp/project.yaml`, generators with `--check` and a link checker.
