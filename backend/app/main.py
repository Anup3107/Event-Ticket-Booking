import os
from fastapi import FastAPI
from sqlalchemy import create_engine, update
from sqlalchemy.orm import sessionmaker
from app import auth, bookings, events
from app.models import Base, User

def create_app(db_url: str | None = None) -> FastAPI:
    db_url = db_url or os.getenv("DATABASE_URL", "sqlite:///tickets.db")
    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    app = FastAPI(title="Event Ticket Booking")
    app.state.sessions = sessionmaker(engine)

    def make_admin(email: str) -> int:
        with app.state.sessions.begin() as db:
            return db.execute(update(User).where(User.email == email).values(is_admin=True)).rowcount

    app.state.make_admin = make_admin
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app
