"""Synthetic load test: storage/export only, never contacts a real site."""
import sqlite3

from openpyxl import load_workbook

from notary_migration.export import export_excel
from notary_migration.storage import Store


def test_sixty_thousand_documents_export_and_restart(tmp_path):
    size = 60_000
    database = tmp_path / "synthetic-volume.sqlite3"
    store = Store(database)
    try:
        # Completely synthetic labels/numbers, inserted as a single transaction
        # to keep CI deterministic. Browser calls are deliberately excluded.
        with store.db:
            store.db.executemany(
                "INSERT INTO documents(document_id, status, attempts) VALUES (?, 'DONE', 1)",
                ((f"DOC-{i:06d}",) for i in range(size)),
            )
            store.db.executemany(
                "INSERT INTO occurrences VALUES (?, ?, ?, ?, ?)",
                (
                    (f"DOC-{i:06d}", role, person, mobile, mobile)
                    for i in range(size)
                    for role, person, mobile in (
                        ("معامل", "a", f"0912{i % 500:07d}"),
                        ("متعامل", "b", f"0935{i % 500:07d}"),
                    )
                ),
            )
        assert store.is_done("DOC-059999")
        assert not store.is_done("DOC-not-present")
        assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 120_000
        audit = tmp_path / "synthetic-audit.xlsx"
        crm = tmp_path / "synthetic-crm.xlsx"
        export_excel(store, audit, crm)
        assert audit.exists() and crm.exists()
        unique = load_workbook(crm, read_only=True)
        try:
            assert sum(1 for _ in unique.active.values) == 1_001
        finally:
            unique.close()
        full = load_workbook(audit, read_only=True)
        try:
            iterator = full.active.values
            assert next(iterator) == (
                "document_id", "role", "person_key", "raw_mobile", "normalized_mobile"
            )
            assert sum(1 for _ in iterator) == 120_000
        finally:
            full.close()
    finally:
        store.close()

    reopened = Store(database)
    try:
        assert reopened.db.execute(
            "SELECT COUNT(*) FROM documents WHERE status='DONE'"
        ).fetchone()[0] == size
        assert reopened.is_done("DOC-000000")
        assert reopened.is_done("DOC-059999")
    finally:
        reopened.close()


def test_indexed_lookup_uses_primary_key(tmp_path):
    store = Store(tmp_path / "indexes.sqlite3")
    try:
        plan = list(
            store.db.execute(
                "EXPLAIN QUERY PLAN SELECT status FROM documents WHERE document_id=?",
                ("DOC-000001",),
            )
        )
        assert any("INDEX" in str(row) for row in plan)
    finally:
        store.close()
