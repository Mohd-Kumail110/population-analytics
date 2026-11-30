from typing import Optional
from fastapi import APIRouter, Depends, Query
from app.db.database import get_db
from app.services import queries as q

router = APIRouter()


@router.get("/compare")
def compare(year: int = Query(..., ge=1800, le=2200), countries: Optional[str] = None,
            indicators: str = "SP.POP.TOTL", conn=Depends(get_db)):
    """Values for one year across countries (all countries if none given). Null = no data for that country/year."""
    inds = q.check_indicators(q.split(indicators))
    rows = q.compare(conn, year, [c.upper() for c in q.split(countries)], inds)
    return {"year": year, "indicators": inds, "count": len(rows), "rows": rows}
