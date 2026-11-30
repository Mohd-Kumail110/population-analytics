"""CSV import pipeline: read -> validate columns -> validate types -> drop missing/duplicates -> store.

Canonical long-format CSV columns:
    required: country_code (ISO3), country_name, year, indicator_code, value
    optional: region
Nothing is ever imputed: blank values are skipped and counted, never filled in.
"""
import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from app.core.indicators import INDICATORS
from app.errors import AppError

REQUIRED = ["country_code", "country_name", "year", "indicator_code", "value"]
ISO3 = re.compile(r"^[A-Z]{3}$")
MAX_SAMPLE = 20


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_meta(path: Path, overrides: dict) -> dict:
    """Source metadata = sidecar '<file>.meta.json' merged with explicit overrides."""
    meta = {}
    side = path.with_name(path.name + ".meta.json")
    if side.exists():
        meta.update(json.loads(side.read_text()))
    meta.update({k: v for k, v in overrides.items() if v})
    meta.setdefault("name", path.stem)
    if not meta.get("publisher"):
        raise AppError(422, "missing_metadata", "Dataset publisher is required (add it to the .meta.json sidecar or the request).")
    return meta


def validate(df: pd.DataFrame):
    """Returns (clean_df, counters, sample_errors)."""
    df.columns = [c.strip().lower() for c in df.columns]
    missing_cols = [c for c in REQUIRED if c not in df.columns]
    if missing_cols:
        raise AppError(422, "missing_columns", f"CSV is missing required columns: {missing_cols}", {"found": list(df.columns)})
    if "region" not in df.columns:
        df["region"] = ""
    df = df[REQUIRED + ["region"]].apply(lambda s: s.astype(str).str.strip())
    df["row"] = np.arange(2, len(df) + 2)  # spreadsheet-style line number (header = line 1)
    errors, n = [], {"rows_read": len(df)}

    def reject(mask, reason):
        for _, r in df[mask].head(max(0, MAX_SAMPLE - len(errors))).iterrows():
            errors.append({"row": int(r["row"]), "reason": reason})

    # 1. missing values (blank / NA markers): skipped, counted, never filled
    blank = df["value"].str.lower().isin(["", "nan", "na", "n/a", "null", "none", ".."])
    n["rows_skipped_missing"] = int(blank.sum())
    df = df[~blank]

    # 2. type / domain validation
    value = pd.to_numeric(df["value"], errors="coerce")
    year = pd.to_numeric(df["year"], errors="coerce")
    code = df["country_code"].str.upper()
    bad = pd.Series(False, index=df.index)
    for mask, reason in [
        (value.isna() | ~np.isfinite(value.fillna(np.nan)), "value is not a number"),
        (year.isna() | (year % 1 != 0) | (year < 1800) | (year > 2200), "year is not a valid integer year"),
        (~code.str.match(ISO3), "country_code is not a 3-letter ISO code"),
        (~df["indicator_code"].isin(INDICATORS.keys()), "unknown indicator_code"),
        (df["country_name"] == "", "country_name is empty"),
    ]:
        new = mask & ~bad
        reject_df = df[new]
        for _, r in reject_df.head(max(0, MAX_SAMPLE - len(errors))).iterrows():
            errors.append({"row": int(r["row"]), "reason": reason})
        bad |= mask
    for ind, m in INDICATORS.items():  # range checks per indicator
        sel = (df["indicator_code"] == ind) & ~bad
        out = sel & (((value < m["min"]) if m["min"] is not None else False) | ((value > m["max"]) if m["max"] is not None else False))
        for _, r in df[out].head(max(0, MAX_SAMPLE - len(errors))).iterrows():
            errors.append({"row": int(r["row"]), "reason": f"value outside allowed range for {ind}"})
        bad |= out
    n["rows_skipped_invalid"] = int(bad.sum())
    df = df[~bad].copy()
    df["value"], df["year"], df["country_code"] = value[df.index].astype(float), year[df.index].astype(int), code[df.index]

    # 3. duplicates inside the file (same country + indicator + year): keep first, report
    dup = df.duplicated(subset=["country_code", "indicator_code", "year"], keep="first")
    n["rows_skipped_duplicate"] = int(dup.sum())
    for _, r in df[dup].head(max(0, MAX_SAMPLE - len(errors))).iterrows():
        errors.append({"row": int(r["row"]), "reason": "duplicate country/indicator/year (first occurrence kept)"})
    return df[~dup], n, errors


def import_csv(conn: sqlite3.Connection, path: Path, meta: dict) -> dict:
    digest = sha256(path)
    if conn.execute("SELECT 1 FROM dataset_sources WHERE file_sha256=?", (digest,)).fetchone():
        raise AppError(409, "duplicate_dataset", "This exact file has already been imported.")
    try:
        raw = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as e:
        raise AppError(422, "unreadable_csv", f"Could not read CSV: {e}")
    clean, counters, errors = validate(raw)
    if clean.empty:
        raise AppError(422, "no_valid_rows", "No valid rows found; nothing was imported.", {**counters, "errors_sample": errors})

    with conn:  # single transaction: all or nothing
        cur = conn.execute(
            """INSERT INTO dataset_sources(name, publisher, url, notes, file_name, file_sha256, imported_at, rows_read,
               rows_imported, rows_skipped_missing, rows_skipped_invalid, rows_skipped_duplicate, year_min, year_max)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (meta["name"], meta["publisher"], meta.get("url"), meta.get("notes"), path.name, digest,
             datetime.now(timezone.utc).isoformat(timespec="seconds"), counters["rows_read"], len(clean),
             counters["rows_skipped_missing"], counters["rows_skipped_invalid"], counters["rows_skipped_duplicate"],
             int(clean["year"].min()), int(clean["year"].max())))
        sid = cur.lastrowid
        for name in sorted(set(clean["region"]) - {""}):
            conn.execute("INSERT OR IGNORE INTO regions(name) VALUES (?)", (name,))
        regions = {r["name"]: r["id"] for r in conn.execute("SELECT id, name FROM regions")}
        for (iso, name, region), _ in clean.groupby(["country_code", "country_name", "region"]):
            conn.execute("INSERT OR IGNORE INTO countries(iso3, name, region_id) VALUES (?,?,?)", (iso, name, regions.get(region)))
            if region:  # fill region only if not already known
                conn.execute("UPDATE countries SET region_id=? WHERE iso3=? AND region_id IS NULL", (regions[region], iso))
        conn.executemany(
            "INSERT INTO population_records(country_iso3, indicator_code, year, value, source_id) VALUES (?,?,?,?,?)",
            [(r.country_code, r.indicator_code, int(r.year), float(r.value), sid) for r in clean.itertuples()])
    return {"source_id": sid, "dataset": meta["name"], **counters, "rows_imported": len(clean),
            "year_min": int(clean["year"].min()), "year_max": int(clean["year"].max()),
            "countries": int(clean["country_code"].nunique()), "errors_sample": errors}


def import_from_data_dir(conn, data_dir: Path, filename: str, max_mb: int, overrides: dict | None = None) -> dict:
    """Safe entry point: only plain *.csv file names inside data_dir (no paths, no traversal)."""
    if not re.fullmatch(r"[\w.\- ]+\.csv", filename or ""):
        raise AppError(422, "invalid_filename", "File name must be a plain .csv name located in the data directory.")
    path = (data_dir / filename).resolve()
    if path.parent != data_dir.resolve() or not path.is_file():
        raise AppError(404, "file_not_found", f"'{filename}' was not found in the data directory.")
    if path.stat().st_size > max_mb * 1024 * 1024:
        raise AppError(413, "file_too_large", f"File exceeds {max_mb} MB limit.")
    return import_csv(conn, path, read_meta(path, overrides or {}))
