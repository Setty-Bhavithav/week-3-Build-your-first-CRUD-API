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


@app.post("/tasks", status_code=201, summary="Create Task")
async def create_task(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}

    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required and cannot be empty"}
        )

    clean_title = title.strip()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, 0)",
        (clean_title,)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    new_task = {
        "id": new_id,
        "title": clean_title,
        "done": False
    }
    return JSONResponse(status_code=201, content=new_task)


@app.put("/tasks/{task_id}", summary="Update Task")
async def update_task(task_id: int, request: Request):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"}
        )

    try:
        body = await request.json()
    except Exception:
        body = {}

    if not body or not isinstance(body, dict):
        conn.close()
        return JSONResponse(
            status_code=400,
            content={"error": "Request body cannot be empty"}
        )

    title = body.get("title")
    done = body.get("done")

    if title is None and done is None:
        conn.close()
        return JSONResponse(
            status_code=400,
            content={"error": "Must provide 'title' or 'done' to update"}
        )

    new_title = row["title"]
    if title is not None:
        if not isinstance(title, str) or not title.strip():
            conn.close()
            return JSONResponse(
                status_code=400,
                content={"error": "Title cannot be empty"}
            )
        new_title = title.strip()

    new_done = bool(row["done"])
    if done is not None:
        if not isinstance(done, bool):
            conn.close()
            return JSONResponse(
                status_code=400,
                content={"error": "Field 'done' must be a boolean"}
            )
        new_done = done

    cursor.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (new_title, 1 if new_done else 0, task_id)
    )
    conn.commit()
    conn.close()

    return {
        "id": task_id,
        "title": new_title,
        "done": new_done
    }


@app.delete("/tasks/{task_id}", summary="Delete Task")
def delete_task(task_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"}
        )

    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return Response(status_code=204)


@app.get("/stats", summary="Task Statistics")
def get_stats():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            COUNT(CASE WHEN done = 1 THEN 1 END) as done_count
        FROM tasks
    """)
    row = cursor.fetchone()
    conn.close()

    total = row["total"]
    done_cnt = row["done_count"]
    open_cnt = total - done_cnt
    return {
        "total": total,
        "done": done_cnt,
        "open": open_cnt
    }


@app.post("/reset", summary="Reset Tasks")
def reset_tasks():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks")
    cursor.executemany(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        [
            ("Buy groceries", False),
            ("Read a book", True),
            ("Clean the room", False),
        ]
    )
    conn.commit()
    cursor.execute("SELECT id, title, done FROM tasks")
    rows = cursor.fetchall()
    conn.close()

    result = [{"id": r["id"], "title": r["title"], "done": bool(r["done"])} for r in rows]
    return {"message": "Tasks reset to initial state", "tasks": result}
