# Deployment guide

This project has a Vite/React frontend and a FastAPI backend.

## Backend on Render

Create a Web Service connected to this GitHub repository.

- Root Directory: `backend`
- Runtime: Python 3
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health Check Path: `/api/health`

Set these variables in Render (never commit real secrets):

| Key | Value |
| --- | --- |
| `CORS_ORIGINS` | Your Vercel origin, e.g. `https://your-project.vercel.app` |
| `DATABASE_PATH` | `/var/data/population.db` with a persistent disk; otherwise `population.db` |
| `DATA_DIR` | `/var/data/data` with a persistent disk; otherwise `data` |
| `MODELS_DIR` | `/var/data/models` with a persistent disk; otherwise `models` |
| `MAX_IMPORT_MB` | `50` |
| `IMPORT_API_KEY` | Optional strong random secret for the protected import API |

### Storage warning

Render's default filesystem is ephemeral. SQLite data, downloaded CSVs, and trained model files can be lost on restart/redeploy. For persistent storage, attach a Render Persistent Disk mounted at `/var/data` and use the `/var/data/...` paths above. Persistent disks are available on paid Render services. A free deployment should be treated as a temporary demo, with data re-import/retraining potentially needed after filesystem loss.

The API creates its SQLite database/schema on startup, but it does not automatically download or import World Bank data.

## Prepare data and train models

Run these from the `backend` directory in an environment with internet access:

```bash
pip install -r requirements.txt
python scripts/fetch_worldbank.py
python -m app.cli import-all
python -m app.cli status
python -m app.ml.train
```

The downloader saves a CSV under `backend/data/`. The importer reads CSVs from the configured data directory. Training writes model artifacts and `metrics.json` to the configured models directory.

The root `.gitignore` excludes CSV datasets, SQLite databases, and generated model artifacts. Do not assume those files are included in GitHub. With a persistent Render disk, move/import the dataset and train the models in the deployed backend environment using an appropriate admin workflow, or use durable external storage.

## Frontend on Vercel

Import the same repository as a Vercel project.

- Root Directory: `frontend`
- Framework Preset: Vite
- Build Command: `npm run build`
- Output Directory: `dist`

Set:

| Key | Value |
| --- | --- |
| `VITE_API_URL` | Your Render URL ending in `/api`, e.g. `https://your-api.onrender.com/api` |

Redeploy Vercel after setting the variable. Then set Render's `CORS_ORIGINS` to the exact Vercel origin (scheme + hostname only; no `/api`) and redeploy Render.

## Verify

- Visit `https://YOUR-RENDER-SERVICE.onrender.com/api/health`. Expect `status: "ok"` and `database: "ok"`.
- Open the Vercel app and check browser Console/Network for failed API requests.
- Confirm dataset/country/record counts are non-zero after importing data.
- Confirm model endpoints report trained artifacts after training.

## Local environment files

Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env` as needed. Never commit real secrets or production credentials.
