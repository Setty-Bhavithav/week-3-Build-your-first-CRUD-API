from typing import Optional
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A simple To-Do List CRUD API built with FastAPI"
)

INITIAL_TASKS = [
    {"id": 1, "title": "Buy groceries", "done": False},
    {"id": 2, "title": "Read a book", "done": True},
    {"id": 3, "title": "Clean the room", "done": False},
]

tasks = [dict(t) for t in INITIAL_TASKS]


@app.get("/", summary="API Root")
def get_root():
    """Returns basic API information."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks", "/health", "/stats"]
    }


@app.get("/health", summary="Health Check")
def get_health():
    """Health check endpoint to verify server status."""
    return {"status": "ok"}


@app.get("/tasks", summary="List Tasks")
def get_tasks(done: Optional[bool] = None, search: Optional[str] = None):
    """List all tasks, with optional filtering by completed status or keyword search."""
    result = tasks

    if done is not None:
        result = [t for t in result if t["done"] == done]

    if search:
        keyword = search.lower().strip()
        result = [t for t in result if keyword in t["title"].lower()]

    return result


@app.get("/tasks/{task_id}", summary="Get Task by ID")
def get_task(task_id: int):
    """Retrieve a single task by its unique ID."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )


@app.post("/tasks", status_code=201, summary="Create Task")
async def create_task(request: Request):
    """Create a new task with a title."""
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

    new_id = max([t["id"] for t in tasks], default=0) + 1
    new_task = {
        "id": new_id,
        "title": title.strip(),
        "done": False
    }
    tasks.append(new_task)
    return JSONResponse(status_code=201, content=new_task)


@app.put("/tasks/{task_id}", summary="Update Task")
async def update_task(task_id: int, request: Request):
    """Update title or completion status of an existing task."""
    target_task = None
    for task in tasks:
        if task["id"] == task_id:
            target_task = task
            break

    if not target_task:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"}
        )

    try:
        body = await request.json()
    except Exception:
        body = {}

    if not body or not isinstance(body, dict):
        return JSONResponse(
            status_code=400,
            content={"error": "Request body cannot be empty"}
        )

    title = body.get("title")
    done = body.get("done")

    if title is None and done is None:
        return JSONResponse(
            status_code=400,
            content={"error": "Must provide 'title' or 'done' to update"}
        )

    if title is not None:
        if not isinstance(title, str) or not title.strip():
            return JSONResponse(
                status_code=400,
                content={"error": "Title cannot be empty"}
            )
        target_task["title"] = title.strip()

    if done is not None:
        if not isinstance(done, bool):
            return JSONResponse(
                status_code=400,
                content={"error": "Field 'done' must be a boolean"}
            )
        target_task["done"] = done

    return target_task


@app.delete("/tasks/{task_id}", summary="Delete Task")
def delete_task(task_id: int):
    """Remove a task by ID."""
    global tasks
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(index)
            return Response(status_code=204)

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )


@app.get("/stats", summary="Task Statistics")
def get_stats():
    """Return task counts: total, done, and open."""
    total = len(tasks)
    done_count = sum(1 for t in tasks if t["done"])
    open_count = total - done_count
    return {
        "total": total,
        "done": done_count,
        "open": open_count
    }


@app.post("/reset", summary="Reset Tasks")
def reset_tasks():
    """Reset tasks back to default initial state."""
    global tasks
    tasks = [dict(t) for t in INITIAL_TASKS]
    return {"message": "Tasks reset to initial state", "tasks": tasks}
