from fastapi import APIRouter, Depends
from app.db.database import get_db

router = APIRouter()


@router.get("/health")
def health(conn=Depends(get_db)):
    """Liveness + a cheap database check."""
    c = lambda t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    return {"status": "ok", "database": "ok", "datasets": c("dataset_sources"), "countries": c("countries"), "records": c("population_records")}
