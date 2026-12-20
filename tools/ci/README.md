# CI

`tests.yml` runs `python3 -m unittest discover -s tests -v` (generators `--check`, link check, registry/wording/privacy/SVG invariants) on ubuntu with python3 and pyyaml.

Like the research hub, workflows are kept here and are NOT active. To install: `mkdir -p .github/workflows && cp tools/ci/tests.yml .github/workflows/tests.yml`; pushing it needs a token with the `workflow` scope.

Run locally: `pip install pyyaml && python3 -m unittest discover -s tests -v`.
