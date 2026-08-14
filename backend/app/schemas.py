from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models import Priority


# ---------- Task ----------

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM


class TaskCreate(TaskBase):
    column_id: int


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    priority: Optional[Priority] = None


class TaskMove(BaseModel):
    column_id: int


class TaskOut(TaskBase):
    id: int
    column_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Column ----------

class ColumnOut(BaseModel):
    id: int
    name: str
    position: int
    tasks: list[TaskOut] = []

    class Config:
        from_attributes = True


# ---------- Board ----------

class BoardOut(BaseModel):
    id: int
    name: str
    columns: list[ColumnOut] = []

    class Config:
        from_attributes = True