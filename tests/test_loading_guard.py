"""Synthetic UI state checks; no government site connection."""
import pytest

from notary_migration.adapter import Selectors
from notary_migration.live_adapter import GuardedEdgeAdapter
from notary_migration.live_config import LiveConfig


class FakeLocator:
    def __init__(self, visible):
        self.visible = visible

    def count(self):
        return len(self.visible)

    def nth(self, index):
        return FakeLocator([self.visible[index]])

    def is_visible(self):
        return self.visible[0]


class FakePage:
    url = "https://example.test/"

    def __init__(self, *, loading=False, challenge=False):
        self.loading = loading
        self.challenge = challenge

    def locator(self, selector):
        if selector == ".loading":
            return FakeLocator([self.loading])
        if selector == ".challenge":
            return FakeLocator([self.challenge])
        return FakeLocator([])


def config():
    return LiveConfig(
        allowed_origin="https://example.test",
        selectors=Selectors(
            document_rows=".row",
            document_id=".doc-id",
            open_document=".open",
            party_groups=".role",
            group_role_attribute="data-role",
            person_rows=".person",
            person_key_attribute="data-key",
            selected_person=".selected",
            selected_person_key_attribute="data-key",
            mobile=".mobile",
            mobile_owner_attribute="data-owner",
            back_to_list=".back",
        ),
        page_marker=".page",
        next_page=".next",
        challenge=".challenge",
        loading_indicator=".loading",
        max_pages=2,
        delay_seconds=1,
    )


def test_visible_loading_blocks_reading():
    adapter = GuardedEdgeAdapter(FakePage(loading=True), config())
    with pytest.raises(RuntimeError, match="still loading"):
        adapter._checkpoint()


def test_hidden_loading_overlay_is_safe():
    GuardedEdgeAdapter(FakePage(loading=False), config())._checkpoint()


def test_access_challenge_blocks_even_when_not_loading():
    adapter = GuardedEdgeAdapter(FakePage(challenge=True), config())
    with pytest.raises(RuntimeError, match="Access challenge"):
        adapter._checkpoint()


def test_external_navigation_blocks_extraction():
    page = FakePage()
    page.url = "https://unauthorized.test/"
    adapter = GuardedEdgeAdapter(page, config())
    with pytest.raises(RuntimeError, match="authorized HTTPS origin"):
        adapter._checkpoint()
