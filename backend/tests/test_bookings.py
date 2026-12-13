import pytest
from tests.conftest import event, login

def add(client, admin, **kw):
    return client.post("/api/events", json=event(**kw), headers=admin).json()["id"]

def book(client, headers, eid, tickets):
    return client.post(f"/api/events/{eid}/book", json={"tickets": tickets}, headers=headers)

def seats(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats"]

def test_booking_records_total_and_reduces_seats(client, admin, user):
    res = book(client, user, add(client, admin), 2)
    assert res.status_code == 201
    assert res.json()["total_paise"] == 100000 and res.json()["status"] == "confirmed"
    assert seats(client, user) == 8
    assert len(client.get("/api/bookings/me", headers=user).json()) == 1

@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", 11])
def test_invalid_ticket_count_keeps_seats(client, admin, user, tickets):
    assert book(client, user, add(client, admin), tickets).status_code in (409, 422)
    assert seats(client, user) == 10

def test_past_event_cannot_be_booked(client, admin, user):
    assert book(client, user, add(client, admin, days=-1), 1).status_code == 409

def test_cancel_once_by_owner_only(client, admin, user):
    bid = book(client, user, add(client, admin), 3).json()["id"]
    url = f"/api/bookings/{bid}/cancel"
    assert client.post(url, headers=login(client, "b@example.com")).status_code == 403
    assert client.post(url, headers=user).json()["status"] == "cancelled"
    assert client.post(url, headers=user).status_code == 409
    assert seats(client, user) == 10

def test_cannot_cancel_after_start(client, admin, user):
    eid = add(client, admin)
    bid = book(client, user, eid, 1).json()["id"]
    client.put(f"/api/events/{eid}", json=event(days=-1), headers=admin)
    assert client.post(f"/api/bookings/{bid}/cancel", headers=user).status_code == 409

def test_booking_shows_that_its_event_was_deleted(client, admin, user):
    eid = add(client, admin)
    book(client, user, eid, 1)
    client.delete(f"/api/events/{eid}", headers=admin)
    assert client.get("/api/bookings/me", headers=user).json()[0]["event"]["deleted"] is True
