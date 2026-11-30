from fastapi import APIRouter, Depends
from app.db.database import get_db

router = APIRouter()


@router.get("/indicators")
def indicators(conn=Depends(get_db)):
    """Indicator definitions plus how much data is loaded for each."""
    rows = conn.execute("""SELECT i.code, i.name, i.unit, COUNT(l.value) AS records, MIN(l.year) AS year_min,
                                  MAX(l.year) AS year_max, COUNT(DISTINCT l.country_iso3) AS countries
                           FROM indicators i LEFT JOIN latest_records l ON l.indicator_code = i.code
                           GROUP BY i.code ORDER BY i.code""")
    return {"indicators": [dict(r) for r in rows]}
