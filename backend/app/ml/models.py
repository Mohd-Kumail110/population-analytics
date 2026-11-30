"""The two forecasting models.

Linear Regression  : population ~ year. Interpretable baseline; extrapolates a straight line.
Random Forest      : a tree ensemble cannot extrapolate raw population (it can never predict above values
                     seen in training), so it learns the next year's GROWTH RATE from the previous 3 growth rates
                     and forecasts recursively: pop(t+1) = pop(t) * (1 + predicted growth).
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

LAGS = 3


def growth(pop: np.ndarray) -> np.ndarray:
    return pop[1:] / pop[:-1] - 1


def fit_linear(years: np.ndarray, pop: np.ndarray) -> LinearRegression:
    return LinearRegression().fit(years.reshape(-1, 1), pop)


def forecast_linear(model, last_year: int, horizon: int):
    years = np.arange(last_year + 1, last_year + horizon + 1)
    return years, np.maximum(model.predict(years.reshape(-1, 1)), 0.0)  # population cannot be negative


def fit_rf(pop: np.ndarray, seed: int = 42) -> RandomForestRegressor:
    g = growth(pop)
    X = np.array([g[i:i + LAGS] for i in range(len(g) - LAGS)])
    y = g[LAGS:]
    return RandomForestRegressor(n_estimators=50, max_depth=4, min_samples_leaf=3, random_state=seed).fit(X, y)


def forecast_rf(model, last_pop: float, last_growths, horizon: int) -> np.ndarray:
    hist, p, out = list(last_growths[-LAGS:]), float(last_pop), []
    for _ in range(horizon):
        g = float(model.predict([hist[-LAGS:]])[0])
        p *= 1 + g
        out.append(p)
        hist.append(g)
    return np.array(out)


def build_artifacts(years: np.ndarray, pop: np.ndarray) -> dict:
    """Fit both models on a full series; the artifact holds everything needed to forecast without the database."""
    base = {"last_year": int(years[-1]), "last_pop": float(pop[-1]), "first_year": int(years[0]), "n_obs": int(len(pop))}
    return {"linear": {**base, "model": fit_linear(years, pop)},
            "random_forest": {**base, "model": fit_rf(pop), "last_growths": [float(x) for x in growth(pop)[-LAGS:]]}}
