from fastapi import APIRouter, Depends
from app.db.database import get_db

router = APIRouter()


@router.get("/regions")
def regions(conn=Depends(get_db)):
    """Regions with their countries. Countries with no region are listed under region=null."""
    countries = [dict(r) for r in conn.execute(
        "SELECT c.iso3, c.name, r.name AS region FROM countries c LEFT JOIN regions r ON r.id=c.region_id ORDER BY c.name")]
    regs = [dict(r) for r in conn.execute(
        "SELECT r.id, r.name, COUNT(c.iso3) AS country_count FROM regions r LEFT JOIN countries c ON c.region_id=r.id GROUP BY r.id ORDER BY r.name")]
    return {"regions": regs, "countries": countries}
