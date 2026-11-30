# Population Analytics Platform (Parts 1-3: dashboard, backend + real data, ML forecasting)

```
population-analytics/
├── backend/                 FastAPI + SQLite + Pandas
│   ├── app/
│   │   ├── main.py          app factory, CORS, routers
│   │   ├── errors.py        uniform JSON errors
│   │   ├── cli.py           python -m app.cli import|import-all|status
│   │   ├── core/            config.py (env vars), indicators.py (indicator registry)
│   │   ├── db/              schema.sql, database.py
│   │   ├── routers/         health, regions, population, compare, indicators, datasets
│   │   └── services/        importer.py (validation pipeline), queries.py (SQL)
│   ├── data/                put CSV datasets here (ships empty)
│   ├── app/ml/              data.py, models.py, evaluate.py, train.py, predict.py
│   ├── models/              trained .joblib files + metrics.json (created by training)
│   ├── scripts/             fetch_worldbank.py, convert_wpp.py
│   ├── tests/               23 tests: API, import, ML (synthetic fixtures only)
│   ├── requirements.txt  .env.example
└── frontend/                React dashboard (reads the API; public/geo/countries.geojson for the map)
```

## 1. Backend setup (Python 3.10+)
```
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # Windows: copy .env.example .env
```

## 2. Get the real data (needs internet)
```
python scripts/fetch_worldbank.py      # downloads World Bank indicators into data/ (+ .meta.json)
python -m app.cli import-all           # validates and stores every CSV in data/
python -m app.cli status
```
- **UN WPP:** download the CSV from https://population.un.org/wpp/downloads, put it in `data/`, then
  `python scripts/convert_wpp.py data/<file>.csv --release "WPP 2024"` (check `--help`; column names vary by release) and import again.
- **Census of India:** no ready machine-readable national file is bundled. Prepare a CSV in the canonical format (see `data/README.md`) and import it.
- Overlapping sources: the most recently imported source wins per country/indicator/year (view `latest_records`).

## 3. Train the models (Part 3)
```
python -m app.ml.train                       # needs imported data; ~20 s for ~200 countries
python -m app.ml.train --holdout 10          # optional: years held out for testing (default 8)
```
Run it again after importing new data (the dashboard warns when models are stale).

## 4. Run
```
# terminal 1
cd backend && uvicorn app.main:app --reload --port 8000     # docs: http://localhost:8000/docs
# terminal 2
cd frontend && npm install && npm run dev                   # http://localhost:5173
```

## 5. API
`GET /api/health` · `/api/regions` · `/api/population?countries=IND,CHN&indicators=SP.POP.TOTL&start_year=1990` (`&aggregate=sum`)
· `/api/compare?year=2020&countries=IND,CHN&indicators=SP.POP.TOTL,EN.POP.DNST` · `/api/indicators` · `/api/datasets`
· `/api/models` · `/api/models/metrics` · `/api/predictions?country=IND&horizon=10&model=both`
· `POST /api/datasets/import` (header `X-API-Key`; disabled unless `IMPORT_API_KEY` is set; only files inside `data/`).

## 6. Tests
```
cd backend && python -m pytest -v
```

**Windows PowerShell:** activate the venv with `.venv\Scripts\Activate.ps1` and copy the env file with `copy .env.example .env`.

## How the forecasting works (for the viva)
- **Data:** only observed total-population values; per country, the longest run of consecutive years is used. Gaps are never filled. Countries with fewer than 20 such years are skipped and listed.
- **Linear Regression:** population ~ year. Interpretable baseline.
- **Random Forest:** a forest cannot extrapolate raw population beyond values it saw, so it learns next-year *growth rate* from the previous 3 growth rates and forecasts recursively.
- **Evaluation:** time-based split. The last 8 observed years are held out (never random), models are fitted on the earlier years, and MAE, RMSE, R² and MAPE are computed on the held-out years. A test proves held-out values cannot influence predictions.
- **Final models** are refitted on all observed data and saved with joblib. Load only model files you trained yourself (joblib uses pickle).
- **Limits:** extrapolations of history, not official projections; no migration or policy effects; compare against UN WPP.
