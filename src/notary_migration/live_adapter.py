"""Guarded pagination and identity-sensitive adapters; real DOM remains unverified."""
from hashlib import sha256

from playwright.sync_api import Page

from .adapter import SamePageAdapter, Selectors
from .grid_adapter import CombinedGridAdapter, GridSelectors
from .live_config import LiveConfig


class GuardedPageControls:
    """Shared origin, challenge, loading and paging checks for both UI layouts."""

    config: LiveConfig
    page: Page

    def _guard(self) -> None:
        self.config.assert_page_allowed(self.page.url)
        challenge = self.page.locator(self.config.challenge)
        if any(challenge.nth(i).is_visible() for i in range(challenge.count())):
            raise RuntimeError("Access challenge detected; manual intervention required")
        loading = self.page.locator(self.config.loading_indicator)
        if any(loading.nth(i).is_visible() for i in range(loading.count())):
            raise RuntimeError("Page is still loading; stop before extracting data")

    def _checkpoint(self) -> None:
        self._guard()

    def page_fingerprint(self) -> str:
        self._guard()
        marker = self.page.locator(self.config.page_marker)
        if marker.count() != 1:
            raise ValueError("Page marker missing or ambiguous")
        value = marker.inner_text().strip()
        if not value:
            raise ValueError("Empty page marker")
        ids = self.list_document_ids()
        payload = "\\n".join([value, *ids]).encode("utf-8")
        return sha256(payload).hexdigest()

    def has_next_page(self) -> bool:
        self._guard()
        locator = self.page.locator(self.config.next_page)
        if locator.count() != 1:
            raise ValueError("Next-page control missing or ambiguous")
        return locator.is_visible() and locator.is_enabled()

    def go_to_next_page(self) -> None:
        self._guard()
        before = self.page_fingerprint()
        if not self.has_next_page():
            raise ValueError("No next page")
        self.page.locator(self.config.next_page).click()
        self._guard()
        after = self.page_fingerprint()
        if before == after:
            raise RuntimeError("Next-page click did not change page fingerprint")


class GuardedEdgeAdapter(GuardedPageControls, SamePageAdapter):
    def __init__(self, page: Page, config: LiveConfig):
        if not isinstance(config.selectors, Selectors):
            raise TypeError("Separate-role adapter requires separate-role selectors")
        super().__init__(page, config.selectors)
        self.config = config


class GuardedCombinedGridAdapter(GuardedPageControls, CombinedGridAdapter):
    def __init__(self, page: Page, config: LiveConfig):
        if not isinstance(config.selectors, GridSelectors):
            raise TypeError("Combined-grid adapter requires combined-grid selectors")
        super().__init__(page, config.selectors)
        self.config = config


def build_guarded_adapter(page: Page, config: LiveConfig):
    if config.adapter_mode == "combined_grid":
        return GuardedCombinedGridAdapter(page, config)
    if config.adapter_mode == "separate_roles":
        return GuardedEdgeAdapter(page, config)
    raise ValueError("Unsupported adapter mode")
