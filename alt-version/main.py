from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Task API Alternative")


class Task(BaseModel):
    id: int
    title: str
    done: bool = False


class TaskCreate(BaseModel):
    title: str


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


tasks_db: List[Task] = [
    Task(id=1, title="Buy groceries", done=False),
    Task(id=2, title="Read a book", done=True),
    Task(id=3, title="Clean the room", display_name="Clean the room", done=False),
]


@app.get("/")
def read_root():
    return {"message": "Welcome to Task API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/tasks", response_model=List[Task])
def get_tasks():
    return tasks_db


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    for task in tasks_db:
        if task.id == task_id:
            return task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_in: TaskCreate):
    new_id = len(tasks_db) + 1
    new_task = Task(id=new_id, title=task_in.title, done=False)
    tasks_db.append(new_task)
    return new_task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskUpdate):
    for idx, task in enumerate(tasks_db):
        if task.id == task_id:
            updated_data = task_in.dict(exclude_unset=True)
            updated_task = task.copy(update=updated_data)
            tasks_db[idx] = updated_task
            return updated_task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for idx, task in enumerate(tasks_db):
        if task.id == task_id:
            tasks_db.pop(idx)
            return {"message": "Task deleted"}
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
