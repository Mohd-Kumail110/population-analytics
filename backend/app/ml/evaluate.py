"""Time-based evaluation. The last `holdout` years are NEVER seen during fitting (no random split, no leakage)."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from app.ml.models import fit_linear, fit_rf, forecast_linear, forecast_rf, growth


def _num(x):
    return None if x is None or not np.isfinite(x) else float(x)


def metrics(actual, pred) -> dict:
    actual, pred = np.asarray(actual, float), np.asarray(pred, float)
    return {"mae": _num(mean_absolute_error(actual, pred)),
            "rmse": _num(np.sqrt(mean_squared_error(actual, pred))),
            "r2": _num(r2_score(actual, pred)) if len(set(actual)) > 1 else None,
            "mape": _num(np.mean(np.abs((actual - pred) / actual)) * 100)}


def holdout_eval(years, pop, holdout: int, return_preds: bool = False):
    ytr, ptr, pte = years[:-holdout], pop[:-holdout], pop[-holdout:]
    _, p_lin = forecast_linear(fit_linear(ytr, ptr), int(ytr[-1]), holdout)
    p_rf = forecast_rf(fit_rf(ptr), ptr[-1], growth(ptr), holdout)
    out = {"linear": metrics(pte, p_lin), "random_forest": metrics(pte, p_rf)}
    return (out, {"linear": p_lin, "random_forest": p_rf}) if return_preds else out
