import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.models import Board, BoardColumn, Task, Priority

# ---------- Isolated test database (separate file, not taskflow.db) ----------

TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    """Fresh schema + seed data before every test, dropped after."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()

    board = Board(name="Test Board")
    db.add(board)
    db.commit()
    db.refresh(board)

    todo = BoardColumn(name="To Do", board_id=board.id, position=0)
    done = BoardColumn(name="Done", board_id=board.id, position=1)
    db.add_all([todo, done])
    db.commit()
    db.refresh(todo)
    db.refresh(done)

    task_high = Task(title="High priority task", priority=Priority.HIGH, column_id=todo.id)
    task_low = Task(title="Low priority task", priority=Priority.LOW, column_id=todo.id)
    db.add_all([task_high, task_low])
    db.commit()

    global BOARD_ID, TODO_COLUMN_ID, DONE_COLUMN_ID, HIGH_TASK_ID
    BOARD_ID = board.id
    TODO_COLUMN_ID = todo.id
    DONE_COLUMN_ID = done.id
    HIGH_TASK_ID = task_high.id

    db.close()

    yield

    Base.metadata.drop_all(bind=engine)


def test_create_task_with_empty_title_fails():
    response = client.post(
        "/tasks",
        json={"title": "", "column_id": TODO_COLUMN_ID},
    )
    assert response.status_code == 422


def test_create_task_missing_title_fails():
    response = client.post(
        "/tasks",
        json={"column_id": TODO_COLUMN_ID},
    )
    assert response.status_code == 422


def test_move_task_updates_column():
    response = client.patch(
        f"/tasks/{HIGH_TASK_ID}/move",
        json={"column_id": DONE_COLUMN_ID},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["column_id"] == DONE_COLUMN_ID


def test_task_count_per_column_query():
    response = client.get(f"/boards/{BOARD_ID}/stats/task-count-per-column")
    assert response.status_code == 200
    data = response.json()

    todo_entry = next(c for c in data if c["column_id"] == TODO_COLUMN_ID)
    done_entry = next(c for c in data if c["column_id"] == DONE_COLUMN_ID)

    assert todo_entry["task_count"] == 2
    assert done_entry["task_count"] == 0