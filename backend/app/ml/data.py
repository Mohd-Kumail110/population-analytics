"""Builds modelling series from the database. Only observed values are used; gaps are never filled."""
import pandas as pd

POP = "SP.POP.TOTL"


def load_series(conn, min_years: int):
    """Returns ({iso3: DataFrame[year, value, name]}, {iso3: reason skipped}).
    For each country the longest run of CONSECUTIVE observed years is used (no interpolation across gaps)."""
    df = pd.read_sql_query(
        """SELECT l.country_iso3 AS iso3, c.name, l.year, l.value FROM latest_records l
           JOIN countries c ON c.iso3 = l.country_iso3 WHERE l.indicator_code = ? ORDER BY l.country_iso3, l.year""", conn, params=(POP,))
    usable, skipped = {}, {}
    for iso, g in df.groupby("iso3"):
        runs = (g["year"].diff() != 1).cumsum()
        best = max((r for _, r in g.groupby(runs)), key=len)
        if len(best) < min_years:
            skipped[iso] = f"only {len(best)} consecutive years of data (need {min_years})"
        elif (best["value"] <= 0).any():
            skipped[iso] = "non-positive population values"
        else:
            usable[iso] = best.reset_index(drop=True)
    return usable, skipped


def fingerprint(conn) -> str:
    """Cheap marker of the data a model was trained on; changes when new data is imported."""
    n, m = conn.execute("SELECT COUNT(*), COALESCE(MAX(source_id), 0) FROM population_records WHERE indicator_code = ?", (POP,)).fetchone()
    return f"{n}:{m}"
