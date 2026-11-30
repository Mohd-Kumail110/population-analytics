-- Normalised schema: one row per fact, no duplicated names.
CREATE TABLE IF NOT EXISTS regions (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS countries (
    iso3      TEXT PRIMARY KEY CHECK (length(iso3) = 3),
    name      TEXT NOT NULL,
    region_id INTEGER REFERENCES regions(id)
);
-- Definitions of demographic indicators (seeded from app/core/indicators.py).
CREATE TABLE IF NOT EXISTS indicators (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    unit TEXT NOT NULL
);
-- One row per imported CSV file (metadata tracking + duplicate-file detection).
CREATE TABLE IF NOT EXISTS dataset_sources (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    publisher    TEXT NOT NULL,
    url          TEXT,
    notes        TEXT,
    file_name    TEXT NOT NULL,
    file_sha256  TEXT NOT NULL UNIQUE,
    imported_at  TEXT NOT NULL,
    rows_read    INTEGER NOT NULL,
    rows_imported INTEGER NOT NULL,
    rows_skipped_missing   INTEGER NOT NULL,
    rows_skipped_invalid   INTEGER NOT NULL,
    rows_skipped_duplicate INTEGER NOT NULL,
    year_min     INTEGER,
    year_max     INTEGER
);
-- Observed values. Never contains imputed numbers: missing stays missing (no row).
CREATE TABLE IF NOT EXISTS population_records (
    id             INTEGER PRIMARY KEY,
    country_iso3   TEXT    NOT NULL REFERENCES countries(iso3),
    indicator_code TEXT    NOT NULL REFERENCES indicators(code),
    year           INTEGER NOT NULL,
    value          REAL    NOT NULL,
    source_id      INTEGER NOT NULL REFERENCES dataset_sources(id) ON DELETE CASCADE,
    UNIQUE (country_iso3, indicator_code, year, source_id)
);
CREATE INDEX IF NOT EXISTS idx_pr_lookup ON population_records (indicator_code, year, country_iso3);
-- When several sources report the same country/indicator/year, the most recently imported wins.
CREATE VIEW IF NOT EXISTS latest_records AS
SELECT pr.* FROM population_records pr
WHERE pr.source_id = (SELECT MAX(p2.source_id) FROM population_records p2
                      WHERE p2.country_iso3 = pr.country_iso3 AND p2.indicator_code = pr.indicator_code AND p2.year = pr.year);
