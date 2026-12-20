# Sprint 10 — Synthetic 60,000-document reliability gate

## Scope

- Replaced repeated full pending-list scans during extraction with indexed
  per-document `Store.is_done(document_id)` lookups; avoids quadratic work.
- Converted audit and CRM Excel exports to OpenPyXL write-only streaming.
  Rows are read directly from SQLite. Deduplication now uses SQL DISTINCT,
  without loading all party rows into application memory.
- Retained literal-text Excel cell handling and DONE-only export controls.
- Added deterministic synthetic scale test: 60,000 documents, 120,000
  party occurrences, 1,000 unique mobile strings, local SQLite reopening
  and verification of both exported XLSX files.
- Added an indexed lookup query-plan test. CI runs no live site requests.

## Limitations and gates

This is a storage/export scale test, not a 60,000-document Edge navigation
test. It does **not** establish elapsed time for the office's browser,
government system, connection, throttling or session lifetime; no promises
on total real-world extraction time can be made from these results.

Onsite acceptance is still required for actual DOM, person ownership, pagination,
change-safe restart, rate limits and permission/consent. Do not upload contact
data, SQLite databases or exported XLSX to this public repository.
