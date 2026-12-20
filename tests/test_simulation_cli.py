from openpyxl import load_workbook

from notary_migration.cli import main
from notary_migration.storage import Store


def test_offline_simulation_produces_two_excels_and_resumes(tmp_path, capsys):
    output = tmp_path / "offline"
    arguments = ["simulate", "--browser", "chromium", "--out", str(output)]
    assert main(arguments) == 0
    first = capsys.readouterr().out
    assert "'done': 2" in first

    folder = output / "synthetic-demo"
    occurrences = list(load_workbook(folder / "occurrences.xlsx").active.values)
    contacts = list(load_workbook(folder / "crm_contacts.xlsx").active.values)
    assert len(occurrences) == 7  # header + six fictitious parties
    assert contacts == [
        ("mobile",),
        ("09123456789",),
        ("09125556677",),
        ("09351234567",),
    ]

    assert main(arguments) == 0
    second = capsys.readouterr().out
    assert "'skipped': 2" in second
    store = Store(folder / "synthetic-demo.sqlite3")
    try:
        assert store.db.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0] == 6
        assert store.db.execute(
            "SELECT COUNT(*) FROM documents WHERE status='DONE'"
        ).fetchone()[0] == 2
    finally:
        store.close()
