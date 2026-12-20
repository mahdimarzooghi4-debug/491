# Sprint 07 — Guarded manual-login Edge operation

## Implemented

- Strict local JSON contract (HTTPS origin, all browser selectors, explicit page
  marker, next-page selector, challenge detection, positive page limit and
  minimum one-second delay).
- Manual operator login in an isolated Edge session; no passwords, profile
  persistence, session collection, or CAPTCHA/MFA automation.
- Explicit authorization confirmation flag; the operator manually opens the
  historical document list before extraction starts.
- Bounded per-page traversal using the existing SQLite checkpoint; all people
  of both roles are required before document DONE.
- STOP_MIGRATION sentinel checked between documents and pages, never marking
  the unfinished document done; errors stored by exception type only to avoid
  leaking personal data in the SQLite error field.
- Origin guard and challenge check (fail-closed), invalid configuration tests,
  stop/resume tests.

## How to configure for office acceptance (NOT validated yet)

Do **not** use config.example.json verbatim; it deliberately includes an
unsupported comment key and fictional selectors and will fail validation.
Create `config.local.json` privately with **only** the exact keys
`allowed_origin`, `selectors`, `page_marker`, `next_page`,
`challenge`, `loading_indicator`, `max_pages`, `delay_seconds`. Under `selectors`, provide
the twelve required fields in `src/notary_migration/adapter.py`. Source URLs,
CSS/attribute selectors, pagination behavior and challenges must be observed
under the notary's explicit authorization and checked against the live DOM.
The template origin example.test must not be used.

Run the unsigned Windows executable in a PowerShell terminal with:

```powershell
.\dist\notary-migration-491.exe run --config .\config.local.json --db .\migration.sqlite3 --stop-file .\STOP_MIGRATION --confirm-authorized
```

Sign in manually in the launched Edge instance and navigate to the correct
historical document list. Return to the terminal, then press Enter. To stop
safely between documents, create the specified stop file (e.g. `New-Item
STOP_MIGRATION -ItemType File`); check status before removing it. Inactive or
invalid sessions and access challenges require human intervention. Do not
retry aggressively or bypass browser protections.

## Important limits

This repository has **no verified live DOM mapping**. A complete reliable
site-specific extractor cannot be certified without an authorized onsite
compatibility check. Tests with fabricated HTML do not constitute that
check. Do not claim successful live extraction, completion, operational
readiness or CRM consent/marketing eligibility.

The first live acceptance must check authorization, selectors, every party,
missing and invalid mobiles, page transition, safe stop/restart, volume,
rate-limits, exception handling and Excel validity before processing the
full historical range. No automatic server-side changes or source document edits.
