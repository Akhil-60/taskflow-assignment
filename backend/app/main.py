from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Board, BoardColumn, Task, Priority
from app.schemas import TaskCreate, TaskUpdate, TaskMove, TaskOut, BoardOut

# Create tables on startup (fine for SQLite + this assignment's scope)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")

# Allow the React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Board ----------

@app.get("/boards/{board_id}", response_model=BoardOut)
def get_board(board_id: int, db: Session = Depends(get_db)):
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


# ---------- Tasks: CRUD ----------

@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    column = db.query(BoardColumn).filter(BoardColumn.id == task.column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")

    new_task = Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        column_id=task.column_id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return None


@app.patch("/tasks/{task_id}/move", response_model=TaskOut)
def move_task(task_id: int, move: TaskMove, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    column = db.query(BoardColumn).filter(BoardColumn.id == move.column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Target column not found")

    task.column_id = move.column_id
    db.commit()
    db.refresh(task)
    return task


# ---------- Filtering ----------

@app.get("/boards/{board_id}/tasks", response_model=list[TaskOut])
def get_tasks_for_board(
    board_id: int,
    priority: Optional[Priority] = None,
    db: Session = Depends(get_db),
):
    query = (
        db.query(Task)
        .join(BoardColumn, Task.column_id == BoardColumn.id)
        .filter(BoardColumn.board_id == board_id)
    )
    if priority is not None:
        query = query.filter(Task.priority == priority)
    return query.all()


# ---------- Required "real" queries (not simple get-all) ----------

@app.get("/boards/{board_id}/stats/task-count-per-column")
def task_count_per_column(board_id: int, db: Session = Depends(get_db)):
    """Query 1: count of tasks per column on a board."""
    results = (
        db.query(BoardColumn.id, BoardColumn.name, func.count(Task.id).label("task_count"))
        .outerjoin(Task, Task.column_id == BoardColumn.id)
        .filter(BoardColumn.board_id == board_id)
        .group_by(BoardColumn.id, BoardColumn.name)
        .all()
    )
    return [
        {"column_id": r.id, "column_name": r.name, "task_count": r.task_count}
        for r in results
    ]


@app.get("/tasks/by-priority/{priority}", response_model=list[TaskOut])
def tasks_by_priority(priority: Priority, db: Session = Depends(get_db)):
    """Query 2: tasks with a given priority, newest first."""
    return (
        db.query(Task)
        .filter(Task.priority == priority)
        .order_by(Task.created_at.desc())
        .all()
    )