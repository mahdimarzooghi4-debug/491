from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from notary_migration.grid_adapter import CombinedGridAdapter, GridSelectors
from notary_migration.runner import run_page
from notary_migration.storage import Store


@pytest.fixture
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(
            (Path(__file__).parent / "fixtures" / "synthetic_combined_grid.html")
            .read_text(encoding="utf-8")
        )
        yield page
        browser.close()


@pytest.fixture
def selectors():
    return GridSelectors(
        document_rows=".document",
        document_id=".document-id",
        open_document=".open",
        person_rows=".person",
        person_identity=".identity",
        person_role=".role",
        selected_identity="#selected-identity",
        mobile_field="#mobile",
        mobile_owner_attribute="data-owner",
        back_to_list="#back",
    )


def test_combined_roles_and_selected_identity(page, selectors, tmp_path):
    store = Store(tmp_path / "synthetic.sqlite3")
    try:
        adapter = CombinedGridAdapter(page, selectors)
        assert adapter.list_document_ids() == ["EXAMPLE-001"]
        assert adapter.extract_document("EXAMPLE-001") == [
            ("معامل", "PERSON-A", "۰۹۱۲۳۴۵۶۷۸۹"),
            ("متعامل", "PERSON-B", "09351234567"),
            ("متعامل", "PERSON-C", None),
        ]
        assert page.locator("#list").is_visible()
        assert run_page(adapter, store, delay_seconds=0)["done"] == 1
        assert run_page(adapter, store, delay_seconds=0)["skipped"] == 1
        assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 3
    finally:
        store.close()


def test_selected_person_does_not_match_row(page, selectors):
    page.evaluate(
        """() => document.querySelectorAll('.person').forEach(row => {
          row.addEventListener('click', () => {
            document.getElementById('selected-identity').value = 'WRONG';
          });
        })"""
    )
    adapter = CombinedGridAdapter(page, selectors)
    with pytest.raises(AssertionError):
        adapter.extract_document("EXAMPLE-001")
    assert page.locator("#list").is_visible()


def test_missing_role_does_not_mark_document_complete(page, selectors, tmp_path):
    page.locator(".person .role").nth(0).evaluate(
        "(node) => { node.textContent = ''; }"
    )
    store = Store(tmp_path / "synthetic.sqlite3")
    try:
        with pytest.raises(RuntimeError, match="Extraction stopped"):
            run_page(CombinedGridAdapter(page, selectors), store, delay_seconds=0)
        assert store.pending() == ["EXAMPLE-001"]
        assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 0
    finally:
        store.close()



def test_wrong_mobile_owner_fails_closed(page, selectors, tmp_path):
    page.evaluate(
        """() => document.querySelectorAll('.person').forEach(row => {
          row.addEventListener('click', () => {
            document.getElementById('mobile').setAttribute('data-owner', 'OTHER');
          });
        })"""
    )
    store = Store(tmp_path / "synthetic.sqlite3")
    try:
        with pytest.raises(RuntimeError, match="Extraction stopped"):
            run_page(CombinedGridAdapter(page, selectors), store, delay_seconds=0)
        assert store.pending() == ["EXAMPLE-001"]
        assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 0
    finally:
        store.close()
