"""TEST FIXTURES ONLY. The numbers below are synthetic values used to exercise code paths;
they are not real statistics and are never written to the real database."""
import pytest
from fastapi.testclient import TestClient
from app.core.config import Settings
from app.main import create_app

HEADER = "country_code,country_name,region,year,indicator_code,value\n"
GOOD = HEADER + "\n".join([
    "AAA,Testland A,Test Region 1,2019,SP.POP.TOTL,1000",
    "AAA,Testland A,Test Region 1,2020,SP.POP.TOTL,1100",
    "AAA,Testland A,Test Region 1,2020,SP.POP.GROW,10",
    "BBB,Testland B,Test Region 2,2020,SP.POP.TOTL,500",
    "BBB,Testland B,Test Region 2,2019,SP.POP.TOTL,",      # missing -> skipped, never filled
    "AAA,Testland A,Test Region 1,2020,SP.POP.TOTL,1100",  # duplicate -> skipped
    "CCC,Testland C,Test Region 2,2020,SP.POP.TOTL,abc",   # invalid number
    "DDD,Testland D,Test Region 2,2020,SP.URB.TOTL.IN.ZS,150",  # out of range
    "EEE,Testland E,Test Region 2,2020,NOT.A.CODE,5",      # unknown indicator
]) + "\n"


@pytest.fixture
def env(tmp_path):
    data = tmp_path / "data"; data.mkdir()
    s = Settings(database_path=tmp_path / "t.db", data_dir=data, cors_origins=["http://localhost:5173"], import_api_key="secret", max_import_mb=1)
    return s, data


@pytest.fixture
def client(env):
    return TestClient(create_app(env[0]))


@pytest.fixture
def loaded(env, client):
    s, data = env
    (data / "good.csv").write_text(GOOD)
    (data / "good.csv.meta.json").write_text('{"name": "Fixture", "publisher": "Test publisher"}')
    r = client.post("/api/datasets/import", json={"file": "good.csv"}, headers={"X-API-Key": "secret"})
    assert r.status_code == 201, r.text
    return client, r.json()
