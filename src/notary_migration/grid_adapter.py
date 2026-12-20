"""Alternative adapter for a single grid containing all document parties.

Site-specific DOM selectors are not known. This mode is synthetic-only until
the selected identity and mobile refresh semantics are verified on site.
"""
from dataclasses import dataclass

from playwright.sync_api import Page, expect


@dataclass(frozen=True)
class GridSelectors:
    document_rows: str
    document_id: str
    open_document: str
    person_rows: str
    person_identity: str
    person_role: str
    selected_identity: str
    mobile_field: str
    mobile_owner_attribute: str
    back_to_list: str

    def validate(self) -> None:
        for name, value in vars(self).items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing grid selector: {name}")


class CombinedGridAdapter:
    """One person per grid row; role read from each row, not separate tabs."""

    def __init__(self, page: Page, selectors: GridSelectors):
        selectors.validate()
        self.page, self.s = page, selectors

    def _checkpoint(self) -> None:
        """A guarded live subclass must validate origin/loading/challenges here."""

    def list_document_ids(self) -> list[str]:
        self._checkpoint()
        rows = self.page.locator(self.s.document_rows)
        ids = []
        for i in range(rows.count()):
            cell = rows.nth(i).locator(self.s.document_id)
            if cell.count() != 1:
                raise ValueError("Ambiguous document ID")
            ids.append(cell.inner_text().strip())
        if not ids or any(not item for item in ids) or len(set(ids)) != len(ids):
            raise ValueError("Empty or duplicated document identity")
        return ids

    def extract_document(self, document_id: str) -> list[tuple[str, str, str | None]]:
        ids = self.list_document_ids()
        if document_id not in ids:
            raise ValueError("Document is not on current page")
        row = self.page.locator(self.s.document_rows).nth(ids.index(document_id))
        opener = row.locator(self.s.open_document)
        if opener.count() != 1:
            raise ValueError("Ambiguous document open action")
        self._checkpoint()
        opener.click()
        results: list[tuple[str, str, str | None]] = []
        try:
            self._checkpoint()
            people = self.page.locator(self.s.person_rows)
            identities = []
            for index in range(people.count()):
                item = people.nth(index)
                identity = item.locator(self.s.person_identity)
                role = item.locator(self.s.person_role)
                if identity.count() != 1 or role.count() != 1:
                    raise ValueError("Person identity or role column missing")
                key = identity.inner_text().strip()
                role_text = role.inner_text().strip()
                if not key or role_text not in ("معامل", "متعامل"):
                    raise ValueError("Missing or unsupported person identity/role")
                identities.append((key, role_text))
            if not identities or len(set(identities)) != len(identities):
                raise ValueError("Empty or duplicate persons in document")
            for key, role in identities:
                self._checkpoint()
                rows_now = self.page.locator(self.s.person_rows)
                matching = []
                for i in range(rows_now.count()):
                    item = rows_now.nth(i)
                    if (
                        item.locator(self.s.person_identity).inner_text().strip() == key
                        and item.locator(self.s.person_role).inner_text().strip() == role
                    ):
                        matching.append(i)
                if len(matching) != 1:
                    raise ValueError("Person grid changed during selection")
                rows_now.nth(matching[0]).click()
                self._checkpoint()
                selected = self.page.locator(self.s.selected_identity)
                if selected.count() != 1:
                    raise ValueError("Selected-person identity missing or ambiguous")
                expect(selected).to_have_value(key, timeout=3000)
                mobile = self.page.locator(self.s.mobile_field)
                if mobile.count() != 1 or not mobile.is_visible():
                    raise ValueError("Mobile field missing or hidden")
                if mobile.get_attribute(self.s.mobile_owner_attribute) != key:
                    raise ValueError("Mobile value cannot be attributed to selected person")
                # The input may legitimately contain an empty string.
                value = mobile.input_value().strip() or None
                self._checkpoint()
                results.append((role, key, value))
            return results
        finally:
            back = self.page.locator(self.s.back_to_list)
            if back.count() != 1:
                raise ValueError("Return-to-list control missing")
            self._checkpoint()
            back.click()
            self._checkpoint()
