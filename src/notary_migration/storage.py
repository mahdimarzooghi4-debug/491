"""Durable local storage. All identifiers are opaque source identifiers."""
import sqlite3
from pathlib import Path


class Store:
    def __init__(self, path: str | Path):
        self.db = sqlite3.connect(str(path))
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
          document_id TEXT PRIMARY KEY, status TEXT NOT NULL DEFAULT 'PENDING',
          attempts INTEGER NOT NULL DEFAULT 0, error TEXT
        );
        CREATE TABLE IF NOT EXISTS occurrences (
          document_id TEXT NOT NULL REFERENCES documents(document_id),
          role TEXT NOT NULL, person_key TEXT NOT NULL,
          raw_mobile TEXT, normalized_mobile TEXT,
          PRIMARY KEY(document_id, role, person_key)
        );
        """)
        self.db.commit()

    def register(self, document_id: str):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO documents(document_id) VALUES (?)", (document_id,))

    def save_document(self, document_id: str, parties: list[tuple[str, str, str | None]]):
        from .phones import normalize_mobile
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO documents(document_id) VALUES (?)", (document_id,))
            self.db.execute("DELETE FROM occurrences WHERE document_id=?", (document_id,))
            for role, person_key, raw in parties:
                self.db.execute("INSERT INTO occurrences VALUES (?,?,?,?,?)", (document_id, role, person_key, raw, normalize_mobile(raw)))
            self.db.execute("UPDATE documents SET status='DONE', attempts=attempts+1, error=NULL WHERE document_id=?", (document_id,))

    def fail(self, document_id: str, error: str):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO documents(document_id) VALUES (?)", (document_id,))
            self.db.execute("UPDATE documents SET status='FAILED', attempts=attempts+1, error=? WHERE document_id=?", (error[:500], document_id))

    def pending(self):
        return [r[0] for r in self.db.execute("SELECT document_id FROM documents WHERE status != 'DONE' ORDER BY document_id")]

    def close(self):
        self.db.close()
