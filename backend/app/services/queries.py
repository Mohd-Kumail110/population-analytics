"""Read-side business logic. Routers stay thin; SQL lives here."""
from app.core.indicators import INDICATORS
from app.errors import AppError

MAX_ROWS = 60000


def split(value: str | None) -> list[str]:
    return [v.strip().upper() if v.strip().isalpha() else v.strip() for v in (value or "").split(",") if v.strip()]


def check_indicators(codes: list[str]) -> list[str]:
    codes = [c.upper() for c in codes]
    unknown = [c for c in codes if c not in INDICATORS]
    if unknown:
        raise AppError(404, "unknown_indicator", f"Unknown indicator(s): {unknown}", {"known": list(INDICATORS)})
    return codes


def population_rows(conn, countries, indicators, start, end):
    sql = ["SELECT country_iso3 AS country, indicator_code AS indicator, year, value, source_id FROM latest_records WHERE 1=1"]
    args = []
    if countries:
        sql.append(f"AND country_iso3 IN ({','.join('?' * len(countries))})"); args += countries
    sql.append(f"AND indicator_code IN ({','.join('?' * len(indicators))})"); args += indicators
    if start is not None: sql.append("AND year >= ?"); args.append(start)
    if end is not None: sql.append("AND year <= ?"); args.append(end)
    sql.append("ORDER BY country_iso3, indicator_code, year LIMIT ?"); args.append(MAX_ROWS + 1)
    rows = [dict(r) for r in conn.execute(" ".join(sql), args)]
    if len(rows) > MAX_ROWS:
        raise AppError(413, "too_many_rows", f"Result exceeds {MAX_ROWS} rows; narrow countries, indicators or years.")
    return rows


def aggregate_sum(conn, indicator, start, end):
    if not INDICATORS[indicator]["additive"]:
        raise AppError(422, "not_additive", f"{indicator} cannot be summed across countries (it is a rate or ratio).")
    sql = "SELECT year, SUM(value) AS value, COUNT(*) AS countries FROM latest_records WHERE indicator_code=?"
    args = [indicator]
    if start is not None: sql += " AND year >= ?"; args.append(start)
    if end is not None: sql += " AND year <= ?"; args.append(end)
    return [dict(r) for r in conn.execute(sql + " GROUP BY year ORDER BY year", args)]


def compare(conn, year, countries, indicators):
    sql = """SELECT l.country_iso3 AS iso3, c.name, r.name AS region, l.indicator_code, l.value
             FROM latest_records l JOIN countries c ON c.iso3 = l.country_iso3 LEFT JOIN regions r ON r.id = c.region_id
             WHERE l.year = ?"""
    args = [year]
    sql += f" AND l.indicator_code IN ({','.join('?' * len(indicators))})"; args += indicators
    if countries:
        sql += f" AND l.country_iso3 IN ({','.join('?' * len(countries))})"; args += countries
    out = {}
    for r in conn.execute(sql, args):
        row = out.setdefault(r["iso3"], {"iso3": r["iso3"], "name": r["name"], "region": r["region"], "values": {i: None for i in indicators}})
        row["values"][r["indicator_code"]] = r["value"]
    return sorted(out.values(), key=lambda x: x["name"])
