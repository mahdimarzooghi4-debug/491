import pytest

from notary_migration.pagination import run_pages
from notary_migration.storage import Store


class SyntheticPages:
    def __init__(self):
        self.index = 0
        self.pages = [["001", "002"], ["003", "004"]]
        self.calls = []

    def page_fingerprint(self):
        return f"page-{self.index}"

    def list_document_ids(self):
        return self.pages[self.index]

    def extract_document(self, document_id):
        self.calls.append(document_id)
        return [("معامل", "a", "09123456789"), ("متعامل", "b", "۰۹۳۵۱۲۳۴۵۶۷")]

    def has_next_page(self):
        return self.index + 1 < len(self.pages)

    def go_to_next_page(self):
        self.index += 1


def test_two_pages_and_resume(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    adapter = SyntheticPages()
    assert run_pages(adapter, store, max_pages=2, delay_seconds=0)["done"] == 4
    assert len(adapter.calls) == 4
    adapter.index = 0
    assert run_pages(adapter, store, max_pages=2, delay_seconds=0)["skipped"] == 4
    assert len(adapter.calls) == 4
    store.close()


def test_max_pages_stops_without_silent_completion(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    with pytest.raises(ValueError, match="Page limit reached"):
        run_pages(SyntheticPages(), store, max_pages=1, delay_seconds=0)
    store.close()


def test_repeated_fingerprint_stops(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    adapter = SyntheticPages()
    adapter.page_fingerprint = lambda: "constant"
    with pytest.raises(ValueError, match="repeated page fingerprint"):
        run_pages(adapter, store, max_pages=2, delay_seconds=0)
    store.close()


def test_restart_requires_same_start_page(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    try:
        adapter = SyntheticPages()
        run_pages(adapter, store, max_pages=2, delay_seconds=0)
        resumed_on_wrong_page = SyntheticPages()
        resumed_on_wrong_page.index = 1
        with pytest.raises(RuntimeError, match="document page changed"):
            run_pages(resumed_on_wrong_page, store, max_pages=2, delay_seconds=0)
        assert len(resumed_on_wrong_page.calls) == 0
    finally:
        store.close()


def test_reordered_page_blocks_resume_without_overwriting_data(tmp_path):
    database = tmp_path / "test.sqlite3"
    first_store = Store(database)
    try:
        adapter = SyntheticPages()
        run_pages(adapter, first_store, max_pages=2, delay_seconds=0)
    finally:
        first_store.close()

    resumed_store = Store(database)
    try:
        reordered = SyntheticPages()
        reordered.page_fingerprint = lambda: "different-page-0"
        with pytest.raises(RuntimeError, match="document page changed"):
            run_pages(reordered, resumed_store, max_pages=2, delay_seconds=0)
        assert reordered.calls == []
        assert resumed_store.db.execute(
            "SELECT COUNT(*) FROM documents WHERE status='DONE'"
        ).fetchone()[0] == 4
    finally:
        resumed_store.close()
