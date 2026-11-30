"""Download World Bank Open Data indicators and write ONE canonical CSV into backend/data/.

Run on a machine with internet access:   python scripts/fetch_worldbank.py
Uses only the standard library. Aggregates (World, income groups, regions) are excluded so totals never double count.
Empty World Bank values stay empty and are skipped by the importer (nothing is invented).
"""
import csv, json, sys, time, urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core.indicators import INDICATORS  # noqa: E402

API = "https://api.worldbank.org/v2"
OUT = Path(__file__).resolve().parents[1] / "data"


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # network errors: retry, then fail loudly
            if i == tries - 1:
                sys.exit(f"ERROR: could not reach World Bank API ({url}): {e}")
            time.sleep(2 * (i + 1))


def paged(url):
    page, out = 1, []
    while True:
        data = get(f"{url}&page={page}")
        if not isinstance(data, list) or len(data) < 2 or data[1] is None:
            sys.exit(f"ERROR: unexpected response from {url}: {str(data)[:200]}")
        out += data[1]
        if page >= data[0]["pages"]:
            return out
        page += 1


def main():
    countries = {c["id"]: (c["name"], c["region"]["value"]) for c in paged(f"{API}/country?format=json&per_page=400")
                 if c["region"]["id"] != "NA"}  # region id "NA" marks aggregates
    print(f"{len(countries)} countries (aggregates excluded)")
    stamp = date.today().isoformat()
    path = OUT / f"worldbank_population_{stamp}.csv"
    n = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country_code", "country_name", "region", "year", "indicator_code", "value"])
        for code in INDICATORS:
            rows = paged(f"{API}/country/all/indicator/{code}?format=json&per_page=20000")
            for r in rows:
                iso = r["countryiso3code"]
                if iso in countries and r["value"] is not None:
                    w.writerow([iso, countries[iso][0], countries[iso][1], r["date"], code, r["value"]]); n += 1
            print(f"{code}: done")
    meta = {"name": f"World Bank WDI download {stamp}", "publisher": "World Bank Open Data (CC BY 4.0)",
            "url": "https://data.worldbank.org/", "notes": f"Indicators: {', '.join(INDICATORS)}. Downloaded {stamp} via World Bank API v2."}
    Path(str(path) + ".meta.json").write_text(json.dumps(meta, indent=2))
    print(f"Wrote {n} rows to {path}\nNext: python -m app.cli import {path.name}")


if __name__ == "__main__":
    main()
