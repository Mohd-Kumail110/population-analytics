from tests.conftest import HEADER


def test_health_empty_db(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["records"] == 0


def test_empty_endpoints_do_not_crash(client):
    assert client.get("/api/population").json()["rows"] == []
    assert client.get("/api/compare?year=2020").json()["rows"] == []
    assert client.get("/api/datasets").json()["datasets"] == []
    assert client.get("/api/regions").json()["countries"] == []


def test_import_report_counts(loaded):
    _, rep = loaded
    assert rep["rows_read"] == 9 and rep["rows_imported"] == 4
    assert rep["rows_skipped_missing"] == 1 and rep["rows_skipped_duplicate"] == 1 and rep["rows_skipped_invalid"] == 3
    assert (rep["year_min"], rep["year_max"]) == (2019, 2020)


def test_missing_value_is_never_filled(loaded):
    client, _ = loaded
    rows = client.get("/api/population?countries=BBB").json()["rows"]
    assert [(r["year"], r["value"]) for r in rows] == [(2020, 500.0)]  # 2019 absent, not interpolated


def test_population_filters_and_aggregate(loaded):
    client, _ = loaded
    r = client.get("/api/population?countries=AAA&indicators=SP.POP.TOTL,SP.POP.GROW&start_year=2020").json()
    assert {x["indicator"] for x in r["rows"]} == {"SP.POP.TOTL", "SP.POP.GROW"}
    agg = client.get("/api/population?aggregate=sum").json()["rows"]
    assert agg == [{"year": 2019, "value": 1000.0, "countries": 1}, {"year": 2020, "value": 1600.0, "countries": 2}]
    assert client.get("/api/population?aggregate=sum&indicators=SP.POP.GROW").status_code == 422


def test_compare_with_null_for_missing(loaded):
    client, _ = loaded
    rows = client.get("/api/compare?year=2020&indicators=SP.POP.TOTL,SP.POP.GROW").json()["rows"]
    by = {r["iso3"]: r for r in rows}
    assert by["AAA"]["values"] == {"SP.POP.TOTL": 1100.0, "SP.POP.GROW": 10.0}
    assert by["BBB"]["values"]["SP.POP.GROW"] is None and by["AAA"]["region"] == "Test Region 1"


def test_regions_indicators_datasets(loaded):
    client, _ = loaded
    assert {r["name"] for r in client.get("/api/regions").json()["regions"]} == {"Test Region 1", "Test Region 2"}
    pop = next(i for i in client.get("/api/indicators").json()["indicators"] if i["code"] == "SP.POP.TOTL")
    assert pop["records"] == 3 and pop["countries"] == 2
    ds = client.get("/api/datasets").json()["datasets"][0]
    assert ds["publisher"] == "Test publisher" and ds["rows_imported"] == 4 and ds["countries"] == 2


def test_reimport_same_file_is_rejected(loaded):
    client, _ = loaded
    r = client.post("/api/datasets/import", json={"file": "good.csv"}, headers={"X-API-Key": "secret"})
    assert r.status_code == 409 and r.json()["error"]["code"] == "duplicate_dataset"


def test_import_requires_key(env, client):
    _, data = env
    (data / "a.csv").write_text(HEADER + "AAA,A,,2020,SP.POP.TOTL,1\n")
    assert client.post("/api/datasets/import", json={"file": "a.csv"}).status_code == 401
    assert client.post("/api/datasets/import", json={"file": "a.csv"}, headers={"X-API-Key": "wrong"}).status_code == 401


def test_import_disabled_without_configured_key(env):
    from dataclasses import replace
    from fastapi.testclient import TestClient
    from app.main import create_app
    c = TestClient(create_app(replace(env[0], import_api_key="")))
    assert c.post("/api/datasets/import", json={"file": "a.csv"}, headers={"X-API-Key": "x"}).status_code == 403


def test_path_traversal_and_bad_names_blocked(client):
    for name in ["../secret.csv", "/etc/passwd", "sub/x.csv", "a.txt"]:
        r = client.post("/api/datasets/import", json={"file": name}, headers={"X-API-Key": "secret"})
        assert r.status_code == 422, name


def test_missing_columns_and_missing_publisher(env, client):
    _, data = env
    (data / "bad.csv").write_text("country_code,year\nAAA,2020\n")
    r = client.post("/api/datasets/import", json={"file": "bad.csv", "publisher": "p"}, headers={"X-API-Key": "secret"})
    assert r.status_code == 422 and r.json()["error"]["code"] == "missing_columns"
    (data / "nopub.csv").write_text(HEADER + "AAA,A,,2020,SP.POP.TOTL,1\n")
    r = client.post("/api/datasets/import", json={"file": "nopub.csv"}, headers={"X-API-Key": "secret"})
    assert r.json()["error"]["code"] == "missing_metadata"


def test_nothing_valid_imports_nothing(env, client):
    _, data = env
    (data / "junk.csv").write_text(HEADER + "AAA,A,,2020,SP.POP.TOTL,abc\n")
    r = client.post("/api/datasets/import", json={"file": "junk.csv", "publisher": "p"}, headers={"X-API-Key": "secret"})
    assert r.status_code == 422 and client.get("/api/health").json()["datasets"] == 0


def test_bad_parameters(client):
    assert client.get("/api/population?indicators=FAKE.CODE").status_code == 404
    assert client.get("/api/population?start_year=2020&end_year=2010").status_code == 422
    assert client.get("/api/compare").status_code == 422
    assert client.get("/api/compare?year=abc").json()["error"]["code"] == "invalid_request"


def test_cors_headers(client):
    r = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"
    r = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in r.headers
