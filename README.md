# 491 — One-time notary contact migration

Local-only Windows automation for a one-time migration of historical document contact numbers into an existing CRM. **Not a new CRM.**

## Status
Development in progress. No live system access, scraping, or real personal data is included. The real system's DOM/selectors are unverified; any adapter must fail closed until configured and tested in the notary office.

## Rules
- Only process documents and contact data within documented authorization and applicable purpose/consent requirements.
- Never bypass CAPTCHA, MFA, access controls, or service rate limits.
- Never commit client data, session cookies, passwords, browser profiles, SQLite databases or exported spreadsheets.
- Keep all real data on the office computer with restricted access.
- Preserve full source lineage per document/person, distinguish missing from invalid numbers, and allow pause/resume and audit.
- Work sequence: Business → Technical → Backlog → Sprint → Code → Review → Stage → QA → Approval → Production → Monitoring → Improvement.

## Proposed stack
Python 3.12, Playwright with Microsoft Edge, SQLite, openpyxl, pytest. Real browser selectors and pagination are **not** known yet; no live execution is claimed.
