"""Train + evaluate models for every country with enough data.   python -m app.ml.train [--holdout 8] [--min-years 20]"""
import argparse
import json
import sys
from datetime import datetime, timezone

import joblib
import numpy as np

from app.core.config import load_settings
from app.db.database import connect, init_db
from app.errors import AppError
from app.ml.data import fingerprint, load_series
from app.ml.evaluate import holdout_eval
from app.ml.models import LAGS, build_artifacts

FILES = {"linear": "linear_regression.joblib", "random_forest": "random_forest.joblib"}


def _median(vals):
    vals = [v for v in vals if v is not None]
    return float(np.median(vals)) if vals else None


def train(conn, models_dir, holdout: int = 8, min_years: int = 20) -> dict:
    if min_years < holdout + LAGS + 8:
        raise AppError(422, "invalid_config", f"min_years must be at least holdout + {LAGS + 8} = {holdout + LAGS + 8}.")
    series, skipped = load_series(conn, min_years)
    if not series:
        raise AppError(422, "no_trainable_data", "No country has enough consecutive years of population data. Import data first (see README).",
                       {"skipped": len(skipped)})
    models_dir.mkdir(parents=True, exist_ok=True)
    artifacts = {"linear": {}, "random_forest": {}}
    per_country = {}
    for iso, df in series.items():
        years, pop = df["year"].to_numpy(), df["value"].to_numpy(float)
        per_country[iso] = {"name": df["name"].iloc[0], "n_obs": len(df), "first_year": int(years[0]), "last_year": int(years[-1]),
                            **holdout_eval(years, pop, holdout)}
        art = build_artifacts(years, pop)  # final models use ALL observed data
        for m in artifacts:
            artifacts[m][iso] = art[m]
    summary = {m: {k: _median([c[m][k] for c in per_country.values()]) for k in ("mae", "rmse", "r2", "mape")} for m in artifacts}
    both = [c for c in per_country.values() if c["linear"]["mape"] is not None and c["random_forest"]["mape"] is not None]
    summary["random_forest_better_share"] = (sum(c["random_forest"]["mape"] < c["linear"]["mape"] for c in both) / len(both)) if both else None
    for m, fname in FILES.items():
        joblib.dump(artifacts[m], models_dir / fname, compress=3)
    meta = {"trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "holdout_years": holdout, "min_years": min_years,
            "fingerprint": fingerprint(conn), "countries_modeled": len(per_country), "countries_skipped": skipped,
            "summary": summary, "per_country": per_country}
    (models_dir / "metrics.json").write_text(json.dumps(meta, indent=1))  # written last: marks a complete training run
    return meta


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="app.ml.train")
    p.add_argument("--holdout", type=int, default=8, help="years held out for testing (default 8)")
    p.add_argument("--min-years", type=int, default=20, help="minimum consecutive observed years per country (default 20)")
    a = p.parse_args(argv)
    s = load_settings(); init_db(s.database_path); conn = connect(s.database_path)
    try:
        meta = train(conn, s.models_path, a.holdout, a.min_years)
    except AppError as e:
        print(f"ERROR [{e.code}]: {e.message}"); return 1
    sm = meta["summary"]
    print(f"Trained {meta['countries_modeled']} countries ({len(meta['countries_skipped'])} skipped) -> {s.models_path}")
    for m in ("linear", "random_forest"):
        print(f"  {m:14s} median MAPE {sm[m]['mape']:.2f}%  median MAE {sm[m]['mae']:,.0f}  median RMSE {sm[m]['rmse']:,.0f}  median R2 {sm[m]['r2']}")
    print(f"  Random Forest more accurate than Linear in {sm['random_forest_better_share']:.0%} of countries (holdout = last {a.holdout} years)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
