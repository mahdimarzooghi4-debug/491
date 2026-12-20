"""Safe, bounded traversal of document-list pages.

This module does not assume how the government site paginates. An authorized
site adapter must implement explicit page fingerprint and next-page actions.
"""
from typing import Protocol

from .runner import run_page
from .storage import Store


class PagedDocumentAdapter(Protocol):
    def list_document_ids(self) -> list[str]: ...
    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]: ...
    def page_fingerprint(self) -> str: ...
    def has_next_page(self) -> bool: ...
    def go_to_next_page(self) -> None: ...


def run_pages(
    adapter: PagedDocumentAdapter,
    store: Store,
    *,
    max_pages: int,
    delay_seconds: float = 1.0,
    stop_on_error: bool = True,
) -> dict[str, int]:
    if max_pages <= 0:
        raise ValueError("max_pages must be positive")
    totals = {"pages": 0, "done": 0, "failed": 0, "skipped": 0}
    seen: set[str] = set()
    for _ in range(max_pages):
        fingerprint = adapter.page_fingerprint().strip()
        if not fingerprint or fingerprint in seen:
            raise ValueError("Empty or repeated page fingerprint; stopping pagination")
        seen.add(fingerprint)
        counts = run_page(adapter, store, delay_seconds=delay_seconds, stop_on_error=stop_on_error)
        totals["pages"] += 1
        for key in ("done", "failed", "skipped"):
            totals[key] += counts[key]
        if not adapter.has_next_page():
            return totals
        if totals["pages"] >= max_pages:
            raise ValueError("Page limit reached; continuation requires an explicit new run")
        adapter.go_to_next_page()
    return totals
