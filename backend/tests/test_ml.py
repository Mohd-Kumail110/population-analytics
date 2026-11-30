"""ML tests use SYNTHETIC series with known shapes (not real statistics)."""
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.ml.evaluate import holdout_eval
from app.ml.train import train
from app.db.database import connect
from tests.conftest import HEADER

KEY = {"X-API-Key": "secret"}


def series_csv():
    rows = []
    for y in range(1960, 2024):
        rows.append(f"LIN,Linear Land,R,{y},SP.POP.TOTL,{1_000_000 + 10_000 * (y - 1960)}")      # exact straight line
        rows.append(f"EXP,Expo Land,R,{y},SP.POP.TOTL,{round(2_000_000 * 1.015 ** (y - 1960))}")  # 1.5 % growth / year
        if not 1985 <= y <= 1987:  # gap of 3 years: longest run is 1988-2023 (36 years)
            rows.append(f"GAP,Gap Land,R,{y},SP.POP.TOTL,{500_000 + 5_000 * (y - 1960)}")
        if y >= 2014:
            rows.append(f"SHT,Short Land,R,{y},SP.POP.TOTL,{100_000 + 1_000 * (y - 2014)}")
    return HEADER + "\n".join(rows) + "\n"


@pytest.fixture
def ml(env):
    s, data = env
    (data / "s.csv").write_text(series_csv()); (data / "s.csv.meta.json").write_text('{"publisher": "synthetic"}')
    c = TestClient(create_app(s))
    assert c.post("/api/datasets/import", json={"file": "s.csv"}, headers=KEY).status_code == 201
    return c, s


def test_not_trained_state(ml):
    c, _ = ml
    assert c.get("/api/models").json()["trained"] is False
    r = c.get("/api/predictions?country=LIN")
    assert r.status_code == 404 and r.json()["error"]["code"] == "models_not_trained"


def test_training_outputs_and_skips(ml):
    c, s = ml
    meta = train(connect(s.database_path), s.models_path)
    assert {p.name for p in s.models_path.iterdir()} == {"linear_regression.joblib", "random_forest.joblib", "metrics.json"}
    assert set(meta["per_country"]) == {"LIN", "EXP", "GAP"} and "SHT" in meta["countries_skipped"]
    assert meta["per_country"]["GAP"]["n_obs"] == 36  # longest consecutive run, gap not interpolated


def test_linear_is_exact_on_linear_data(ml):
    c, s = ml
    train(connect(s.database_path), s.models_path)
    r = c.get("/api/predictions?country=LIN&horizon=3").json()
    assert [p["value"] for p in r["forecasts"]["linear"]] == [1_000_000 + 10_000 * (y - 1960) for y in (2024, 2025, 2026)]
    assert r["metrics"]["linear"]["mae"] < 1e-3


def test_forecast_shapes_and_growth(ml):
    c, s = ml
    train(connect(s.database_path), s.models_path)
    r = c.get("/api/predictions?country=EXP&horizon=10").json()
    for m in ("linear", "random_forest"):
        v = [p["value"] for p in r["forecasts"][m]]
        assert len(v) == 10 and all(x > 0 for x in v) and v == sorted(v)
    assert r["forecasts"]["random_forest"][0]["year"] == 2024
    assert 0 < r["metrics"]["random_forest"]["mape"] < 5  # steady 1.5% growth is easy to learn


def test_no_leakage_from_holdout_years():
    years = np.arange(1990, 2024); pop = 1e6 * 1.01 ** (years - 1990)
    _, a = holdout_eval(years, pop, 8, return_preds=True)
    changed = pop.copy(); changed[-8:] *= 5  # corrupt ONLY the held-out years
    _, b = holdout_eval(years, changed, 8, return_preds=True)
    for m in a:
        assert np.allclose(a[m], b[m])  # predictions cannot depend on test data


def test_api_validation_and_unmodeled_country(ml):
    c, s = ml
    train(connect(s.database_path), s.models_path)
    assert c.get("/api/predictions?country=LIN&horizon=0").status_code == 422
    assert c.get("/api/predictions?country=LIN&horizon=51").status_code == 422
    assert c.get("/api/predictions?country=LIN&model=xgboost").status_code == 422
    r = c.get("/api/predictions?country=SHT")
    assert r.status_code == 404 and r.json()["error"]["code"] == "country_not_modeled" and "consecutive" in r.json()["error"]["message"]
    assert c.get("/api/predictions?country=ZZZ").status_code == 404


def test_models_summary_and_stale_flag(ml, env):
    c, s = ml
    train(connect(s.database_path), s.models_path)
    m = c.get("/api/models").json()
    assert m["trained"] and m["countries_modeled"] == 3 and m["stale"] is False and m["summary"]["linear"]["mape"] is not None
    assert len(c.get("/api/models/metrics").json()["rows"]) == 3
    (env[1] / "more.csv").write_text(HEADER + "NEW,New Land,R,2020,SP.POP.TOTL,5\n"); (env[1] / "more.csv.meta.json").write_text('{"publisher": "p"}')
    assert c.post("/api/datasets/import", json={"file": "more.csv"}, headers=KEY).status_code == 201
    assert c.get("/api/models").json()["stale"] is True  # new data imported after training


def test_training_refuses_empty_db_and_bad_config(env):
    s, _ = env
    from app.db.database import init_db
    from app.errors import AppError
    init_db(s.database_path)
    with pytest.raises(AppError) as e: train(connect(s.database_path), s.models_path)
    assert e.value.code == "no_trainable_data"
    with pytest.raises(AppError) as e: train(connect(s.database_path), s.models_path, holdout=10, min_years=12)
    assert e.value.code == "invalid_config"
