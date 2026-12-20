"""Operator-driven, bounded Edge session: no credentials or login automation."""
from pathlib import Path

from playwright.sync_api import sync_playwright

from .live_adapter import build_guarded_adapter
from .live_config import LiveConfig
from .pagination import run_pages
from .storage import Store


def run_edge(
    config_path: str | Path,
    database_path: str | Path,
    *,
    stop_file: str | Path = "STOP_MIGRATION",
) -> dict[str, int]:
    config = LiveConfig.from_file(config_path)
    stop_file = Path(stop_file)
    if stop_file.exists():
        raise RuntimeError("Stop marker already exists; remove only after operator review")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=False)
        try:
            context = browser.new_context(accept_downloads=False)
            page = context.new_page()
            page.goto("about:blank")
            print("In Edge, manually navigate and sign in to the authorized site.")
            print("Open its historical document list, then return to this terminal.")
            input("Press Enter only after the list is visible (Ctrl+C to cancel): ")
            config.assert_page_allowed(page.url)
            adapter = build_guarded_adapter(page, config)
            adapter.page_fingerprint()
            store = Store(database_path)
            try:
                return run_pages(
                    adapter, store,
                    max_pages=config.max_pages,
                    delay_seconds=config.delay_seconds,
                    stop_requested=stop_file.exists,
                )
            finally:
                store.close()
        finally:
            browser.close()
