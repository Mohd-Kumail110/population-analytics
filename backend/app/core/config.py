"""Settings come from environment variables (optionally a .env file)."""
import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    database_path: Path
    data_dir: Path
    cors_origins: list = field(default_factory=list)
    import_api_key: str = ""
    max_import_mb: int = 50
    models_dir: Path | None = None

    @property
    def models_path(self) -> Path:
        return self.models_dir or self.database_path.parent / "models"


def load_settings() -> Settings:
    load_dotenv(BACKEND_DIR / ".env")
    def path(env, default):
        p = Path(os.getenv(env, default))
        return p if p.is_absolute() else BACKEND_DIR / p
    origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
    return Settings(
        database_path=path("DATABASE_PATH", "population.db"),
        data_dir=path("DATA_DIR", "data"),
        cors_origins=origins,
        import_api_key=os.getenv("IMPORT_API_KEY", ""),
        max_import_mb=int(os.getenv("MAX_IMPORT_MB", "50")),
        models_dir=path("MODELS_DIR", "models"),
    )
