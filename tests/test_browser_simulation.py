from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from notary_migration.adapter import SamePageAdapter, Selectors
from notary_migration.runner import run_page
from notary_migration.storage import Store


@pytest.fixture
def browser_page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(
            (Path(__file__).parent / "fixtures" / "synthetic_notary.html").read_text(
                encoding="utf-8"
            )
        )
        yield page
        browser.close()


@pytest.fixture
def selectors():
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


def test_every_person_is_clicked_and_list_is_restored(browser_page, selectors):
    adapter = SamePageAdapter(browser_page, selectors)
    assert adapter.list_document_ids() == ["DOC-01", "DOC-010"]
    parties = adapter.extract_document("DOC-01")
    assert parties == [
        ("معامل", "a1", "09123456789"),
        ("معامل", "a2", "۰۹۱۲۳۴۵۶۷۸۹"),
        ("متعامل", "b1", "+989351234567"),
        ("متعامل", "b2", None),
    ]
    assert browser_page.locator("#list").is_visible()
    assert adapter.extract_document("DOC-010") == [
        ("معامل", "a3", "09125556677"),
        ("متعامل", "b3", "09351234567"),
    ]


def test_browser_to_sqlite_resume_and_dedup(browser_page, selectors, tmp_path):
    store = Store(tmp_path / "synthetic.sqlite3")
    adapter = SamePageAdapter(browser_page, selectors)
    assert run_page(adapter, store, delay_seconds=0)["done"] == 2
    assert run_page(adapter, store, delay_seconds=0)["skipped"] == 2
    assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 6
    assert store.db.execute("SELECT COUNT(*) FROM documents WHERE status='DONE'").fetchone()[0] == 2
    store.close()


def test_unknown_document_is_not_opened(browser_page, selectors):
    adapter = SamePageAdapter(browser_page, selectors)
    with pytest.raises(ValueError, match="not on the current page"):
        adapter.extract_document("DOC-99")
    assert browser_page.locator("#list").is_visible()


def test_missing_mobile_fails_closed_and_returns_to_list(browser_page, selectors):
    browser_page.evaluate(
        """() => {
          const field = document.getElementById('mobile-box');
          new MutationObserver(() => {
            if (field.querySelector('.mobile')) field.replaceChildren();
          }).observe(field, {childList: true});
        }"""
    )
    adapter = SamePageAdapter(browser_page, selectors)
    with pytest.raises(ValueError, match="mobile field"):
        adapter.extract_document("DOC-01")
    assert browser_page.locator("#list").is_visible()


def test_duplicate_document_id_fails_closed(browser_page, selectors):
    browser_page.locator(".document-id").nth(1).evaluate(
        "(node) => { node.textContent = 'DOC-01'; }"
    )
    with pytest.raises(ValueError, match="duplicate document IDs"):
        SamePageAdapter(browser_page, selectors).list_document_ids()


def test_mobile_owner_mismatch_fails_closed(browser_page, selectors):
    browser_page.evaluate(
        """() => {
          const field = document.getElementById('mobile-box');
          new MutationObserver(() => {
            const mobile = field.querySelector('.mobile');
            if (mobile && mobile.getAttribute('data-person-key') !== 'wrong-person') {
              mobile.setAttribute('data-person-key', 'wrong-person');
            }
          }).observe(field, {childList: true, subtree: true});
        }"""
    )
    adapter = SamePageAdapter(browser_page, selectors)
    with pytest.raises(ValueError, match="not bound to selected person"):
        adapter.extract_document("DOC-01")
    assert browser_page.locator("#list").is_visible()


def test_stale_selection_marker_fails_closed(browser_page, selectors):
    browser_page.evaluate(
        """() => {
          const people = document.getElementById('person-list');
          new MutationObserver(() => {
            people.querySelectorAll('.person-row.selected')
              .forEach(row => row.classList.remove('selected'));
          }).observe(people, {subtree: true, attributes: true, attributeFilter: ['class']});
        }"""
    )
    adapter = SamePageAdapter(browser_page, selectors)
    with pytest.raises(ValueError, match="Selected person identity is not verified"):
        adapter.extract_document("DOC-01")
    assert browser_page.locator("#list").is_visible()
