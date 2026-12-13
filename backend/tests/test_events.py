from tests.conftest import event

def test_admin_creates_and_lists_upcoming_only(client, admin):
    assert client.post("/api/events", json=event(), headers=admin).status_code == 201
    client.post("/api/events", json=event("OLD", days=-1), headers=admin)
    codes = [e["code"] for e in client.get("/api/events", headers=admin).json()]
    assert codes == ["E1"]

def test_user_cannot_create(client, user):
    assert client.post("/api/events", json=event(), headers=user).status_code == 403

def test_duplicate_code_rejected_on_add_and_update(client, admin):
    client.post("/api/events", json=event(), headers=admin)
    assert client.post("/api/events", json=event(), headers=admin).status_code == 409
    other = client.post("/api/events", json=event("E2"), headers=admin).json()
    res = client.put(f"/api/events/{other['id']}", json=event("E1"), headers=admin)
    assert res.status_code == 409

def test_search_delete_and_add_seats(client, admin):
    eid = client.post("/api/events", json=event(), headers=admin).json()["id"]
    search = lambda q: client.get(f"/api/events/search?{q}", headers=admin).json()
    assert len(search("name=rock&venue=jai&category=concert&max_price=60000")) == 1
    assert search("min_price=60000") == []
    res = client.post(f"/api/events/{eid}/add-seats", json={"seats": 5}, headers=admin)
    assert res.json()["seats"] == 15
    assert client.delete(f"/api/events/{eid}", headers=admin).status_code == 204
