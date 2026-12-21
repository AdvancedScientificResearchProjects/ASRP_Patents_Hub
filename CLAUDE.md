# CLAUDE.md — ASRP_Patents_Hub

Thin, runtime-specific bootstrap file. It contains no rules of its own — all of them live once, in
the runtime-neutral file:

- **Entry point**: [`AGENTS.md`](AGENTS.md) — what the repository is and the two missions, each with
  its own page: **read** ([`docs/agents/READING.md`](docs/agents/READING.md)) and **work**
  ([`docs/agents/MAINTAINING.md`](docs/agents/MAINTAINING.md)).
- **What goes where** (public tree, `private/`, nowhere): [`docs/agents/PUBLISHING.md`](docs/agents/PUBLISHING.md) — read before adding or moving anything.
- **Machine-readable project identity and ASRP ecosystem links**: [`.asrp/project.yaml`](.asrp/project.yaml).
- **Machine-readable registry**: [`metadata.yaml`](metadata.yaml).

If a future rule genuinely only makes sense for Claude Code, add it here narrowly — never duplicate
a rule that already exists in `AGENTS.md` or `docs/agents/`.
