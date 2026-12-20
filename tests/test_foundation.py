from openpyxl import load_workbook

from notary_migration.export import export_excel
from notary_migration.phones import normalize_mobile
from notary_migration.storage import Store


def test_phones():
    assert normalize_mobile('۰۹۱۲ ۳۴۵ ۶۷۸۹') == '09123456789'
    assert normalize_mobile('+98 912-345-6789') == '09123456789'
    assert normalize_mobile('00989123456789') == '09123456789'
    assert normalize_mobile('0912') is None
    assert normalize_mobile(None) is None


def test_checkpoint_and_export(tmp_path):
    store = Store(tmp_path / 'test.sqlite3')
    store.register('A')
    assert store.pending() == ['A']
    store.save_document('A', [('معامل', 'p1', '۰۹۱۲۳۴۵۶۷۸۹'), ('متعامل', 'p2', '+989123456789'), ('متعامل', 'p3', None)])
    assert store.pending() == []
    export_excel(store, tmp_path / 'full.xlsx', tmp_path / 'crm.xlsx')
    rows = list(load_workbook(tmp_path / 'crm.xlsx').active.values)
    assert rows == [('mobile',), ('09123456789',)]
    store.close()
