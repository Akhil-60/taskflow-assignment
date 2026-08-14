import TaskCard from "./TaskCard";

export default function Column({ column, allColumns, onEdit, onDelete, onMove }) {
  return (
    <div className="column">
      <div className="column-header">
        <h3>{column.name}</h3>
        <span className="task-count">{column.tasks.length}</span>
      </div>

      <div className="column-tasks">
        {column.tasks.length === 0 && (
          <p className="empty-column">No tasks here</p>
        )}
        {column.tasks.map((task) => (
          <TaskCard
            key={task.id}
            task={task}
            columns={allColumns}
            onEdit={onEdit}
            onDelete={onDelete}
            onMove={onMove}
          />
        ))}
      </div>
    </div>
  );
}