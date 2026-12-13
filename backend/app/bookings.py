from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_serializer
from sqlalchemy import select, update
from app.events import EventOut, find_event
from app.models import Booking, Event, User, utcnow
from app.security import current_user, get_db

router = APIRouter(prefix="/api")

class Tickets(BaseModel):
    tickets: StrictInt = Field(ge=1)

class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tickets: int
    total_paise: int
    booked_at: datetime
    status: str
    event: EventOut

    @field_serializer("booked_at")
    def as_utc(self, value: datetime) -> str:
        return value.isoformat() + "Z"

@router.post("/events/{event_id}/book", status_code=201, response_model=BookingOut)
def book(event_id: int, body: Tickets, user: User = Depends(current_user), db=Depends(get_db)):
    event = find_event(db, event_id)
    if event.starts_at <= utcnow():
        raise HTTPException(409, "Event has already started")
    # Check and decrement in one statement so concurrent requests cannot oversell.
    taken = db.execute(update(Event)
        .where(Event.id == event_id, Event.seats >= body.tickets)
        .values(seats=Event.seats - body.tickets))
    if not taken.rowcount:
        raise HTTPException(409, "Not enough seats available")
    booking = Booking(user_id=user.id, event=event, tickets=body.tickets,
                      total_paise=event.price_paise * body.tickets)
    db.add(booking)
    db.commit()
    return booking

@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(current_user), db=Depends(get_db)):
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc())
    return db.scalars(query).all()

@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(booking_id: int, user: User = Depends(current_user), db=Depends(get_db)):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(403, "Not your booking")
    if booking.event.deleted or booking.event.starts_at <= utcnow():
        raise HTTPException(409, "Booking can no longer be cancelled")
    changed = db.execute(update(Booking)
        .where(Booking.id == booking_id, Booking.status == "confirmed")
        .values(status="cancelled"))
    if not changed.rowcount:
        raise HTTPException(409, "Booking already cancelled")
    db.execute(update(Event).where(Event.id == booking.event_id)
        .values(seats=Event.seats + booking.tickets))
    db.commit()
    return booking
