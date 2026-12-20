from openpyxl import load_workbook

from notary_migration.export import export_excel
from notary_migration.storage import Store


def test_spreadsheet_source_fields_are_literal_text_and_not_formulas(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    try:
        # Everything here is fictional: a malicious source field must remain inert.
        store.save_document(
            "=2+3",
            [("معامل", "=HYPERLINK(\"https://invalid.test\")", "=1+2")],
        )
        export_excel(store, tmp_path / "audit.xlsx", tmp_path / "contacts.xlsx")
        sheet = load_workbook(tmp_path / "audit.xlsx").active
        assert sheet["A2"].value == "=2+3"
        assert sheet["C2"].value.startswith("=HYPERLINK")
        assert sheet["D2"].value == "=1+2"
        for cell in (sheet["A2"], sheet["C2"], sheet["D2"]):
            assert cell.data_type == "s"
            assert cell.number_format == "@"
        crm_rows = list(load_workbook(tmp_path / "contacts.xlsx").active.values)
        assert crm_rows == [("mobile",)]
    finally:
        store.close()


def test_only_completed_documents_are_exported(tmp_path):
    store = Store(tmp_path / "test.sqlite3")
    try:
        store.save_document("finished", [("متعامل", "p1", "09123456789")])
        store.save_document("needs-review", [("معامل", "p2", "09351234567")])
        store.fail("needs-review", "SyntheticFailure")
        export_excel(store, tmp_path / "audit.xlsx", tmp_path / "contacts.xlsx")
        rows = list(load_workbook(tmp_path / "audit.xlsx").active.values)
        assert len(rows) == 2
        assert rows[1][0] == "finished"
        assert list(load_workbook(tmp_path / "contacts.xlsx").active.values) == [
            ("mobile",), ("09123456789",)
        ]
    finally:
        store.close()
