from datetime import datetime, timedelta

from app.database import Base, engine, SessionLocal
from app.models import Board, BoardColumn, Task, Priority


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Avoid duplicate seeding if run more than once
    if db.query(Board).first():
        print("Database already has data. Skipping seed.")
        db.close()
        return

    board = Board(name="Product Launch")
    db.add(board)
    db.commit()
    db.refresh(board)

    todo = BoardColumn(name="To Do", board_id=board.id, position=0)
    in_progress = BoardColumn(name="In Progress", board_id=board.id, position=1)
    done = BoardColumn(name="Done", board_id=board.id, position=2)
    db.add_all([todo, in_progress, done])
    db.commit()
    db.refresh(todo)
    db.refresh(in_progress)
    db.refresh(done)

    now = datetime.utcnow()

    tasks = [
        Task(
            title="Design landing page",
            description="Create wireframes for the new landing page",
            priority=Priority.HIGH,
            column_id=todo.id,
            created_at=now - timedelta(days=2),
        ),
        Task(
            title="Set up analytics",
            description="Integrate Google Analytics",
            priority=Priority.LOW,
            column_id=todo.id,
            created_at=now - timedelta(days=1),
        ),
        Task(
            title="Write API documentation",
            description=None,
            priority=Priority.MEDIUM,
            column_id=in_progress.id,
            created_at=now - timedelta(hours=12),
        ),
        Task(
            title="Fix login bug",
            description="Users reported intermittent login failures",
            priority=Priority.HIGH,
            column_id=in_progress.id,
            created_at=now - timedelta(hours=3),
        ),
        Task(
            title="Deploy staging environment",
            description="Set up staging server for QA",
            priority=Priority.MEDIUM,
            column_id=done.id,
            created_at=now - timedelta(days=3),
        ),
    ]
    db.add_all(tasks)
    db.commit()
    db.close()

    print("Seed data created successfully.")


if __name__ == "__main__":
    seed()