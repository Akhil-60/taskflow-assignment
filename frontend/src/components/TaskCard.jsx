function priorityClass(priority) {
  if (priority === "High") return "priority-high";
  if (priority === "Medium") return "priority-medium";
  return "priority-low";
}

export default function TaskCard({ task, columns, onEdit, onDelete, onMove }) {
  return (
    <div className="task-card">
      <div className="task-card-header">
        <span className={`priority-badge ${priorityClass(task.priority)}`}>
          {task.priority}
        </span>
        <span className="task-date">
          {new Date(task.created_at).toLocaleDateString()}
        </span>
      </div>

      <h4 className="task-title">{task.title}</h4>
      {task.description && (
        <p className="task-description">{task.description}</p>
      )}

      <div className="task-card-footer">
        <select
          className="move-select"
          value={task.column_id}
          onChange={(e) => onMove(task.id, Number(e.target.value))}
        >
          {columns.map((col) => (
            <option key={col.id} value={col.id}>
              {col.name}
            </option>
          ))}
        </select>

        <div className="task-actions">
          <button onClick={() => onEdit(task)} className="btn-icon">
            Edit
          </button>
          <button onClick={() => onDelete(task.id)} className="btn-icon btn-danger">
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}