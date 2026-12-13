from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture
def app(tmp_path):
    return create_app(f"sqlite:///{tmp_path}/test.db")

@pytest.fixture
def client(app):
    return TestClient(app)

def login(client, email):
    body = {"email": email, "password": "secret123"}
    client.post("/api/auth/register", json=body)
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def user(client):
    return login(client, "user@example.com")

@pytest.fixture
def admin(app, client):
    headers = login(client, "admin@example.com")
    app.state.make_admin("admin@example.com")
    return headers

def event(code="E1", days=5, **extra):
    starts = datetime.now(timezone.utc) + timedelta(days=days)
    return {"code": code, "name": "Rock Night", "venue": "Jaipur", "category": "concert",
            "starts_at": starts.isoformat(), "price_paise": 50000, "seats": 10, **extra}
