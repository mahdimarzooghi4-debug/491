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
        CREATE TABLE IF NOT EXISTS page_snapshots (
          page_index INTEGER PRIMARY KEY,
          fingerprint TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS occurrences (
          document_id TEXT NOT NULL REFERENCES documents(document_id),
          role TEXT NOT NULL, person_key TEXT NOT NULL,
          raw_mobile TEXT, normalized_mobile TEXT,
          PRIMARY KEY(document_id, role, person_key)
        );
        """)
        self.db.commit()

    def verify_page(self, page_index: int, fingerprint: str) -> None:
        """Pin the ordered page identity. A changed list requires human review."""
        if type(page_index) is not int or page_index < 0:
            raise ValueError("Invalid page index")
        if not isinstance(fingerprint, str) or not fingerprint.strip():
            raise ValueError("Page fingerprint is required")
        with self.db:
            row = self.db.execute(
                "SELECT fingerprint FROM page_snapshots WHERE page_index=?",
                (page_index,),
            ).fetchone()
            if row is not None and row[0] != fingerprint:
                raise RuntimeError(
                    "Previously observed document page changed; stop and review ordering"
                )
            if row is None:
                self.db.execute(
                    "INSERT INTO page_snapshots(page_index, fingerprint) VALUES (?,?)",
                    (page_index, fingerprint),
                )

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

    def is_done(self, document_id: str) -> bool:
        """Indexed lookup; avoids scanning all historical documents per person."""
        row = self.db.execute(
            "SELECT status FROM documents WHERE document_id=?", (document_id,)
        ).fetchone()
        return row is not None and row[0] == "DONE"

    def pending(self):
        return [
            r[0] for r in self.db.execute(
                "SELECT document_id FROM documents WHERE status != 'DONE' ORDER BY document_id"
            )
        ]

    def close(self):
        self.db.close()
