from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt, field_serializer
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from app.models import Event, utcnow
from app.security import admin_user, current_user, get_db

router = APIRouter(prefix="/api/events", dependencies=[Depends(current_user)])
ADMIN = [Depends(admin_user)]

def to_utc(value: datetime) -> datetime:
    return value.astimezone(timezone.utc).replace(tzinfo=None)

class EventIn(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    category: str = Field(min_length=1)
    starts_at: AwareDatetime
    price_paise: StrictInt = Field(ge=0)
    seats: StrictInt = Field(ge=0)

    def columns(self) -> dict:
        return {**self.model_dump(), "starts_at": to_utc(self.starts_at)}

class EventOut(EventIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    deleted: bool = False
    starts_at: datetime

    @field_serializer("starts_at")
    def as_utc(self, value: datetime) -> str:
        return value.isoformat() + "Z"

class Seats(BaseModel):
    seats: StrictInt = Field(ge=1)

def find_event(db, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if not event or event.deleted:
        raise HTTPException(404, "Event not found")
    return event

def save(db, event: Event) -> Event:
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Event code already exists")
    return event

def upcoming():
    return select(Event).where(Event.starts_at > utcnow(), ~Event.deleted).order_by(Event.starts_at)

@router.post("", status_code=201, response_model=EventOut, dependencies=ADMIN)
def create(body: EventIn, db=Depends(get_db)):
    event = Event(**body.columns())
    db.add(event)
    return save(db, event)

@router.get("", response_model=list[EventOut])
def list_events(db=Depends(get_db)):
    return db.scalars(upcoming()).all()

@router.get("/search", response_model=list[EventOut])
def search(name: str | None = None, venue: str | None = None, category: str | None = None,
           date_from: AwareDatetime | None = None, date_to: AwareDatetime | None = None,
           min_price: int | None = None, max_price: int | None = None, db=Depends(get_db)):
    filters = [
        name and Event.name.icontains(name, autoescape=True),
        venue and Event.venue.icontains(venue, autoescape=True),
        category and Event.category.ilike(category),
        date_from and Event.starts_at >= to_utc(date_from),
        date_to and Event.starts_at <= to_utc(date_to),
        Event.price_paise >= min_price if min_price is not None else None,
        Event.price_paise <= max_price if max_price is not None else None,
    ]
    return db.scalars(upcoming().where(*[f for f in filters if f is not None and f != ""])).all()

@router.put("/{event_id}", response_model=EventOut, dependencies=ADMIN)
def replace(event_id: int, body: EventIn, db=Depends(get_db)):
    event = find_event(db, event_id)
    for key, value in body.columns().items():
        setattr(event, key, value)
    return save(db, event)

@router.delete("/{event_id}", status_code=204, dependencies=ADMIN)
def delete(event_id: int, db=Depends(get_db)):
    # Soft delete, so existing booking records keep their event.
    find_event(db, event_id).deleted = True
    db.commit()

@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=ADMIN)
def add_seats(event_id: int, body: Seats, db=Depends(get_db)):
    event = find_event(db, event_id)
    db.execute(update(Event).where(Event.id == event_id).values(seats=Event.seats + body.seats))
    db.commit()
    return event
