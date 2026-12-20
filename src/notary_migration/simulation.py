"""Run a fully offline, synthetic same-page extraction in an actual browser.

This does not navigate to any external URL, reuse a browser profile, or log in.
"""
from importlib.resources import files
from pathlib import Path

from playwright.sync_api import sync_playwright

from .adapter import SamePageAdapter, Selectors
from .export import export_excel
from .runner import run_page
from .storage import Store


def synthetic_selectors() -> Selectors:
    return Selectors(
        document_rows=".document-row",
        document_id=".document-id",
        open_document=".open-document",
        party_groups=".party-group",
        group_role_attribute="data-role",
        person_rows=".person-row",
        person_key_attribute="data-key",
        selected_person=".person-row.selected",
        selected_person_key_attribute="data-key",
        mobile=".mobile",
        mobile_owner_attribute="data-person-key",
        back_to_list="#back-to-list",
    )


def simulate(output_directory: str | Path, *, browser_name: str = "edge") -> dict[str, int]:
    """Exercise all parties with fabricated data; export two demonstration XLSX files."""
    if browser_name not in {"edge", "chromium"}:
        raise ValueError("Only edge or chromium is allowed for the offline simulation")
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    html = (
        files("notary_migration")
        .joinpath("fixtures", "synthetic_notary.html")
        .read_text(encoding="utf-8")
    )

    with sync_playwright() as playwright:
        options = {"headless": True}
        if browser_name == "edge":
            options["channel"] = "msedge"
        browser = playwright.chromium.launch(**options)
        try:
            page = browser.new_page()
            page.set_content(html, wait_until="load")
            if page.url != "about:blank":
                raise RuntimeError("Simulation unexpectedly navigated away from its blank page")
            store = Store(output / "synthetic-demo.sqlite3")
            try:
                counts = run_page(
                    SamePageAdapter(page, synthetic_selectors()),
                    store,
                    delay_seconds=0,
                )
                export_excel(
                    store,
                    output / "occurrences.xlsx",
                    output / "crm_contacts.xlsx",
                )
                return counts
            finally:
                store.close()
        finally:
            browser.close()
