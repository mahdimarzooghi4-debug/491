# Sprint 09 — Person attribution and restart consistency

Changes:
- The generic adapter now requires an explicit selected-person marker and
  an owner identity attribute on each mobile field. Both must match the
  person key clicked, otherwise the entire document fails closed and cannot
  be marked DONE.
- This is a conservative adapter contract: **the real system might not
  provide those identifiers**. The contract must be mapped to actual
  authorised DOM evidence onsite, not guessed from a video or URL.
- Page identities are persisted in SQLite table `page_snapshots`, indexed
  by traversal sequence. A resumed run starts at the *same first page*;
  each previous page fingerprint must match before any work proceeds.
  Page order changes cause an explicit stop before extracting or overwriting
  document data.
- Browser simulation covers ownership mismatches, stale selection and
  successful party extraction; pagination tests cover wrong starting page
  and changed page fingerprints.

Operational limitations:
- Resume currently replays page navigation from the original first page,
  validating fingerprints and skipping DONE documents. It is safe but not
  an optimized fast-forward to an arbitrary page. A backend pagination
  bookmark requires real site evidence.
- A selected-person marker/owner field validates DOM-level attribution,
  not government record integrity. Async loading and stale field behaviour
  still require onsite QA.
- Never store client data in this public GitHub repository. No production
  extraction, PR merge, or office-side test was performed.
