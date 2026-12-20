import pytest

from notary_migration.runner import StopRequested, run_page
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
    with pytest.raises(RuntimeError, match="Extraction stopped"):
        run_page(adapter, store, delay_seconds=0)
    assert store.pending() == ["002"]
    adapter.fail = False
    assert run_page(adapter, store, delay_seconds=0)["done"] == 1
    assert adapter.calls == ["001", "002", "002"]
    assert store.pending() == []
    store.close()


def test_stop_before_next_document_preserves_checkpoint(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    adapter = FakeAdapter()
    calls = [0]

    def stop_after_first():
        calls[0] += 1
        return calls[0] > 1

    with pytest.raises(StopRequested):
        run_page(adapter, store, delay_seconds=0, stop_requested=stop_after_first)
    assert adapter.calls == ["001"]
    assert store.pending() == []
    assert store.db.execute("SELECT COUNT(*) FROM documents").fetchone()[0] == 1
    store.close()


def test_browser_exception_message_not_persisted(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    adapter = FakeAdapter(fail=True)
    with pytest.raises(RuntimeError, match="Extraction stopped"):
        run_page(adapter, store, delay_seconds=0)
    error = store.db.execute(
        "SELECT error FROM documents WHERE document_id='002'"
    ).fetchone()[0]
    assert error == "ValueError"
    assert "Synthetic page error" not in error
    store.close()
