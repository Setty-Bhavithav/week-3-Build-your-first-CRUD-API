# Task API — In-Memory CRUD To-Do List Service

A lightweight, high-performance To-Do List REST API built with **Python 3.11** and **FastAPI** as part of Week 2 Assignment 1.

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
The server will start at `http://localhost:8000`.

---

## 🛠️ API Endpoints Table

| Method | Endpoint | Success Status | Error Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | `200 OK` | — | API details and available endpoints |
| `GET` | `/health` | `200 OK` | — | Health check status |
| `GET` | `/tasks` | `200 OK` | — | List all tasks (optional `done` & `search` filters) |
| `GET` | `/tasks/{id}` | `200 OK` | `404 Not Found` | Get a specific task by ID |
| `POST` | `/tasks` | `201 Created` | `400 Bad Request` | Create a new task (body: `{"title": "..."}`) |
| `PUT` | `/tasks/{id}` | `200 OK` | `400 Bad Request`, `404 Not Found` | Update task title and/or completed status |
| `DELETE`| `/tasks/{id}` | `204 No Content` | `404 Not Found` | Delete task by ID |
| `GET` | `/stats` | `200 OK` | — | Summary statistics (total, done, open counts) |
| `POST` | `/reset` | `200 OK` | — | Reset tasks to default initial state |

---

## 🧪 Terminal Verification (`curl -i` Examples)

### 1. Root Endpoint (`GET /`)
```http
HTTP/1.1 200 OK
date: Thu, 30 Jul 2026 21:30:00 GMT
server: uvicorn
content-length: 71
content-type: application/json

{"name":"Task API","version":"1.0","endpoints":["/tasks","/health","/stats"]}
```

### 2. List All Tasks (`GET /tasks`)
```http
HTTP/1.1 200 OK
date: Thu, 30 Jul 2026 21:30:00 GMT
server: uvicorn
content-type: application/json

[
  {"id": 1, "title": "Buy groceries", "done": false},
  {"id": 2, "title": "Read a book", "done": true},
  {"id": 3, "title": "Clean the room", "done": false}
]
```

### 3. Get Single Task (`GET /tasks/1`)
```http
HTTP/1.1 200 OK
content-type: application/json

{"id": 1, "title": "Buy groceries", "done": false}
```

### 4. Single Task Not Found (`GET /tasks/99`)
```http
HTTP/1.1 404 Not Found
content-type: application/json

{"error": "Task 99 not found"}
```

### 5. Create Task (`POST /tasks`)
```http
HTTP/1.1 201 Created
content-type: application/json

{"id": 4, "title": "Buy milk", "done": false}
```

### 6. Create Task Validation Error (`POST /tasks` with `{}`)
```http
HTTP/1.1 400 Bad Request
content-type: application/json

{"error": "Title is required and cannot be empty"}
```

### 7. Update Task (`PUT /tasks/4`)
```http
HTTP/1.1 200 OK
content-type: application/json

{"id": 4, "title": "Buy oat milk", "done": true}
```

### 8. Delete Task (`DELETE /tasks/4`)
```http
HTTP/1.1 204 No Content
```

---

## 📖 Interactive Documentation (Swagger UI)

FastAPI automatically generates interactive OpenAPI documentation.

1. Start the server: `python -m uvicorn main:app --reload`
2. Open your browser and navigate to: **`http://localhost:8000/docs`**
3. You can test all endpoints (`GET`, `POST`, `PUT`, `DELETE`) interactively directly from the Swagger UI interface using the **"Try it out"** button.

---

## 🔬 The Mortality Experiment

### Observation & Explanation:
When tasks are created, updated, or deleted during a server session, all changes persist only in Python's memory (RAM). If the server process is stopped or restarted, any newly created or deleted tasks disappear, and the task list reverts back to its initial state.

### Why this happens:
Variables in code exist only inside process RAM. RAM is volatile memory. Without a persistent database or disk file storage (like PostgreSQL or SQLite), restarting the server process clears the runtime memory address space and re-initializes variables from scratch.

---

## 🔄 Stage 7 — Code Spec Comparison & Evaluation

### Prompt Specification:
> "Build a FastAPI To-Do list CRUD API in Python with endpoints GET /, GET /health, GET /tasks, GET /tasks/{id}, POST /tasks, PUT /tasks/{id}, and DELETE /tasks/{id}. Store data in an in-memory list. Return 201 for POST, 204 for DELETE, 404 for unknown IDs, and 400 for invalid/empty request bodies."

### Comparison Findings:

1. **What did the alternative implementation handle well?**
   The alternative version structured request and response models cleanly using Pydantic (`TaskCreate`, `TaskUpdate`, `Task`), which auto-generates schema documentation in Swagger UI.

2. **What did it get wrong or ignore from the spec?**
   - **Status Code on Delete:** The alternative version returned `200 OK` with a JSON message `{"message": "Task deleted"}` instead of returning `204 No Content`.
   - **Validation Error Code:** For missing/empty input bodies, Pydantic's default validation returned `422 Unprocessable Entity` instead of the specified `400 Bad Request`.
   - **ID Assignment Bug:** The alternative version used `len(tasks_db) + 1` for ID assignment. Deleting existing items and adding new ones creates duplicate IDs.

3. **What was omitted in the prompt spec?**
   The prompt did not specify the exact JSON payload format for root `GET /` or error messages, so the alternative version returned `{"message": "Welcome to Task API"}` instead of listing endpoint routes.
