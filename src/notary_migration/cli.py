"""Local-only command interface. Live extraction is intentionally unavailable."""
import argparse
from pathlib import Path

from .export import export_excel
from .storage import Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="One-time notary migration (local only)")
    parser.add_argument("command", choices=["status", "export", "simulate"])
    parser.add_argument("--db", default="migration.sqlite3", help="Local SQLite checkpoint")
    parser.add_argument("--out", default="output", help="Local export/demo directory")
    parser.add_argument(
        "--browser",
        choices=["edge", "chromium"],
        default="edge",
        help="Browser for offline fictional simulation (default: edge)",
    )
    args = parser.parse_args(argv)

    if args.command == "simulate":
        from .simulation import simulate

        output = Path(args.out) / "synthetic-demo"
        counts = simulate(output, browser_name=args.browser)
        print(f"Synthetic simulation: {counts}; files: {output}")
        return 0

    store = Store(args.db)
    try:
        if args.command == "status":
            for status, count in store.db.execute(
                "SELECT status, COUNT(*) FROM documents GROUP BY status"
            ):
                print(f"{status}: {count}")
        else:
            output = Path(args.out)
            output.mkdir(parents=True, exist_ok=True)
            export_excel(
                store,
                output / "occurrences.xlsx",
                output / "crm_contacts.xlsx",
            )
            print(f"Exported to {output}")
    finally:
        store.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
