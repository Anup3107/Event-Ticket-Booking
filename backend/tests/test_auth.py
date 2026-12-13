from tests.conftest import login

def test_register_then_login(client):
    assert login(client, "a@example.com")["Authorization"]

def test_duplicate_email_rejected(client):
    body = {"email": "a@example.com", "password": "secret123"}
    client.post("/api/auth/register", json=body)
    assert client.post("/api/auth/register", json=body).status_code == 409

def test_wrong_password_rejected(client):
    login(client, "a@example.com")
    body = {"email": "a@example.com", "password": "wrongpass1"}
    assert client.post("/api/auth/login", json=body).status_code == 401
