"""Export both provenance and CRM-safe unique mobiles."""
from openpyxl import Workbook


def export_excel(store, occurrences_path, contacts_path):
    rows = store.db.execute("SELECT document_id, role, person_key, raw_mobile, normalized_mobile FROM occurrences ORDER BY document_id, role, person_key").fetchall()
    all_book = Workbook()
    sheet = all_book.active
    sheet.title = "Occurrences"
    sheet.append(["document_id", "role", "person_key", "raw_mobile", "normalized_mobile"])
    for row in rows:
        sheet.append(list(row))
    all_book.save(occurrences_path)
    crm_book = Workbook()
    crm = crm_book.active
    crm.title = "UniqueMobiles"
    crm.append(["mobile"])
    for mobile in sorted({r[4] for r in rows if r[4]}):
        crm.append([mobile])
    crm_book.save(contacts_path)
