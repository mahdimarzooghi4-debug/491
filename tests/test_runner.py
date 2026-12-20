import pytest

from notary_migration.runner import run_page
from notary_migration.storage import Store


class FakeAdapter:
    def __init__(self, fail=False):
        self.fail = fail
        self.calls = []

    def list_document_ids(self):
        return ["001", "002"]

    def extract_document(self, document_id):
        self.calls.append(document_id)
        if self.fail and document_id == "002":
            raise ValueError("Synthetic page error")
        return [("معامل", "person1", "09123456789"), ("متعامل", "person2", None)]


def test_resume_and_fail_closed(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    adapter = FakeAdapter(fail=True)
    with pytest.raises(ValueError):
        run_page(adapter, store, delay_seconds=0)
    assert store.pending() == ["002"]
    adapter.fail = False
    assert run_page(adapter, store, delay_seconds=0)["done"] == 1
    assert adapter.calls == ["001", "002", "002"]
    assert store.pending() == []
    store.close()
