"""Explicit PyInstaller entry point to preserve package-relative imports."""
from notary_migration.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
