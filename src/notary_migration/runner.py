"""Resumable runner: only commit a document after complete extraction."""
import time

from .adapter import DocumentAdapter
from .storage import Store


def run_page(adapter: DocumentAdapter, store: Store, *, delay_seconds: float = 1.0, stop_on_error: bool = True) -> dict[str, int]:
    if delay_seconds < 0:
        raise ValueError("delay_seconds must be nonnegative")
    ids = adapter.list_document_ids()
    counts = {"done": 0, "failed": 0, "skipped": 0}
    for document_id in ids:
        store.register(document_id)
        if document_id not in store.pending():
            counts["skipped"] += 1
            continue
        try:
            parties = adapter.extract_document(document_id)
            if not parties:
                raise ValueError("No parties found; document requires manual review")
            store.save_document(document_id, parties)
            counts["done"] += 1
        except Exception as exc:
            store.fail(document_id, f"{type(exc).__name__}: {exc}")
            counts["failed"] += 1
            if stop_on_error:
                raise
        finally:
            if delay_seconds:
                time.sleep(delay_seconds)
    return counts
