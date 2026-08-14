import { useState, useEffect } from "react";

export default function TaskModal({ task, defaultColumnId, onSave, onClose }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState("Medium");
  const [titleError, setTitleError] = useState("");

  useEffect(() => {
    if (task) {
      setTitle(task.title);
      setDescription(task.description || "");
      setPriority(task.priority);
    } else {
      setTitle("");
      setDescription("");
      setPriority("Medium");
    }
    setTitleError("");
  }, [task]);

  function handleSubmit(e) {
    e.preventDefault();

    if (!title.trim()) {
      setTitleError("Title is required.");
      return;
    }

    const payload = {
      title: title.trim(),
      description: description.trim() || null,
      priority,
    };

    if (task) {
      onSave(task.id, payload);
    } else {
      onSave({ ...payload, column_id: defaultColumnId });
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h3>{task ? "Edit Task" : "New Task"}</h3>

        <form onSubmit={handleSubmit}>
          <label>
            Title *
            <input
              type="text"
              value={title}
              onChange={(e) => {
                setTitle(e.target.value);
                if (e.target.value.trim()) setTitleError("");
              }}
              autoFocus
            />
            {titleError && <span className="field-error">{titleError}</span>}
          </label>

          <label>
            Description
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={3}
            />
          </label>

          <label>
            Priority
            <select value={priority} onChange={(e) => setPriority(e.target.value)}>
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
            </select>
          </label>

          <div className="modal-actions">
            <button type="button" onClick={onClose} className="btn-secondary">
              Cancel
            </button>
            <button type="submit" className="btn-primary">
              Save
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}