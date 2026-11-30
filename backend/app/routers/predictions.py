from fastapi import APIRouter, Query, Request
from app.ml import predict

router = APIRouter()


@router.get("/predictions")
def predictions(request: Request, country: str = Query(..., min_length=3, max_length=3), horizon: int = Query(10, ge=1, le=50),
                model: str = Query("both", pattern="^(both|linear|random_forest)$")):
    """Forecast for one country from the trained models. Statistical extrapolation of imported history, not an official projection."""
    models = ("linear", "random_forest") if model == "both" else (model,)
    return predict.forecast(request.app.state.settings.models_path, country.upper(), horizon, models)
