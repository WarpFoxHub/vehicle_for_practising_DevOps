from fastapi.testclient import TestClient

from app.main import create_app


def make_client() -> TestClient:
    # Using TestClient as a context manager runs the app's startup/shutdown (lifespan).
    return TestClient(create_app())


def test_healthz():
    with make_client() as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readyz_is_503_during_startup_delay_then_200(monkeypatch):
    monkeypatch.setenv("STARTUP_DELAY_SECONDS", "30")
    with make_client() as client:
        assert client.get("/readyz").status_code == 503

        # Pretend the app started 31 seconds ago instead of sleeping in the test.
        client.app.state.started_at -= 31
        response = client.get("/readyz")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_version_reads_env_vars(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    monkeypatch.setenv("GIT_SHA", "abc1234")
    with make_client() as client:
        response = client.get("/version")
    assert response.json() == {"version": "1.2.3", "commit": "abc1234"}


def test_metrics_expose_password_check_counter():
    with make_client() as client:
        client.post("/check", json={"password": "qwerty"})
        text = client.get("/metrics").text
    assert 'password_checks_total{label="weak"}' in text
    assert 'http_requests_total{method="POST",path="/check",status="200"}' in text
