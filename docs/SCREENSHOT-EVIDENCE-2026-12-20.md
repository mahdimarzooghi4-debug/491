# Visual evidence — SSAR advanced document search (2026-12-20)

Source: three screenshots supplied in the conversation. These are **visual
observations only**, not DOM snapshots or authenticated selector evidence.
Do not place the screenshots themselves in this public repository; browser
headers may contain operator/office-identifying details.

## Observed workflow

1. A browser page displays the electronic document registration system on
   the HTTPS origin `https://ssar.ir`. A right-side operations/navigation
   menu is present.
2. The menu exposes **فرم جستجوی پیشرفته اسناد** (Advanced Document Search).
3. Opening the form displays multiple search tabs, including **اطلاعات پرونده**,
   **اطلاعات سند**, **اشخاص سند**, **مورد معامله** and other document-related
   filters. Visible input labels include **شماره پرونده**, **نوع سند**,
   **وضعیت**, and a date-range search.
4. A transient overlay says **در حال بارگذاری اطلاعات...** (loading
   information). The automation must never interpret this as an empty result,
   a missing person, or a completed extraction.

## Implemented reaction

The generic guarded Edge configuration now requires a
`loading_indicator` selector. If the configured indicator is visible
at an extraction checkpoint, the program stops safely. A synthetic
test covers visible/hidden loading and challenge states.

## Still unverified

- Whether this particular search form is the correct source of the full
  historical document list, and how its **نتایج جستجو** (search results)
  and pagination behave.
- Actual HTML selectors, frame/iframe structure, dynamic DOM life cycle,
  exact office authorization, and server limits.
- How to open a result and navigate to each person under «معامل» and
  «متعامل», and how to prove a mobile field belongs to that person.
- Whether browser session expiry, loading, or navigation can occur between
  checkpoints.

No automated URL navigation, credential usage, extraction, or
real-system testing is claimed on the basis of these screenshots.

## Additional images: result grid and selected person

The later screenshots provide more specific **visual** evidence:
- Search results appear as a paginated table with a page number, total page
  count and total result count. The visible example shows **160 pages and
  1,596 results** for that search only; it is not the historical dataset size.
- Rows display distinct document identification columns including a unique
  document identifier, ordering number, file/case number and dates.
- Selecting a result opens a document pane with **one shared table of parties**.
  Each party row has a role column (e.g. «معامل» or «متعامل»),
  an identification column and a person description.
- Clicking one party shows that person's identity details beneath the table.
  The lower details include a labeled **«تلفن همراه»** field.
- A single party may be selected at a time; the program must repeat this
  per-person action for **all** rows, and not assume separate role tabs.

The previous two-group-only adapter is not sufficient for this interface.
A new generic `CombinedGridAdapter` now models a single mixed-role grid;
it requires explicit selected-person identity confirmation before accepting
the mobile field. This is tested on fabricated HTML only and **is not
connected to the live run command**, because DOM selectors and asynchronous
field refresh behavior are still unknown.

Do not copy the displayed real names, IDs, telephone numbers, or office
account information into repository source, tests, logs or documentation.
