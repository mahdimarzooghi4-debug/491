"""Local-only command interface with explicit authorized Edge operation."""
import argparse
from pathlib import Path

from .export import export_excel
from .storage import Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="One-time notary migration (local only)")
    parser.add_argument("command", choices=["status", "export", "simulate", "run"])
    parser.add_argument("--db", default="migration.sqlite3", help="Local SQLite checkpoint")
    parser.add_argument("--out", default="output", help="Local export/demo directory")
    parser.add_argument("--config", help="Site-specific JSON selectors for run (not in repository)")
    parser.add_argument("--stop-file", default="STOP_MIGRATION")
    parser.add_argument(
        "--confirm-authorized",
        action="store_true",
        help="Attest authorized extraction scope; manual login still required",
    )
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

    if args.command == "run":
        if not args.confirm_authorized or not args.config:
            parser.error("run requires --confirm-authorized and --config")
        from .edge_run import run_edge

        results = run_edge(args.config, args.db, stop_file=args.stop_file)
        print(f"Completed configured page range: {results}")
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
