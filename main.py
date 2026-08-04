import sqlite3
from typing import Optional
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

DB_FILE = "tasks.db"


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL DEFAULT 0
        )
    """)
    conn.commit()

    cursor.execute("SELECT COUNT(*) as count FROM tasks")
    row = cursor.fetchone()
    if row["count"] == 0:
        cursor.executemany(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            [
                ("Buy groceries", False),
                ("Read a book", True),
                ("Clean the room", False),
            ]
        )
        conn.commit()
    conn.close()


init_db()

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A simple To-Do List CRUD API backed by SQLite"
)


@app.get("/", summary="API Root")
def get_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks", "/health", "/stats"]
    }


@app.get("/health", summary="Health Check")
def get_health():
    return {"status": "ok"}


@app.get("/tasks", summary="List Tasks")
def get_tasks(done: Optional[bool] = None, search: Optional[str] = None):
    conn = get_db()
    cursor = conn.cursor()

    query = "SELECT id, title, done FROM tasks"
    params = []
    conditions = []

    if done is not None:
        conditions.append("done = ?")
        params.append(1 if done else 0)

    if search:
        conditions.append("LOWER(title) LIKE ?")
        params.append(f"%{search.lower().strip()}%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        result.append({
            "id": r["id"],
            "title": r["title"],
            "done": bool(r["done"])
        })
    return result


@app.get("/tasks/{task_id}", summary="Get Task by ID")
def get_task(task_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"}
        )

    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"])
    }
