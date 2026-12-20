# Sprint 11 — Configurable combined-grid mode (synthetic only)

Observed in user-provided screenshots: search results use a paginated
table and each document's persons appear in a **single mixed-role grid**.
The lower person-detail pane shows the selected person's phone field.

Implemented:
- Config field `adapter_mode` selects `combined_grid` or
  `separate_roles` (legacy default).
- Strict mode-specific selector validation; the example config is intentionally
  fictional and deliberately invalid until the comment key is removed.
- The guarded combined-grid adapter shares HTTPS origin, loading overlay,
  access-challenge, paging, fingerprint, and stop/resume controls with
  the separate-role adapter.
- Each candidate mobile input needs a matching explicit selected identity
  and `mobile_owner_attribute`. A missing or mismatched owner fails closed.
- Synthetic tests cover mode selection and misattributed mobile values.

IMPORTANT: The screenshots cannot establish whether the actual system has
a reliable person-key binding on the phone element. The strict owner check
**must not be weakened** to infer ownership from a reused input or unchanged
value. If the DOM lacks direct binding, design a separately reviewed
change/refresh proof from authorized onsite inspection before enabling use.

Remaining gates: complete CI & Windows packaging, authorized DOM reconciliation,
accurate frame scoping and pagination, stale/async field checks, credentials
and permission governance, practical load assessment. No genuine records,
identifiers, phone numbers, or office screenshots are stored in public git.
No live extraction or merge occurred.
