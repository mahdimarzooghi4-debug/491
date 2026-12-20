"""Stream completed-document exports without loading all party rows into RAM."""
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell


def _append_as_text(sheet, values):
    """Treat all source-provided strings as literal text, never formulas."""
    cells = []
    for value in values:
        if isinstance(value, str):
            cell = WriteOnlyCell(sheet, value=value)
            cell.data_type = "s"
            cell.number_format = "@"
            cells.append(cell)
        else:
            cells.append(value)
    sheet.append(cells)


def export_excel(store, occurrences_path, contacts_path):
    query = (
        "SELECT o.document_id, o.role, o.person_key, o.raw_mobile, "
        "o.normalized_mobile FROM occurrences AS o "
        "JOIN documents AS d ON d.document_id=o.document_id "
        "WHERE d.status='DONE' "
        "ORDER BY o.document_id, o.role, o.person_key"
    )
    all_book = Workbook(write_only=True)
    sheet = all_book.create_sheet("Occurrences")
    _append_as_text(
        sheet, ["document_id", "role", "person_key", "raw_mobile", "normalized_mobile"]
    )
    for row in store.db.execute(query):
        _append_as_text(sheet, row)
    all_book.save(occurrences_path)

    crm_book = Workbook(write_only=True)
    crm = crm_book.create_sheet("UniqueMobiles")
    _append_as_text(crm, ["mobile"])
    for (mobile,) in store.db.execute(
        "SELECT DISTINCT o.normalized_mobile FROM occurrences AS o "
        "JOIN documents AS d ON d.document_id=o.document_id "
        "WHERE d.status='DONE' AND o.normalized_mobile IS NOT NULL "
        "ORDER BY o.normalized_mobile"
    ):
        _append_as_text(crm, [mobile])
    crm_book.save(contacts_path)
