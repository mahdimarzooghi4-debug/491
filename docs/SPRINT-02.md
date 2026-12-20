# Sprint 02 — Browser navigation foundation

Implemented a configurable Playwright same-page adapter, explicit per-person navigation for «معامل» and «متعامل», and a resumable runner. Missing/ambiguous document IDs, role groups, person identities, and mobile fields fail closed. No pagination or real selector mapping is claimed: the actual site DOM was not available. The runner is deliberately not exposed as a live CLI command until the adapter has been validated against authorized office screenshots/DOM and navigation. Synthetic runner tests are provided; live browser integration tests remain pending.

Security: never automate CAPTCHA or login challenges; no credentials or real data in source control. The current adapter is a development foundation, **not approved for live execution**.
