import secrets
from typing import Optional
from fastapi import APIRouter, Depends, Header, Request
from pydantic import BaseModel
from app.db.database import get_db
from app.errors import AppError
from app.services.importer import import_from_data_dir

router = APIRouter()


@router.get("/datasets")
def datasets(conn=Depends(get_db)):
    """Imported datasets with provenance, coverage and record counts."""
    out = []
    for s in conn.execute("SELECT * FROM dataset_sources ORDER BY id DESC"):
        d = dict(s)
        d["indicators"] = [r[0] for r in conn.execute("SELECT DISTINCT indicator_code FROM population_records WHERE source_id=? ORDER BY 1", (s["id"],))]
        d["countries"] = conn.execute("SELECT COUNT(DISTINCT country_iso3) FROM population_records WHERE source_id=?", (s["id"],)).fetchone()[0]
        out.append(d)
    return {"datasets": out}


class ImportRequest(BaseModel):
    file: str
    name: Optional[str] = None
    publisher: Optional[str] = None
    url: Optional[str] = None
    notes: Optional[str] = None


@router.post("/datasets/import", status_code=201)
def import_dataset(body: ImportRequest, request: Request, conn=Depends(get_db), x_api_key: Optional[str] = Header(None)):
    """Import a CSV that already sits in the server's data directory. Protected by X-API-Key (disabled if no key configured)."""
    s = request.app.state.settings
    if not s.import_api_key:
        raise AppError(403, "import_disabled", "Import endpoint is disabled. Set IMPORT_API_KEY, or use the CLI: python -m app.cli import <file>.")
    if not x_api_key or not secrets.compare_digest(x_api_key, s.import_api_key):
        raise AppError(401, "unauthorized", "Missing or invalid X-API-Key header.")
    return import_from_data_dir(conn, s.data_dir, body.file, s.max_import_mb,
                                {"name": body.name, "publisher": body.publisher, "url": body.url, "notes": body.notes})
