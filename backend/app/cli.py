"""Command line: python -m app.cli import <file.csv> | import-all | status"""
import argparse
import sys
from app.core.config import load_settings
from app.db.database import connect, init_db
from app.errors import AppError
from app.services.importer import import_from_data_dir


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="app.cli")
    sub = p.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("import", help="import one CSV from the data directory")
    one.add_argument("file")
    one.add_argument("--name"); one.add_argument("--publisher"); one.add_argument("--url")
    sub.add_parser("import-all", help="import every CSV in the data directory (already-imported files are skipped)")
    sub.add_parser("status", help="show imported datasets")
    a = p.parse_args(argv)
    s = load_settings(); init_db(s.database_path); conn = connect(s.database_path)

    def run(fn, overrides=None):
        try:
            r = import_from_data_dir(conn, s.data_dir, fn, s.max_import_mb, overrides)
            print(f"OK   {fn}: {r['rows_imported']} rows imported, {r['rows_skipped_missing']} missing, "
                  f"{r['rows_skipped_invalid']} invalid, {r['rows_skipped_duplicate']} duplicates ({r['year_min']}-{r['year_max']}, {r['countries']} countries)")
            for e in r["errors_sample"][:5]: print("       e.g. row", e["row"], "-", e["reason"])
            return True
        except AppError as e:
            print(f"SKIP {fn}: [{e.code}] {e.message}"); return e.code == "duplicate_dataset"

    if a.cmd == "import":
        return 0 if run(a.file, {"name": a.name, "publisher": a.publisher, "url": a.url}) else 1
    if a.cmd == "import-all":
        files = sorted(f.name for f in s.data_dir.glob("*.csv"))
        if not files: print(f"No CSV files in {s.data_dir}"); return 1
        return 0 if all([run(f) for f in files]) else 1
    for d in conn.execute("SELECT id, name, publisher, rows_imported, year_min, year_max FROM dataset_sources"):
        print(tuple(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
