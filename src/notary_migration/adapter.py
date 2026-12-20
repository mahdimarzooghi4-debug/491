"""Configurable same-page browser adapter. No selectors are assumed for the real site."""
from dataclasses import dataclass
from typing import Protocol

from playwright.sync_api import Page


@dataclass(frozen=True)
class Selectors:
    document_rows: str
    document_id: str
    open_document: str
    party_groups: str
    group_role_attribute: str
    person_rows: str
    person_key_attribute: str
    mobile: str
    back_to_list: str

    def validate(self) -> None:
        for name, value in vars(self).items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing browser selector configuration: {name}")


class DocumentAdapter(Protocol):
    def list_document_ids(self) -> list[str]: ...
    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]: ...


class SamePageAdapter:
    """Synthetic/real DOM bridge. Configure only after authorized inspection.

    Every person is selected separately; roles must be explicit in the DOM.
    If anything is ambiguous, abort rather than silently omit contacts.
    """

    def __init__(self, page: Page, selectors: Selectors):
        selectors.validate()
        self.page, self.s = page, selectors

    def list_document_ids(self) -> list[str]:
        rows = self.page.locator(self.s.document_rows)
        ids = [rows.nth(i).locator(self.s.document_id).inner_text().strip() for i in range(rows.count())]
        if not ids or any(not item for item in ids) or len(set(ids)) != len(ids):
            raise ValueError("Missing or duplicate document IDs on current page")
        return ids

    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]:
        rows = self.page.locator(self.s.document_rows)
        matching = rows.filter(has=self.page.locator(self.s.document_id, has_text=document_id))
        if matching.count() != 1:
            raise ValueError(f"Ambiguous or missing document row: {document_id}")
        matching.locator(self.s.open_document).click()
        parties: list[tuple[str, str, str | None]] = []
        try:
            groups = self.page.locator(self.s.party_groups)
            if groups.count() != 2:
                raise ValueError("Expected exactly two party groups")
            for i in range(groups.count()):
                group = groups.nth(i)
                role = group.get_attribute(self.s.group_role_attribute)
                if role not in ("معامل", "متعامل"):
                    raise ValueError("Unknown party role")
                group.click()
                people = self.page.locator(self.s.person_rows)
                keys = [people.nth(j).get_attribute(self.s.person_key_attribute) for j in range(people.count())]
                if not keys or any(not key for key in keys) or len(set(keys)) != len(keys):
                    raise ValueError(f"Missing or ambiguous person keys for {role}")
                for key in keys:
                    person = self.page.locator(self.s.person_rows).locator(f'[{self.s.person_key_attribute}="{key}"]')
                    if person.count() != 1:
                        raise ValueError("Person identity changed while navigating")
                    person.click()
                    mobile = self.page.locator(self.s.mobile)
                    if mobile.count() != 1:
                        raise ValueError("Missing or ambiguous mobile field")
                    parties.append((role, key, mobile.inner_text().strip() or None))
            return parties
        finally:
            self.page.locator(self.s.back_to_list).click()
