# Task API — Persistent SQLite To-Do List CRUD Service

A lightweight, high-performance To-Do List REST API built with **Python 3.11** and **FastAPI**, backed by a persistent **SQLite** database (`tasks.db`) as part of Week 3 Assignment 1.

---

## 🗄️ Database Architecture & Design

### Why SQLite was Chosen:
SQLite is an embedded, serverless, zero-configuration SQL database engine. It stores the entire database in a single cross-platform disk file (`tasks.db`). It was chosen for this application because:
- **Zero Server Setup:** No external database process or service to install or manage.
- **True Data Persistence:** Tasks survive server restarts, system reboots, and crashes.
- **Production Standard:** Uses standard SQL syntax (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), making future migration to PostgreSQL or MySQL seamless.

### Database Location & Schema:
- **Database File:** `tasks.db` (created automatically in the project root on first startup).
- **Table Name:** `tasks`

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    done BOOLEAN NOT NULL DEFAULT 0
);
```

---

## 🚀 How to Install & Run

Ensure Python 3.10+ is installed on your system.

### 1. Set Up Virtual Environment & Dependencies
```bash
# Clone the repository
git clone https://github.com/Setty-Bhavithav/week-2-Build-your-first-CRUD-API.git
cd week-2-Build-your-first-CRUD-API

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the Server (One Command)
```bash
python -m uvicorn main:app --reload
```
The server will start at `http://localhost:8000`. On first start, `tasks.db` and initial seed data are automatically initialized.

---

## 📊 Example SQL Queries Executed

The API maps every REST endpoint to explicit SQL queries:

```sql
-- 1. List all tasks (GET /tasks)
SELECT id, title, done FROM tasks;

-- 2. Fetch single task by ID (GET /tasks/1)
SELECT id, title, done FROM tasks WHERE id = 1;

-- 3. Filter completed tasks (GET /tasks?done=true)
SELECT id, title, done FROM tasks WHERE done = 1;

-- 4. Search tasks by keyword (GET /tasks?search=book)
SELECT id, title, done FROM tasks WHERE LOWER(title) LIKE '%book%';

-- 5. Insert new task (POST /tasks)
INSERT INTO tasks (title, done) VALUES ('Buy milk', 0);

-- 6. Update task (PUT /tasks/1)
UPDATE tasks SET title = 'Buy oat milk', done = 1 WHERE id = 1;

-- 7. Delete task (DELETE /tasks/1)
DELETE FROM tasks WHERE id = 1;

-- 8. Compute task statistics (GET /stats)
SELECT COUNT(*) as total, COUNT(CASE WHEN done = 1 THEN 1 END) as done_count FROM tasks;
```

---

## 🛠️ API Endpoints Table

| Method | Endpoint | Success Status | Error Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | `200 OK` | — | API details and available endpoints |
| `GET` | `/health` | `200 OK` | — | Health check status |
| `GET` | `/tasks` | `200 OK` | — | List all tasks (supports SQL `done` & `search` filters) |
| `GET` | `/tasks/{id}` | `200 OK` | `404 Not Found` | Get a specific task by ID from SQLite |
| `POST` | `/tasks` | `201 Created` | `400 Bad Request` | Insert a new task into SQLite |
| `PUT` | `/tasks/{id}` | `200 OK` | `400 Bad Request`, `404 Not Found` | Update task title/done in SQLite |
| `DELETE`| `/tasks/{id}` | `204 No Content` | `404 Not Found` | Delete task from SQLite |
| `GET` | `/stats` | `200 OK` | — | Summary statistics calculated via SQL `COUNT()` |
| `POST` | `/reset` | `200 OK` | — | Reset SQLite database table to initial seed state |

---

## 🧪 Terminal Verification (`curl -i` Examples)

### 1. List All Tasks (`GET /tasks`)
```http
HTTP/1.1 200 OK
content-type: application/json

[
  {"id": 1, "title": "Buy groceries", "done": false},
  {"id": 2, "title": "Read a book", "done": true},
  {"id": 3, "title": "Clean the room", "done": false}
]
```

### 2. Create Task (`POST /tasks`)
```http
HTTP/1.1 201 Created
content-type: application/json

{"id": 4, "title": "Buy milk", "done": false}
```

### 3. Single Task Not Found (`GET /tasks/99`)
```http
HTTP/1.1 404 Not Found
content-type: application/json

{"error": "Task 99 not found"}
```

### 4. Delete Task (`DELETE /tasks/4`)
```http
HTTP/1.1 204 No Content
```

---

## 📖 Interactive Documentation (Swagger UI)

FastAPI automatically generates interactive OpenAPI documentation.

1. Start the server: `python -m uvicorn main:app --reload`
2. Open your browser and navigate to: **`http://localhost:8000/docs`**
3. Test all CRUD endpoints interactively via the **"Try it out"** button.

---

## 🔄 Stage 7 — Code Spec Comparison & Evaluation

- **Persistent vs In-Memory:** Moving from in-memory arrays to SQLite preserves all task data across server restarts without modifying API endpoints or breaking client contracts.
- **Separation of Concerns:** The REST API layer handles HTTP request parsing and status code validation, while SQLite manages atomic data storage.
