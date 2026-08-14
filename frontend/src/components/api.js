const BASE_URL = "http://127.0.0.1:8000";

async function handleResponse(response) {
  if (!response.ok) {
    let message = "Something went wrong. Please try again.";
    try {
      const data = await response.json();
      if (data.detail) message = data.detail;
    } catch {
      // response wasn't JSON, keep default message
    }
    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

export async function getBoard(boardId) {
  const res = await fetch(`${BASE_URL}/boards/${boardId}`);
  return handleResponse(res);
}

export async function createTask(task) {
  const res = await fetch(`${BASE_URL}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(task),
  });
  return handleResponse(res);
}

export async function updateTask(taskId, updates) {
  const res = await fetch(`${BASE_URL}/tasks/${taskId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(updates),
  });
  return handleResponse(res);
}

export async function deleteTask(taskId) {
  const res = await fetch(`${BASE_URL}/tasks/${taskId}`, {
    method: "DELETE",
  });
  return handleResponse(res);
}

export async function moveTask(taskId, columnId) {
  const res = await fetch(`${BASE_URL}/tasks/${taskId}/move`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ column_id: columnId }),
  });
  return handleResponse(res);
}