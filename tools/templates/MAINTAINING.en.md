Mission **work**: change the registry. One source of truth, generated pages, checks before every commit.

## Steps

1. Work on a branch; never commit to `main` directly.
2. Change [`metadata.yaml`](../../metadata.yaml) only. Every new fact gets a `# source:` comment (a dated office
   document, the cabinet record date, a plain fact id, or a public registry line).
3. Regenerate, in this order:
   ```
   python3 tools/build_visuals.py
   python3 tools/build_pages.py
   python3 tools/build_knowledge.py
   ```
4. Check; all must pass:
   ```
   python3 tools/build_visuals.py --check
   python3 tools/build_pages.py --check
   python3 tools/build_knowledge.py --check
   python3 tools/check_links.py
   ```
5. Commit in small logical commits (Conventional Commits).

## Rules

- **Public fields only:** number, title, filing date, stage with its date and source, office, a link to an
  **official** public record. Application texts, claims, abstracts, descriptions, figures and correspondence never
  enter this repository; they live in the closed module.
- **No personal data:** no identity numbers, addresses, phones, payments, receipts, barcodes or personal e-mails; no
  inventor or applicant names.
- **Application ≠ patent;** no grant is documented. Never write "patented" or "proven"; no medical promises.
- **Applicants are individuals:** never state that an application belongs to the company; say "no assignment to the
  company is documented (as of <date>)".
- `official_url: null` until an official record is linked by hand; the card then says that no record is linked yet and
  that the registers were not searched automatically.
- When the stage changes, update `stage_*`, `stage_as_of`, `stage_source` and `not_confirmed_after_*` together.
- Number history is shown as the office documents give it.
- The theme in `tools/theme/` is vendored from ASRP_Research_Hub; do not edit it here.
