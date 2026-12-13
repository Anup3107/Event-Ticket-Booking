# Stubs: Event Ticket Booking System
Users register, search upcoming events, book and cancel tickets. Admins add, edit and delete events and add seats.

Stack: FastAPI, SQLAlchemy, SQLite, JWT, React, Tailwind, Vite.

## Setup
Needs Python 3.10+ and Node 20+.

Backend (http://localhost:8000, API docs at /docs):

    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn --factory app.main:create_app --reload

Frontend (second terminal, http://localhost:5173):

    cd frontend
    npm install
    npm run dev

Make an admin (register that email in the app first, then log in again):

    cd backend
    python make_admin.py you@example.com

If ROS is installed and Python picks up its packages, prefix the Python commands with `PYTHONPATH=`.
Set `JWT_SECRET` to keep logins valid across backend restarts.

## Design notes
- Seats are checked and reduced in one SQL update, so bookings cannot oversell.
- Events are soft deleted so booking history stays. A deleted event's code cannot be reused.
- Money is stored as whole paise.

## Screenshots
![Admin events](screenshots/events-admin.png)
![User events](screenshots/events-user.png)
![My bookings](screenshots/my-bookings.png)

## Tests
    cd backend && python -m pytest --cov=app
    cd frontend && npm test

Results are in `TEST_REPORT.txt`.

## My AI Usage
- Tool: Claude (chat). Session history is in `prompts/`.
- How: Claude wrote the backend, frontend, tests, this README and the commits' code. I ran the project, tested it by hand in the browser and shared errors and screenshots with Claude for help.
- Reflection: TODO
