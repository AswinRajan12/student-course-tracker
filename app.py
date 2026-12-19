import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from db import TaskDatabase

PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
db = TaskDatabase(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db"))

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


class CourseTrackerHandler(BaseHTTPRequestHandler):
    """Handles static files and REST API endpoints for /api/tasks."""

    def _send_json(self, status_code: int, payload: object) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def _parse_task_id(self, path: str):
        parts = [p for p in path.split("/") if p]
        if len(parts) == 3 and parts[0] == "api" and parts[1] == "tasks":
            try:
                return int(parts[2])
            except ValueError:
                return None
        return None

    def _serve_static(self, path: str) -> None:
        filename = "index.html" if path in ("/", "") else path.lstrip("/")
        safe_path = os.path.normpath(os.path.join(PUBLIC_DIR, filename))
        if not safe_path.startswith(PUBLIC_DIR) or not os.path.isfile(safe_path):
            self.send_error(404, "File not found")
            return

        ext = os.path.splitext(safe_path)[1]
        content_type = CONTENT_TYPES.get(ext, "application/octet-stream")
        with open(safe_path, "rb") as f:
            data = f.read()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/tasks":
            query = parse_qs(parsed.query)
            status_filter = query.get("status", [None])[0]
            tasks = db.get_all_tasks(status_filter)
            self._send_json(200, {"tasks": tasks})
            return

        task_id = self._parse_task_id(parsed.path)
        if task_id is not None:
            task = db.get_task_by_id(task_id)
            if not task:
                self._send_json(404, {"error": "Task not found"})
            else:
                self._send_json(200, task)
            return

        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/tasks":
            self._send_json(404, {"error": "Endpoint not found"})
            return

        try:
            data = self._read_json_body()
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        title = str(data.get("title", "")).strip()
        course = str(data.get("course", "")).strip()
        due_date = str(data.get("due_date", "")).strip()

        if not title or not course:
            self._send_json(400, {"error": "Both 'title' and 'course' are required"})
            return

        created = db.create_task(title=title, course=course, due_date=due_date)
        self._send_json(201, created)

    def do_PUT(self) -> None:
        parsed = urlparse(self.path)
        task_id = self._parse_task_id(parsed.path)
        if task_id is None:
            self._send_json(404, {"error": "Invalid task ID"})
            return

        try:
            data = self._read_json_body()
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        updated = db.update_task(
            task_id=task_id,
            title=data.get("title"),
            course=data.get("course"),
            due_date=data.get("due_date"),
            status=data.get("status"),
        )
        if not updated:
            self._send_json(404, {"error": "Task not found"})
            return

        self._send_json(200, updated)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        task_id = self._parse_task_id(parsed.path)
        if task_id is None:
            self._send_json(404, {"error": "Invalid task ID"})
            return

        deleted = db.delete_task(task_id)
        if not deleted:
            self._send_json(404, {"error": "Task not found"})
            return

        self._send_json(200, {"message": "Task deleted successfully"})


def run_server(port: int = 8000) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), CourseTrackerHandler)
    print(f"Student Course Tracker running at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    run_server()
