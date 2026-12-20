"""Configurable same-page browser adapter.

No real-world selectors have been inspected. This module is only a generic
interaction contract and must not be used against a live site until validated.
"""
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
    selected_person: str
    selected_person_key_attribute: str
    mobile: str
    mobile_owner_attribute: str
    back_to_list: str

    def validate(self) -> None:
        for name, value in vars(self).items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing browser selector configuration: {name}")


class DocumentAdapter(Protocol):
    def list_document_ids(self) -> list[str]: ...
    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]: ...


class SamePageAdapter:
    """Fail closed on ambiguous document, role, person or field identity.

    Each person must be clicked individually. The browser stays on one page.
    The two roles are required, and no document is accepted without parties.
    """

    def __init__(self, page: Page, selectors: Selectors):
        selectors.validate()
        self.page, self.s = page, selectors

    def _checkpoint(self) -> None:
        """Overridden by guarded adapters to check origin/challenge between actions."""

    def _row_id(self, row) -> str:
        value = row.locator(self.s.document_id)
        if value.count() != 1:
            raise ValueError("A document row lacks exactly one document ID")
        document_id = value.inner_text().strip()
        if not document_id:
            raise ValueError("A document ID is empty")
        return document_id

    def list_document_ids(self) -> list[str]:
        self._checkpoint()
        rows = self.page.locator(self.s.document_rows)
        ids = [self._row_id(rows.nth(i)) for i in range(rows.count())]
        if not ids or len(set(ids)) != len(ids):
            raise ValueError("Missing or duplicate document IDs on current page")
        return ids

    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]:
        ids = self.list_document_ids()
        if document_id not in ids:
            raise ValueError("Requested document is not on the current page")
        row = self.page.locator(self.s.document_rows).nth(ids.index(document_id))
        button = row.locator(self.s.open_document)
        if button.count() != 1:
            raise ValueError("Document open control is ambiguous")
        self._checkpoint()
        button.click()
        self._checkpoint()
        parties: list[tuple[str, str, str | None]] = []
        try:
            groups = self.page.locator(self.s.party_groups)
            if groups.count() != 2:
                raise ValueError("Expected exactly two party groups")
            roles = [groups.nth(i).get_attribute(self.s.group_role_attribute) for i in range(2)]
            if set(roles) != {"معامل", "متعامل"}:
                raise ValueError("Missing or duplicated party role")
            for index, role in enumerate(roles):
                self._checkpoint()
                self.page.locator(self.s.party_groups).nth(index).click()
                self._checkpoint()
                people = self.page.locator(self.s.person_rows)
                keys = [people.nth(j).get_attribute(self.s.person_key_attribute) for j in range(people.count())]
                if not keys or any(not key for key in keys) or len(set(keys)) != len(keys):
                    raise ValueError("Missing or duplicate person keys")
                for key in keys:
                    current = self.page.locator(self.s.person_rows)
                    matches = [
                        i for i in range(current.count())
                        if current.nth(i).get_attribute(self.s.person_key_attribute) == key
                    ]
                    if len(matches) != 1:
                        raise ValueError("Person identity changed while navigating")
                    self._checkpoint()
                    current.nth(matches[0]).click()
                    self._checkpoint()
                    selected = self.page.locator(self.s.selected_person)
                    if (
                        selected.count() != 1
                        or not selected.is_visible()
                        or selected.get_attribute(self.s.selected_person_key_attribute) != key
                    ):
                        raise ValueError("Selected person identity is not verified")
                    mobile = self.page.locator(self.s.mobile)
                    if mobile.count() != 1 or not mobile.is_visible():
                        raise ValueError("Missing or hidden mobile field")
                    if mobile.get_attribute(self.s.mobile_owner_attribute) != key:
                        raise ValueError("Mobile field is not bound to selected person")
                    parties.append((role, key, mobile.inner_text().strip() or None))
                    self._checkpoint()
            return parties
        finally:
            back = self.page.locator(self.s.back_to_list)
            if back.count() != 1:
                raise ValueError("Back-to-list control is missing or ambiguous")
            self._checkpoint()
            back.click()
            self._checkpoint()
