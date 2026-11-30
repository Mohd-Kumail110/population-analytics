"""Convert a UN World Population Prospects CSV into the canonical import format.

Download the WPP 'Demographic Indicators' CSV manually from https://population.un.org/wpp/downloads
and save it in backend/data/. Column names differ between WPP releases, so they are configurable:

    python scripts/convert_wpp.py data/WPP_file.csv --release "WPP 2024" \
        --iso ISO3_code --name Location --year Time --pop TPopulation1Jul --pop-multiplier 1000 \
        --density PopDensity --growth PopGrowthRate --loctype LocTypeName --country-type Country/Area

The script stops with a clear message if a column is not found. It never guesses values.
"""
import argparse, json, sys
from pathlib import Path
import pandas as pd

p = argparse.ArgumentParser()
p.add_argument("file"); p.add_argument("--release", required=True)
p.add_argument("--iso", default="ISO3_code"); p.add_argument("--name", default="Location"); p.add_argument("--year", default="Time")
p.add_argument("--pop", default="TPopulation1Jul"); p.add_argument("--pop-multiplier", type=float, default=1000.0, help="WPP reports thousands")
p.add_argument("--density", default="PopDensity"); p.add_argument("--growth", default="PopGrowthRate")
p.add_argument("--loctype", default="LocTypeName"); p.add_argument("--country-type", default="Country/Area")
p.add_argument("--variant", default="Variant"); p.add_argument("--variant-value", default="Medium", help="projection variant to keep")
p.add_argument("--max-year", type=int, default=None, help="e.g. last observed year to exclude projections")
a = p.parse_args()

df = pd.read_csv(a.file, low_memory=False)
need = [a.iso, a.name, a.year, a.pop, a.density, a.growth]
missing = [c for c in need if c not in df.columns]
if missing:
    sys.exit(f"Columns not found: {missing}\nAvailable: {list(df.columns)}\nPass the right names with --iso/--name/--year/--pop/...")
if a.loctype in df.columns:
    df = df[df[a.loctype] == a.country_type]
if a.variant in df.columns:
    df = df[df[a.variant] == a.variant_value]
if a.max_year:
    df = df[df[a.year] <= a.max_year]
df = df[df[a.iso].notna()]
parts = []
for col, code, mult in [(a.pop, "SP.POP.TOTL", a.pop_multiplier), (a.density, "EN.POP.DNST", 1), (a.growth, "SP.POP.GROW", 1)]:
    parts.append(pd.DataFrame({"country_code": df[a.iso], "country_name": df[a.name], "region": "", "year": df[a.year],
                               "indicator_code": code, "value": pd.to_numeric(df[col], errors="coerce") * mult}))
out = pd.concat(parts)
dest = Path(a.file).with_name(f"un_wpp_canonical_{a.release.replace(' ', '_')}.csv")
out.to_csv(dest, index=False)
dest.with_name(dest.name + ".meta.json").write_text(json.dumps({
    "name": f"UN {a.release} (variant: {a.variant_value})", "publisher": "United Nations, Department of Economic and Social Affairs, Population Division",
    "url": "https://population.un.org/wpp/", "notes": "Converted by scripts/convert_wpp.py; years may include projections."}, indent=2))
print(f"Wrote {len(out)} rows to {dest}")
