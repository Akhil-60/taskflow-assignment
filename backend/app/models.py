import enum
from datetime import datetime

from sqlalchemy import (
    Column as SAColumn,
    Integer,
    String,
    Text,
    Enum,
    ForeignKey,
    DateTime,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Priority(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Board(Base):
    __tablename__ = "boards"

    id = SAColumn(Integer, primary_key=True, index=True)
    name = SAColumn(String, nullable=False)

    columns = relationship(
        "BoardColumn", back_populates="board", cascade="all, delete-orphan"
    )


class BoardColumn(Base):
    __tablename__ = "columns"

    id = SAColumn(Integer, primary_key=True, index=True)
    name = SAColumn(String, nullable=False)
    board_id = SAColumn(Integer, ForeignKey("boards.id"), nullable=False)
    position = SAColumn(Integer, nullable=False, default=0)

    board = relationship("Board", back_populates="columns")
    tasks = relationship(
        "Task", back_populates="column", cascade="all, delete-orphan"
    )


class Task(Base):
    __tablename__ = "tasks"

    id = SAColumn(Integer, primary_key=True, index=True)
    title = SAColumn(String, nullable=False)
    description = SAColumn(Text, nullable=True)
    priority = SAColumn(Enum(Priority), nullable=False, default=Priority.MEDIUM)
    column_id = SAColumn(Integer, ForeignKey("columns.id"), nullable=False)
    created_at = SAColumn(DateTime, default=datetime.utcnow, nullable=False)

    column = relationship("BoardColumn", back_populates="tasks")