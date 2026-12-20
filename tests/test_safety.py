from notary_migration.phones import normalize_mobile
from notary_migration.storage import Store


def test_reject_ambiguous_numbers():
    for value in ["", "02112345678", "0912345678", "091234567890", "not a phone", "0912-34x-6789"]:
        assert normalize_mobile(value) is None


def test_document_save_is_idempotent(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    store.save_document("doc", [("معامل", "person", "09123456789")])
    store.save_document("doc", [("معامل", "person", "09123456789")])
    assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 1
    assert store.db.execute("SELECT attempts FROM documents WHERE document_id='doc'").fetchone()[0] == 2
    store.close()
