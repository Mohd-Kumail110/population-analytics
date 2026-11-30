from typing import Optional
from fastapi import APIRouter, Depends, Query
from app.db.database import get_db
from app.errors import AppError
from app.services import queries as q

router = APIRouter()


@router.get("/population")
def population(countries: Optional[str] = Query(None, description="Comma-separated ISO3 codes; omit for all"),
               indicators: str = Query("SP.POP.TOTL", description="Comma-separated indicator codes"),
               start_year: Optional[int] = None, end_year: Optional[int] = None,
               aggregate: Optional[str] = Query(None, pattern="^sum$", description="'sum' = total across countries (additive indicators only)"),
               conn=Depends(get_db)):
    """Historical values (time series). Missing years are simply absent: nothing is interpolated."""
    inds = q.check_indicators(q.split(indicators))
    if start_year and end_year and start_year > end_year:
        raise AppError(422, "invalid_range", "start_year must be <= end_year.")
    if aggregate:
        if len(inds) != 1:
            raise AppError(422, "invalid_request", "aggregate=sum needs exactly one indicator.")
        rows = q.aggregate_sum(conn, inds[0], start_year, end_year)
        return {"indicators": inds, "aggregate": "sum", "count": len(rows), "rows": rows}
    rows = q.population_rows(conn, [c.upper() for c in q.split(countries)], inds, start_year, end_year)
    return {"indicators": inds, "count": len(rows), "rows": rows}
