from fastapi import APIRouter, Depends, Request
from app.db.database import get_db
from app.ml.data import fingerprint
from app.ml.predict import load_meta

router = APIRouter()

DESCRIPTIONS = {
    "linear": "Linear Regression: population ~ year (interpretable baseline, straight-line trend).",
    "random_forest": "Random Forest: learns next-year growth rate from the previous 3 growth rates, forecasts recursively.",
}


@router.get("/models")
def models(request: Request, conn=Depends(get_db)):
    """Training status, evaluation summary and whether the models are stale (data imported after training)."""
    meta = load_meta(request.app.state.settings.models_path)
    if meta is None:
        return {"trained": False, "models": DESCRIPTIONS}
    return {"trained": True, "models": DESCRIPTIONS, "trained_at": meta["trained_at"], "holdout_years": meta["holdout_years"],
            "min_years": meta["min_years"], "countries_modeled": meta["countries_modeled"],
            "countries_skipped": len(meta["countries_skipped"]), "summary": meta["summary"],
            "stale": meta["fingerprint"] != fingerprint(conn)}


@router.get("/models/metrics")
def model_metrics(request: Request):
    """Per-country holdout metrics for both models."""
    meta = load_meta(request.app.state.settings.models_path)
    rows = [] if meta is None else [{"country": iso, **v} for iso, v in meta["per_country"].items()]
    return {"trained": meta is not None, "holdout_years": meta and meta["holdout_years"], "count": len(rows), "rows": rows}
