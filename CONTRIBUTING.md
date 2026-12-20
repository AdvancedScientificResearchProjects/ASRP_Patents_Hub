**English | [Русский](CONTRIBUTING.ru.md)**

[ASRP Patents Hub](README.md) › **Contributing**

# Contributing

The hub is a registry, so every change preserves provenance and never silently alters the meaning
of a source.

1. Work on a separate branch and open a pull request into `main`.
2. Change [`metadata.yaml`](metadata.yaml) only, then regenerate and check as described in
   [`docs/agents/MAINTAINING.md`](docs/agents/MAINTAINING.md). Every new fact carries a `# source:` comment.
3. An application is never called a patent; every stage carries the date of its source; applicants are individuals.
4. Never add application texts, personal data or inventor names; never link personal GitHub accounts.
5. Commit messages follow Conventional Commits (`feat(registry): …`, `fix(pages): …`).
6. By contributing you agree that your contribution is licensed as the rest of the repository
   (CC BY 4.0 for text, MIT for code in `tools/`; see [`LICENSE`](LICENSE)).
