import { useState, useEffect } from "react";
import Column from "./components/Column";
import TaskModal from "./components/TaskModal";
import {
  getBoard,
  createTask,
  updateTask,
  deleteTask,
  moveTask,
} from "./components/api";
import "./App.css";

const BOARD_ID = 1;

function App() {
  const [board, setBoard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [priorityFilter, setPriorityFilter] = useState("All");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [modalColumnId, setModalColumnId] = useState(null);

  useEffect(() => {
    loadBoard();
  }, []);

  async function loadBoard() {
    setLoading(true);
    setError("");
    try {
      const data = await getBoard(BOARD_ID);
      setBoard(data);
    } catch (err) {
      setError(err.message || "Failed to load board.");
    } finally {
      setLoading(false);
    }
  }

  function openNewTaskModal(columnId) {
    setEditingTask(null);
    setModalColumnId(columnId);
    setModalOpen(true);
  }

  function openEditTaskModal(task) {
    setEditingTask(task);
    setModalColumnId(task.column_id);
    setModalOpen(true);
  }

  function closeModal() {
    setModalOpen(false);
    setEditingTask(null);
  }

  async function handleSaveTask(taskIdOrPayload, maybePayload) {
    setError("");
    try {
      if (maybePayload) {
        // editing: (taskId, payload)
        await updateTask(taskIdOrPayload, maybePayload);
      } else {
        // creating: (payload)
        await createTask(taskIdOrPayload);
      }
      closeModal();
      await loadBoard();
    } catch (err) {
      setError(err.message || "Failed to save task.");
    }
  }

  async function handleDeleteTask(taskId) {
    setError("");
    try {
      await deleteTask(taskId);
      await loadBoard();
    } catch (err) {
      setError(err.message || "Failed to delete task.");
    }
  }

  async function handleMoveTask(taskId, columnId) {
    setError("");
    try {
      await moveTask(taskId, columnId);
      await loadBoard();
    } catch (err) {
      setError(err.message || "Failed to move task.");
    }
  }

  if (loading) {
    return <div className="status-message">Loading board...</div>;
  }

  if (!board) {
    return (
      <div className="status-message error">
        {error || "Could not load board."}
        <button onClick={loadBoard}>Retry</button>
      </div>
    );
  }

  const filteredColumns = board.columns.map((col) => ({
    ...col,
    tasks:
      priorityFilter === "All"
        ? col.tasks
        : col.tasks.filter((t) => t.priority === priorityFilter),
  }));

  return (
    <div className="app">
      <header className="app-header">
        <h1>{board.name}</h1>

        <div className="header-controls">
          <label className="filter-label">
            Filter by priority:
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
            >
              <option value="All">All</option>
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
            </select>
          </label>

          <button
            className="btn-primary"
            onClick={() => openNewTaskModal(board.columns[0]?.id)}
          >
            + New Task
          </button>
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="board">
        {filteredColumns.map((col) => (
          <Column
            key={col.id}
            column={col}
            allColumns={board.columns}
            onEdit={openEditTaskModal}
            onDelete={handleDeleteTask}
            onMove={handleMoveTask}
          />
        ))}
      </div>

      {modalOpen && (
        <TaskModal
          task={editingTask}
          defaultColumnId={modalColumnId}
          onSave={handleSaveTask}
          onClose={closeModal}
        />
      )}
    </div>
  );
}

export default App;