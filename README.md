# Event Ticket Booking System
Backend: FastAPI, SQLite, SQLAlchemy, JWT. Frontend (React + Tailwind): in progress.

## Run the backend
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn --factory app.main:create_app --reload       # docs at http://localhost:8000/docs
    python make_admin.py you@example.com                 # after registering
    python -m pytest --cov=app

Set `JWT_SECRET` to keep logins valid across restarts. Prices are in paise; dates need a timezone.

## My AI Usage
- Tool: Claude (chat).
- Use: Claude wrote the initial backend code and tests in a test-first sequence, and this README draft.
- My reflection: TODO
