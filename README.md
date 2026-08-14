# TaskFlow

A simple full-stack task board (Board → Columns → Tasks) built with **FastAPI + SQLAlchemy + SQLite** on the backend and **React + Vite** on the frontend.

## Tech Stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy, SQLite, pytest
- **Frontend:** React (Vite), plain CSS

## Project Structure

taskflow-assignment/
├── backend/
│ ├── app/
│ │ ├── main.py # API routes
│ │ ├── models.py # SQLAlchemy models (Board, Column, Task)
│ │ ├── schemas.py # Pydantic validation schemas
│ │ ├── database.py # DB engine/session setup
│ │ └── seed.py # Seed script
│ ├── tests/
│ │ └── test_tasks.py # Backend tests
│ ├── schema.sql # Raw SQL schema + the 2 required queries
│ └── requirements.txt
└── frontend/
└── src/
├── App.jsx
└── components/


## Setup Instructions (fresh clone)

### 1. Clone the repo

```bash
git clone https://github.com/Akhil-60/taskflow-assignment.git
cd taskflow-assignment
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\Activate      # Windows
# source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
python -m app.seed          # creates taskflow.db with seed data
uvicorn app.main:app --reload
```

Backend runs at `http://127.0.0.1:8000`. Interactive API docs at `http://127.0.0.1:8000/docs`.

### 3. Frontend setup (in a new terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

### 4. Run backend tests

```bash
cd backend
python -m pytest
```

## Database

- SQLite file: `backend/taskflow.db` (created by the seed script)
- Full schema with `PRIMARY KEY`, `FOREIGN KEY`, and `NOT NULL` constraints: see `backend/schema.sql`
- The two required non-trivial queries (task count per column, tasks by priority newest-first) are implemented in `app/main.py` and also shown as raw SQL in `schema.sql`

## Assumptions & Decisions

- Used a single hardcoded board (`board_id = 1`) since multi-board support and user accounts were explicitly out of scope.
- Chose a dropdown (not drag-and-drop) to move tasks between columns, per the assignment's suggestion that a working dropdown beats a broken drag-and-drop.
- Priority filtering is done on the frontend after fetching the board's tasks, since the dataset size for a single board is small.
- Deleting a Board cascades to its Columns and Tasks (`cascade="all, delete-orphan"`) to avoid orphaned rows, even though board deletion isn't a required feature.

## What I'd improve with more time

- Add drag-and-drop as the primary move interaction, with the dropdown as a fallback.
- Add a text-search box to filter tasks by title (listed as a nice-to-have).
- Add optimistic UI updates instead of refetching the whole board after every mutation.
- Deploy both frontend and backend to a live host.

## Time Spent

Roughly 3–4 hours end-to-end (backend + frontend + tests + this README).

## Something I learned

While writing the SQLAlchemy models, I initially named my column-table model `Column`, which collided with SQLAlchemy's own `Column` type used for defining table columns. Renaming it to `BoardColumn` (while keeping the actual table name as `columns`) was a good reminder that ORM naming conflicts can be subtle and worth watching for.
