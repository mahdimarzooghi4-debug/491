# Windows build and offline acceptance

## Scope and safeguards

This build exposes **status**, **export**, and **simulate** commands. No command
connects to the government system or attempts automated login. The packaged demo
opens a blank browser page and inserts local fictional HTML. It never uses an
authenticated Edge profile or source data. The live adapter is not yet wired to
the CLI because actual site selectors and pagination are unverified.

Only run on an authorized office computer. Keep real SQLite data and exports
on a locally access-controlled drive. Do not copy real data to GitHub or public
cloud storage. Browser challenges, CAPTCHA, MFA, service limits, and consent
boundaries must be respected; never circumvent them. Contact numbers recovered
from notarial documents are not by themselves marketing opt-ins.

## Build from source on Windows

Install Python 3.12 and Microsoft Edge, then run in PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/build_windows.ps1
```

The unsigned file is `dist/notary-migration-491.exe`. The Edge installation
remains external; the EXE embeds the Playwright driver, not a browser or login.
Only distribute the application to trusted authorized operators.

## Offline smoke test

```powershell
.\dist\notary-migration-491.exe --help
.\dist\notary-migration-491.exe simulate --browser edge --out .\output-demo
```

The simulation creates `output-demo\synthetic-demo\` containing a local SQLite
checkpoint and two fictional-data exports (`occurrences.xlsx` and
`crm_contacts.xlsx`). Re-running the simulation should skip already processed
documents. To inspect progress or export an **existing local** database:

```powershell
.\dist\notary-migration-491.exe status --db .\migration.sqlite3
.\dist\notary-migration-491.exe export --db .\migration.sqlite3 --out .\output
```

Do not confuse synthetic-demo files with client data. Excel files contain
personal information when real data is used; handle exports under office
retention/access rules and verify import permissions and intended CRM use.

## Release gate

A successful Windows packaging run proves only that the EXE launches and the
fabricated page works. Real Edge navigation, real selectors, pagination,
manual login and large-scale performance **cannot be asserted before
authorized onsite acceptance**. Do not enable live extraction or Production
without explicit authorization and completed Code Review / QA.
