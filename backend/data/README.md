# Data directory

Put dataset CSV files here. This folder ships **empty on purpose**: no population figures are bundled,
so nothing in the database can be mistaken for something that was not downloaded from an official source.

## Canonical CSV format (long format)
| column | required | example |
|---|---|---|
| country_code | yes | IND (ISO 3166-1 alpha-3) |
| country_name | yes | India |
| year | yes | 2020 |
| indicator_code | yes | SP.POP.TOTL (see `app/core/indicators.py`) |
| value | yes | 1396387127 |
| region | no | South Asia |

Optional sidecar `<file>.csv.meta.json`: `{"name": "...", "publisher": "...", "url": "...", "notes": "..."}` (publisher is required).

## Sources
- **World Bank**: `python scripts/fetch_worldbank.py` (writes CSV + sidecar here).
- **UN WPP**: download CSV from population.un.org/wpp, then `python scripts/convert_wpp.py <file> --release "WPP 2024"`.
- **Census of India**: no single machine-readable national file is bundled. Prepare a CSV in the format above
  (use a distinct `country_code`-style key only if you add state-level support later), keep the census table
  as provenance in the sidecar `notes`, then import.
