"""Safe offline commands; live adapter not yet wired."""
import argparse
from pathlib import Path

from .export import export_excel
from .storage import Store


def main():
    parser = argparse.ArgumentParser(description="One-time notary migration (local only)")
    parser.add_argument("command", choices=["status", "export"])
    parser.add_argument("--db", default="migration.sqlite3")
    parser.add_argument("--out", default="output")
    args = parser.parse_args()
    store = Store(args.db)
    try:
        if args.command == "status":
            for status, count in store.db.execute("SELECT status, COUNT(*) FROM documents GROUP BY status"):
                print(f"{status}: {count}")
        else:
            out = Path(args.out)
            out.mkdir(parents=True, exist_ok=True)
            export_excel(store, out / "occurrences.xlsx", out / "crm_contacts.xlsx")
            print(f"Exported to {out}")
    finally:
        store.close()


if __name__ == "__main__":
    main()
