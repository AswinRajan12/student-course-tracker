# Student Course & Task Tracker

A simple full-stack web application built with **Python**, **SQLite (SQL)**, **HTML5**, **CSS3**, and **JavaScript** to manage student courses, study tasks, and completion status via REST APIs.

## Tech Stack
- **Backend:** Python (`http.server`, OOP, JSON REST APIs)
- **Database:** SQLite / SQL (`CREATE`, `SELECT`, `INSERT`, `UPDATE`, `DELETE`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`fetch` API)
- **Testing:** Python `unittest`

## How to Run Locally
1. Open a terminal in this folder.
2. Run the app:
   ```bash
   python app.py
   ```
3. Open `http://127.0.0.1:8000` in your browser.

## How to Run Tests
```bash
python -m unittest test_app.py -v
```

## REST API Endpoints
- `GET /api/tasks` — List all tasks (optional `?status=Pending` or `?status=Completed`)
- `GET /api/tasks/<id>` — Get a single task by ID
- `POST /api/tasks` — Create a new task (`{ "title": "...", "course": "...", "due_date": "YYYY-MM-DD" }`)
- `PUT /api/tasks/<id>` — Update task details or status
- `DELETE /api/tasks/<id>` — Delete a task
