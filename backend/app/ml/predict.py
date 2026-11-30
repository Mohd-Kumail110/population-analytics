"""Loads trained artifacts and produces forecasts. Models come only from the server's own models directory."""
import json
import joblib

from app.errors import AppError
from app.ml.models import forecast_linear, forecast_rf
from app.ml.train import FILES

_cache: dict = {}
NOT_TRAINED = "No trained models found. Train them on the imported data: cd backend && python -m app.ml.train"


def load_meta(models_dir):
    path = models_dir / "metrics.json"
    return json.loads(path.read_text()) if path.exists() else None


def _bundle(models_dir, model: str):
    path = models_dir / FILES[model]
    key = (str(path), path.stat().st_mtime_ns)  # reload automatically after retraining
    if key not in _cache:
        _cache.clear(); _cache[key] = joblib.load(path)
    return _cache[key]


def forecast(models_dir, country: str, horizon: int, models=("linear", "random_forest")) -> dict:
    meta = load_meta(models_dir)
    if meta is None:
        raise AppError(404, "models_not_trained", NOT_TRAINED)
    info = meta["per_country"].get(country)
    if info is None:
        raise AppError(404, "country_not_modeled", meta["countries_skipped"].get(country, "Country not found in the trained models."))
    out = {}
    for m in models:
        art = _bundle(models_dir, m)[country]
        if m == "linear":
            years, vals = forecast_linear(art["model"], art["last_year"], horizon)
        else:
            vals = forecast_rf(art["model"], art["last_pop"], art["last_growths"], horizon)
            years = range(art["last_year"] + 1, art["last_year"] + horizon + 1)
        out[m] = [{"year": int(y), "value": round(float(v))} for y, v in zip(years, vals)]
    return {"country": country, "name": info["name"], "last_observed_year": info["last_year"], "n_obs": info["n_obs"],
            "horizon": horizon, "forecasts": out, "metrics": {m: info[m] for m in models},
            "holdout_years": meta["holdout_years"], "trained_at": meta["trained_at"]}
