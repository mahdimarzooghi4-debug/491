"""Live-capable generic adapter: real site mapping remains unverified."""
from hashlib import sha256

from playwright.sync_api import Page

from .adapter import SamePageAdapter
from .live_config import LiveConfig


class GuardedEdgeAdapter(SamePageAdapter):
    def __init__(self, page: Page, config: LiveConfig):
        super().__init__(page, config.selectors)
        self.config = config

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

    def list_document_ids(self) -> list[str]:
        self._guard()
        return super().list_document_ids()

    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]:
        self._guard()
        return super().extract_document(document_id)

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
