# Sprint 08 — Code Review: browser boundaries and export safety

Changes:
- The generic same-page adapter now invokes a site-safety checkpoint
  immediately around document opening, role switching, each person click,
  mobile field reads, and return-to-list interactions.
- GuardedEdgeAdapter maps these checkpoints to its HTTPS origin and
  challenge checks. Challenge interruptions fail closed.
- Excel audit fields are explicitly stored as string cells, even when
  their content begins with `=`, preventing accidental formula execution.
  This applies to document IDs, person keys, roles, and raw numbers.
- CRM export still uses only normalized Iranian mobiles and the audit
  and CRM exports now exclude occurrences whose document status is not DONE.
- Negative tests cover Excel injection and incomplete-document filtering.

Still outstanding before office acceptance:
- Real DOM/selector mapping and role/person state confirmation.
- Distinguish stale mobile field from a newly selected person: exact binding
  between selected person and displayed number must be verified onsite.
- Resume start-page positioning after a process restart for large datasets.
- More realistic interruption, page transition, and 60,000-document volume tests.
- Final review of local data security, backups, deletion and permissible CRM use.

No real-system access, credentials, personal information, PR merge,
or Production deployment occurs in this sprint.
