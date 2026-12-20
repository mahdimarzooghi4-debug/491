"""Resumable runner: only commit a document after complete extraction."""
import time
from collections.abc import Callable

from .adapter import DocumentAdapter
from .storage import Store


class StopRequested(RuntimeError):
    """The operator requested a safe stop before the next document."""


def run_page(
    adapter: DocumentAdapter,
    store: Store,
    *,
    delay_seconds: float = 1.0,
    stop_on_error: bool = True,
    stop_requested: Callable[[], bool] | None = None,
) -> dict[str, int]:
    if delay_seconds < 0:
        raise ValueError("delay_seconds must be nonnegative")
    ids = adapter.list_document_ids()
    counts = {"done": 0, "failed": 0, "skipped": 0}
    for document_id in ids:
        if stop_requested is not None and stop_requested():
            raise StopRequested("Operator stop requested before next document")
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
        except Exception as exc:  # noqa: BLE001
            # Catch site-driver failures to avoid storing their potentially sensitive messages.
            store.fail(document_id, type(exc).__name__)
            counts["failed"] += 1
            if stop_on_error:
                raise RuntimeError(
                    "Extraction stopped; investigate locally without sharing personal data"
                ) from None
        finally:
            if delay_seconds:
                time.sleep(delay_seconds)
    return counts
