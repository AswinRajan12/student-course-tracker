const taskForm = document.getElementById("task-form");
const taskList = document.getElementById("task-list");
const emptyMsg = document.getElementById("empty-msg");
const errorMsg = document.getElementById("error-msg");
const filterButtons = document.querySelectorAll(".filter-btn");

let currentFilter = "All";

async function loadTasks() {
  const query = currentFilter === "All" ? "" : `?status=${encodeURIComponent(currentFilter)}`;
  const response = await fetch(`/api/tasks${query}`);
  const data = await response.json();
  renderTasks(data.tasks || []);
}

function renderTasks(tasks) {
  taskList.innerHTML = "";
  emptyMsg.hidden = tasks.length > 0;

  tasks.forEach((task) => {
    const li = document.createElement("li");
    li.className = `task-item ${task.status === "Completed" ? "completed" : ""}`;

    const info = document.createElement("div");
    const titleEl = document.createElement("div");
    titleEl.className = "task-title";
    titleEl.textContent = task.title;

    const metaEl = document.createElement("div");
    metaEl.className = "task-meta";
    const dueText = task.due_date ? ` • Due: ${task.due_date}` : "";
    metaEl.textContent = `${task.course} • ${task.status}${dueText}`;

    info.appendChild(titleEl);
    info.appendChild(metaEl);

    const actions = document.createElement("div");
    actions.className = "task-actions";

    const toggleBtn = document.createElement("button");
    toggleBtn.className = "btn-small";
    toggleBtn.textContent = task.status === "Completed" ? "Mark Pending" : "Complete";
    toggleBtn.addEventListener("click", () => toggleTaskStatus(task));

    const deleteBtn = document.createElement("button");
    deleteBtn.className = "btn-small btn-delete";
    deleteBtn.textContent = "Delete";
    deleteBtn.addEventListener("click", () => deleteTask(task.id));

    actions.appendChild(toggleBtn);
    actions.appendChild(deleteBtn);

    li.appendChild(info);
    li.appendChild(actions);
    taskList.appendChild(li);
  });
}

taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMsg.hidden = true;

  const title = document.getElementById("title").value.trim();
  const course = document.getElementById("course").value.trim();
  const dueDate = document.getElementById("due-date").value;

  const response = await fetch("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, course, due_date: dueDate }),
  });

  if (!response.ok) {
    const err = await response.json();
    errorMsg.textContent = err.error || "Could not add task.";
    errorMsg.hidden = false;
    return;
  }

  taskForm.reset();
  loadTasks();
});

async function toggleTaskStatus(task) {
  const nextStatus = task.status === "Completed" ? "Pending" : "Completed";
  await fetch(`/api/tasks/${task.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: nextStatus }),
  });
  loadTasks();
}

async function deleteTask(taskId) {
  await fetch(`/api/tasks/${taskId}`, { method: "DELETE" });
  loadTasks();
}

filterButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    filterButtons.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentFilter = btn.dataset.status;
    loadTasks();
  });
});

loadTasks();
