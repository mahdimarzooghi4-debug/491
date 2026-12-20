"""Export provenance and unique normalized mobiles without spreadsheet formulas."""
from openpyxl import Workbook


def _append_as_text(sheet, values):
    """Keep all source-controlled strings as literal text, never Excel formulas."""
    sheet.append(list(values))
    for cell in sheet[sheet.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = "s"
            cell.number_format = "@"


def export_excel(store, occurrences_path, contacts_path):
    rows = store.db.execute(
        "SELECT o.document_id, o.role, o.person_key, o.raw_mobile, "
        "o.normalized_mobile FROM occurrences AS o "
        "JOIN documents AS d ON d.document_id=o.document_id "
        "WHERE d.status='DONE' "
        "ORDER BY o.document_id, o.role, o.person_key"
    ).fetchall()

    all_book = Workbook()
    sheet = all_book.active
    sheet.title = "Occurrences"
    _append_as_text(
        sheet, ["document_id", "role", "person_key", "raw_mobile", "normalized_mobile"]
    )
    for row in rows:
        _append_as_text(sheet, row)
    all_book.save(occurrences_path)

    crm_book = Workbook()
    crm = crm_book.active
    crm.title = "UniqueMobiles"
    _append_as_text(crm, ["mobile"])
    for mobile in sorted({r[4] for r in rows if r[4]}):
        _append_as_text(crm, [mobile])
    crm_book.save(contacts_path)
